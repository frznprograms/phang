from pathlib import Path
import re

from loguru import logger
import polars as pl
from src.app.utils.helpers import parse_fasta_file
from src.app.utils.schemas import ConformConfig, MultiFasta


PHAGE_NAME_RE = re.compile(r"([A-Za-z0-9]+)$")


class ConformMultiFasta:
    def __init__(self, config: ConformConfig) -> None:
        self.config = config

    def _find_files(self) -> list[Path]:
        files = list(self.config.root_dir.rglob("*.fasta"))
        if not files:
            logger.error("No .fasta files found in this folder")
            raise RuntimeError("No files of desired .fasta type found.")
        return [p.resolve() for p in files]

    def _wrap_sequence(self, seq: str) -> str:
        width = self.config.wrap_width or 80
        return "\n".join(seq[i : i + width] for i in range(0, len(seq), width))

    def _extract_phage_name(self, header: str | None) -> str:
        if not header:
            return "unknown"
        m = PHAGE_NAME_RE.search(header.strip())
        return m.group(1) if m else "unknown"

    def run(self) -> pl.LazyFrame:
        output_dir = Path(self.config.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        out_fasta_path = output_dir / "output.fasta"
        ref_path = output_dir / "reference.tsv"

        rows: list[dict] = []
        seq_id = 1

        with out_fasta_path.open("w", encoding="utf-8") as out_f:
            for file_path in self._find_files():
                multi_fasta: MultiFasta = parse_fasta_file(path=file_path)

                for seq in multi_fasta.all_sequences:
                    cleaned_sequence = self._wrap_sequence(seq.sequence)

                    header = seq.header_in_brackets  # may be None
                    phage_name = self._extract_phage_name(header)
                    if phage_name == "unknown":
                        logger.warning(
                            f"Name not found for phage {seq.orig_id} in {seq.path}"
                        )

                    # write FASTA record
                    out_f.write(f">Seq{seq_id} {header or ''}".rstrip() + "\n")
                    out_f.write(cleaned_sequence + "\n")

                    rows.append(
                        {
                            "SeqId": seq_id,
                            "InputFile": seq.path,
                            "InputFileSeq": seq.orig_id,
                            "OldHeader": seq.raw_header,
                            "OrganismField": f"{self.config.organism_field}phage_name",
                        }
                    )

                    logger.debug(f"Processed sequence {seq_id} successfully.")
                    seq_id += 1

        df = pl.DataFrame(rows)
        df.write_csv(ref_path, separator="\t")

        return df.lazy()


if __name__ == "__main__":
    conform_config = ConformConfig(
        root_dir="~/Downloads/multi_fasta_example",
        output_dir="output/",
        # wrap_width=80,
        # organism_field="seanpang",
    )
    c = ConformMultiFasta(config=conform_config)
    c.run()
