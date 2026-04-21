from pathlib import Path
import re

from loguru import logger
import polars as pl
from src.utils.abc import Runnable
from src.utils.helpers import find_files


class BankIT(Runnable):
    def _get_file_to_seqid_mappings(
        self, reference_table_path: Path = Path("output/multi_fasta/reference.tsv")
    ) -> dict[str, str]:
        if not reference_table_path.exists():
            raise FileNotFoundError(
                f"Reference table not found: {reference_table_path}"
            )

        df = (
            pl.scan_csv(reference_table_path, separator="\t")
            .select("OldHeader", "SeqId")
            .collect()
        )
        return dict(zip(df["OldHeader"].to_list(), df["SeqId"].cast(pl.Utf8).to_list()))

    def run(
        self,
        search_dir: Path = Path("output/"),
        reference_table_path: Path = Path("output/multi_fasta/reference.tsv"),
        output_path: Path = Path("output/ncbi/bankit_features.tbl"),
    ) -> None:
        logger.info("Running BankIT...")
        FEATURE_PATTERN = re.compile(r"^>Feature\s+(.+)")
        mapping = self._get_file_to_seqid_mappings(
            reference_table_path=reference_table_path
        )
        pharokka_tbl_files = find_files(dir=search_dir, expr="pharokka.tbl")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as out:
            for i, file in enumerate(pharokka_tbl_files):
                if i > 0:
                    out.write("\n")

                content = file.read_text(encoding="utf-8", errors="replace")
                first_line = content.split("\n", 1)[0].strip()
                match = FEATURE_PATTERN.match(first_line)

                if not match:
                    logger.warning(
                        f"Unexpected header format in {file.name}: {first_line}"
                    )
                    out.write(content)
                    continue

                old_name = match.group(1).strip()
                seq_id = mapping.get(old_name)
                if seq_id is None:
                    logger.warning(f"No SeqId found for '{old_name}' in {file.name}")
                    out.write(content)
                    continue

                first_newline = content.index("\n")
                out.write(f">Feature {seq_id}{content[first_newline:]}")

        logger.success(f"Wrote BankIT submission to {output_path}")
        logger.success("BankIT complete.")


if __name__ == "__main__":
    b = BankIT()
    b.run()
