from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from loguru import logger

from src.utils.abc import Runnable
from src.utils.schemas import PhaStyleConfig
from src.utils.helpers import run_single, find_files


class PhaStyleRunner(Runnable):
    def __init__(self, config: PhaStyleConfig) -> None:
        self.config = config

    def _build_command(self, fasta: Path) -> list[str]:
        output_dir = self.config.output_dir / fasta.stem
        output_dir.mkdir(parents=True, exist_ok=True)
        cmd = [
            "python", str(self.config.repo_dir / "bin" / "PhaStyle.py"),
            "--fastain", str(fasta),
            "--out", str(output_dir / "predictions.tsv"),
            "--ftmodel", self.config.model,
            "--batch-size", str(self.config.batch_size),
            "-c", str(self.config.num_cores)
        ]

        return cmd


    def run(self) -> None:
        logger.info("Running PhaStyle...")
        try:
            fasta_files = find_files(self.config.input_dir.expanduser(), expr="*.fasta")
        except RuntimeError:
            logger.warning("No fasta files found in input directory!")
            return

        max_workers = min(len(fasta_files), self.config.max_workers)
        threads_per_job = max(1, self.config.threads // max_workers)
        logger.info(
            f"Running {len(fasta_files)} files | "
            f"{max_workers} parallel workers | "
            f"{threads_per_job} threads each."
        )

        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futures = {
                ex.submit(run_single, self._build_command(fasta=fasta), fasta, self.config.conda_env): fasta
                for fasta in fasta_files
            }
            for future in as_completed(futures):
                fasta = futures[future]
                try:
                    future.result()
                    logger.success(f"Completed: {fasta.stem}")
                except Exception as e:
                    logger.error(f"Unhandled error for {fasta.stem}: {e}")

        logger.success("PhaStyle complete.")


if __name__ == "__main__":
    config = PhaStyleConfig(
        input_dir=Path("~/Downloads/test_fasta/"),
        output_dir="output/phastyle"
    )
    p = PhaStyleRunner(config=config)
    p.run()