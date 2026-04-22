from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from loguru import logger

from src.utils.abc import Runnable
from src.utils.helpers import find_files, run_single
from src.utils.schemas import VcontactConfig


class VcontactRunner(Runnable):
    def __init__(self, config: VcontactConfig) -> None:
        self.config = config

    def _build_command(self, fasta: Path, threads: int) -> list[str]:
        output_dir = self.config.output_dir / fasta.stem
        output_dir.mkdir(parents=True, exist_ok=True)
        cmd = ["vcontact3", "run",
            "--nucleotide", str(fasta),
            "--db-domain", "prokaryotes",
            "--db-path", str(self.config.database),
            "--db-version", "230",
            "--output", str(output_dir),
            "--threads", str(threads),
            "--exports", "cytoscape", "graphml", "ani",
        ]

        return cmd

    def run(self) -> None:
        logger.info("Running VContact3...")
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
                ex.submit(run_single, self._build_command(fasta=fasta, threads=threads_per_job), fasta, self.config.conda_env): fasta
                for fasta in fasta_files
            }
            for future in as_completed(futures):
                fasta = futures[future]
                try:
                    future.result()
                    logger.success(f"Completed: {fasta.stem}")
                except Exception as e:
                    logger.error(f"Unhandled error for {fasta.stem}: {e}")

        logger.success("VContact3 complete.")


if __name__ == "__main__":
    pharokka_config = VcontactConfig(
        input_dir=Path("~/Downloads/test_fasta/"),
        database="db/vcontact",
        threads=8,
    )
    p = VcontactRunner(config=pharokka_config)
    p.run()