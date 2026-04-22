from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from loguru import logger

from src.utils.abc import Runnable
from src.utils.helpers import detect_device, find_files, run_single
from src.utils.schemas import PholdConfig


class PholdRunner(Runnable):
    def __init__(self, config: PholdConfig) -> None:
        self.config = config

    def _build_command(self, gbk: Path, outdir: Path, threads: int) -> list[str]:
        outdir.mkdir(parents=True, exist_ok=True)
        cmd = [
            "phold", "run",
            "-i", str(gbk),
            "-o", str(outdir),
            "-d", str(self.config.database),
            "-t", str(threads),
        ]
        if self.config.force:
            cmd.append("-f")
        
        device = detect_device()
        if device == "cuda":
            cmd.append("--foldseek_gpu")
        elif device != "mps":
            cmd.append("--cpu")

        return cmd

    def _outputs_present(self, outdir: Path) -> bool:
        return (outdir / "phold.gbk").exists()

    def run(self) -> None:
        logger.info("Running Phold...")
        use_mps = detect_device() == "mps"
        if use_mps:
            logger.warning("Apple Silicon detected: running phold with MPS (omitting --cpu).")

        try:
            gbk_files = find_files(self.config.input_dir.expanduser(), expr="*.gbk")
        except RuntimeError:
            logger.warning("No pharokka.gbk files found in input directory!")
            return

        max_workers = min(len(gbk_files), self.config.max_workers)
        threads_per_job = max(1, self.config.threads // max_workers)
        logger.info(
            f"Running {len(gbk_files)} files | "
            f"{max_workers} parallel workers | "
            f"{threads_per_job} threads each."
        )

        def _submit(gbk: Path) -> None:
            outdir = self.config.output_dir / gbk.parent.name
            if not self.config.force and self._outputs_present(outdir):
                logger.info(f"Skipping {gbk.parent.name}: outputs already present.")
                return
            cmd = self._build_command(gbk, outdir, threads_per_job)
            run_single(cmd, gbk, self.config.conda_env)

        if use_mps:
            # GPU serialises itself, so no benefit to parallelism
            for gbk in gbk_files:
                _submit(gbk)
        else:
            with ProcessPoolExecutor(max_workers=max_workers) as ex:
                futures = {ex.submit(_submit, gbk): gbk for gbk in gbk_files}
                for future in as_completed(futures):
                    gbk = futures[future]
                    try:
                        future.result()
                        logger.success(f"Completed: {gbk.stem}")
                    except Exception as e:
                        logger.error(f"Unhandled error for {gbk.stem}: {e}")

        logger.success("Phold complete.")

if __name__ == "__main__":
    config = PholdConfig(
        input_dir=Path("output/pharokka"),
    )
    p = PholdRunner(config=config)
    p.run()