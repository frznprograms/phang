from pathlib import Path

from loguru import logger
import polars as pl
from src.utils.abc import Runnable
from src.utils.helpers import find_files, parse_fasta_file
from src.utils.schemas import ConformConfig, MultiFasta


class ConformMultiFasta(Runnable):
    def __init__(self, config: ConformConfig) -> None:
        self.config = config

    def _wrap_sequence(self, seq: str) -> str:
        width = self.config.wrap_width or 80
        return "\n".join(seq[i : i + width] for i in range(0, len(seq), width))

    def run(self) -> pl.LazyFrame:
        logger.info("Running Conform...")
        output_dir = Path(self.config.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        out_fasta_path = output_dir / "output.fasta"
        ref_path = output_dir / "reference.tsv"

        rows: list[dict] = []
        seq_id = 1

        with out_fasta_path.open("w", encoding="utf-8") as out_f:
            for file_path in find_files(self.config.input_dir, expr="*.fasta"):
                multi_fasta: MultiFasta = parse_fasta_file(path=file_path)

                for seq in multi_fasta.all_sequences:
                    try:
                        cleaned_sequence = self._wrap_sequence(seq.sequence)
                        # write FASTA record
                        out_f.write(
                            f">Seq{seq_id} [organism={self.config.organism_field}{seq.raw_header}]".rstrip()
                            + "\n"
                        )
                        out_f.write(cleaned_sequence)
                        out_f.write("\n")
                        out_f.write("\n")

                        rows.append(
                            {
                                "SeqId": seq_id,
                                "InputFile": seq.path,
                                "OldHeader": seq.raw_header,
                                "OrganismField": f"{self.config.organism_field}",
                            }
                        )

                        logger.debug(f"Processed sequence {seq_id} successfully.")
                    except Exception as e:
                        logger.warning(f"Error writing fasta output at seq {seq_id}")
                        raise e

                    seq_id += 1

        df = pl.DataFrame(rows)
        df.write_csv(ref_path, separator="\t")

        logger.success("Conform complete.")
        return df.lazy()


if __name__ == "__main__":
    conform_config = ConformConfig(
        input_dir=Path("~/Downloads/test_fasta/"),
        wrap_width=80,
    )
    c = ConformMultiFasta(config=conform_config)
    c.run()
