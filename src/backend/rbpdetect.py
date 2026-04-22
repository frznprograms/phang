from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from loguru import logger

from src.utils.abc import Runnable
from src.utils.helpers import detect_device, find_files, run_single
from src.utils.schemas import RBPDetectConfig


class RBPDetectRunner(Runnable):
    def __init__(self, config: RBPDetectConfig) -> None:
        self.config = config

    def _build_command(self, faa: Path, output_dir: Path) -> list[str]:
        cmd = [
            "python",
            str(self.config.repo_dir / "PhageRBPdetect_v4" / "PhageRBPdetect_v4_inference.py"),
            "--input", str(faa),
            "--output", str(output_dir),
        ]

        # Point to the extracted model subdirectory
        esm_model = Path(self.config.model) / "RBPdetect_v4_ESMfine"
        if esm_model.exists():
            cmd.extend(["--model", str(esm_model)])
        else:
            cmd.extend(["--model", str(self.config.model)])

        device = detect_device()
        if device == "mps":
            # ESM-2 inference is unreliable on MPS; force CPU
            cmd.extend(["--device", "cpu"])
        elif device == "cuda":
            cmd.extend(["--device", "cuda"])
        else:
            cmd.extend(["--device", "cpu"])

        return cmd

    def _outputs_present(self, output_dir: Path) -> bool:
        return (output_dir / "rbp_predictions.csv").exists()

    def _submit(self, faa: Path) -> None:
        outdir = self.config.output_dir / faa.parent.name
        if not self.config.force and self._outputs_present(outdir):
            logger.info(f"Skipping {faa.parent.name}: outputs already present.")
            return
        cmd = self._build_command(faa=faa, output_dir=outdir)
        run_single(cmd, faa, self.config.conda_env)

    def run(self) -> None:
        logger.info("Running RBPDetect...")
        try:
            faa_files = find_files(self.config.input_dir.expanduser(), expr="*.faa")
        except RuntimeError:
            logger.warning("No .faa files found in input directory!")
            return

        max_workers = min(len(faa_files), self.config.max_workers)
        logger.info(
            f"Running {len(faa_files)} files | "
            f"{max_workers} parallel workers."
        )

        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futures = {ex.submit(self._submit, faa): faa for faa in faa_files}
            for future in as_completed(futures):
                faa = futures[future]
                try:
                    future.result()
                    logger.success(f"Completed: {faa.parent.name}")
                except Exception as e:
                    logger.error(f"Unhandled error for {faa.parent.name}: {e}")

        logger.success("RBPDetect complete.")


if __name__ == "__main__":
    config = RBPDetectConfig(
        input_dir=Path("output/pharokka/"),
        threads=8,
    )
    p = RBPDetectRunner(config=config)
    p.run()