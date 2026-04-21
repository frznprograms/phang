from pathlib import Path

from loguru import logger
import polars as pl

from src.utils.abc import Runnable
from src.utils.helpers import run_single
from src.utils.schemas import CherryConfig


class CherryRunner(Runnable):
    def __init__(self, config: CherryConfig) -> None:
        self.config = config

    def _build_command(self, fasta: Path, output_dir: Path) -> list[str]:
        return [
            "phabox2",
            "--task", "cherry",
            "--contigs", str(fasta),
            "--outpth", str(output_dir),
            "--dbdir", str(self.config.database),
            "--threads", str(self.config.threads),
            "--len", str(self.config.min_length),
        ]

    def _outputs_present(self, output_dir: Path) -> bool:
        return (output_dir / "final_prediction" / "cherry_prediction.tsv").exists()

    def normalize_cherry_output(self, outdir: Path) -> Path:
        raw = outdir / "final_prediction" / "cherry_prediction.tsv"
        out = outdir / "host_prediction.tsv"  # keep TSV, less quoting grief

        df = pl.read_csv(raw, separator="\t")

        host_col = next(
            (c for c in ("Host", "Host_NCBI", "Host_GTDB") if c in df.columns),
            None,
        )
        score_col = "CHERRYScore" if "CHERRYScore" in df.columns else "Score"

        df.select(
            pl.col("Accession").alias("accession"),
            pl.col("Length").alias("length"),
            (pl.col(host_col) if host_col else pl.lit("")).alias("host"),
            pl.col(score_col).alias("score"),
            pl.col("Method").alias("method") if "Method" in df.columns else pl.lit("").alias("method"),
        ).write_csv(out, separator="\t")

        return out


    def run(self) -> None:
        logger.info("Running CHERRY...")
        fasta = self.config.input_dir.expanduser()
        if not fasta.is_file():
            logger.error(f"Expected a single multi-FASTA file, got: {fasta}")
            return

        output_dir = self.config.output_dir / fasta.stem
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(
            f"Running PhaBOX2/CHERRY on {fasta.name} "
            f"with {self.config.threads} threads (single multi-FASTA, internal parallelism)."
        )

        cmd = self._build_command(fasta=fasta, output_dir=output_dir)
        run_single(cmd, fasta, self.config.conda_env)
        raw = output_dir / "final_prediction" / "cherry_prediction.tsv"
        if not raw.exists() or raw.stat().st_size == 0:
            logger.error(f"CHERRY did not produce output for {fasta.stem}; skipping normalisation.")
            return
        self.normalize_cherry_output(outdir=output_dir)

        logger.success(f"Completed: {fasta.stem}")
        logger.success("CHERRY complete.")



if __name__ == "__main__":
    cherry_config = CherryConfig(
        input_dir=Path("output/multi_fasta/output.fasta"),
        database="db/phabox/phabox_db_v2_1",
        threads=8,
    )
    p = CherryRunner(config=cherry_config)
    p.run()
