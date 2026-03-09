from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from loguru import logger

from src.app.utils.helpers import find_files, run_single
from src.app.utils.schemas import PharokkaConfig


class PharokkaRunner:
    def __init__(self, config: PharokkaConfig) -> None:
        self.config = config

    def _build_command(self, fasta: Path, threads: int):
        output_dir = self.config.output_dir / fasta.stem
        output_dir.mkdir(parents=True, exist_ok=True)
        cmd = [
            "pharokka.py",
            "-i",
            str(fasta),
            "-o",
            str(output_dir),
            "-d",
            str(self.config.database),
            "-t",
            str(threads),
        ]
        if self.config.force:
            cmd.append("-f")

        return cmd

    def run(self):
        fasta_files = find_files(self.config.input_dir.expanduser(), expr="*.fasta")
        if not fasta_files:
            logger.warning("No fasta files found in input directory!")
            return

        max_workers = min(len(fasta_files), self.config.threads)
        threads_per_job = max(1, self.config.threads // max_workers)
        logger.info(
            f"Running {len(fasta_files)} files | "
            f"{max_workers} parallel workers | "
            f"{threads_per_job} threads each."
        )

        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futures = {}
            for fasta in fasta_files:
                cmd = self._build_command(fasta=fasta, threads=threads_per_job)
                futures[ex.submit(run_single, cmd, fasta)] = fasta

            for future in futures:
                future.result()


if __name__ == "__main__":
    pharokka_config = PharokkaConfig(
        input_dir=Path("~/Downloads/test_fasta/"),
        database="db/",
        threads=8,
        force=True,
    )
    p = PharokkaRunner(config=pharokka_config)
    p.run()
