from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from loguru import logger
from src.utils.abc import Runnable
from src.utils.helpers import find_files, run_single
from src.utils.schemas import PhyntenyConfig


class PhyntenyRunner(Runnable):
    def __init__(self, config: PhyntenyConfig) -> None:
        self.config = config

    def _build_command(self, gbk: Path, outdir: Path) -> list[str]:
        outdir.mkdir(parents=True, exist_ok=True)
        cmd = [
            "phynteny",
            str(gbk),
            "-o", str(outdir),
            "-m", str(self.config.models),
        ]
        if self.config.force:
            cmd.append("-f")

        return cmd

    def _outputs_present(self, outdir: Path) -> bool:
        return (outdir / "phynteny.gbk").exists()

    def run(self) -> None:
        logger.info("Running Phynteny...")
        try:
            gbk_files = find_files(self.config.input_dir.expanduser(), expr="*.gbk")
        except RuntimeError:
            logger.warning("No .gbk files found in input directory!")
            return

        max_workers = min(len(gbk_files), self.config.max_workers)
        logger.info(
            f"Running {len(gbk_files)} files | "
            f"{max_workers} parallel workers."
        )

        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futures = {}
            for gbk in gbk_files:
                outdir = self.config.output_dir / gbk.parent.name
                if not self.config.force and self._outputs_present(outdir):
                    logger.info(f"Skipping {gbk.parent.name}: outputs already present.")
                    continue
                cmd = self._build_command(gbk=gbk, outdir=outdir)
                futures[ex.submit(run_single, cmd, gbk, self.config.conda_env)] = gbk

            for future in as_completed(futures):
                gbk = futures[future]
                try:
                    future.result()
                    logger.success(f"Completed: {gbk.stem}")
                except Exception as e:
                    logger.error(f"Unhandled error for {gbk.stem}: {e}")

        logger.success("Phynteny complete.")


if __name__ == "__main__":
    phynteny_config = PhyntenyConfig(
        input_dir=Path("output/phold/"),
        models="db/phynteny",
        threads=4,
        force=True,
    )
    p = PhyntenyRunner(config=phynteny_config)
    p.run()