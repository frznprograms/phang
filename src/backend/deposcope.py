from pathlib import Path

from loguru import logger

from src.utils.abc import Runnable
from src.utils.helpers import find_files, run_single
from src.utils.schemas import DeposcopeConfig


_ESM2_SUBDIR = "esm2_t12_35M_UR50D__fulltrain__finetuneddepolymerase.2103.4_labels"
_DPO_MODEL = "Deposcope.esm2_t12_35M_UR50D.2203.full.model"


class DeposcopeRunner(Runnable):
    def __init__(self, config: DeposcopeConfig) -> None:
        self.config = config

    def _resolve_esm2_dir(self) -> Path:
        esm2_parent = self.config.model_dir / _ESM2_SUBDIR
        if not esm2_parent.exists():
            raise FileNotFoundError(f"ESM-2 checkpoint dir not found: {esm2_parent}")

        for child in sorted(esm2_parent.iterdir()):
            if child.is_dir() and (child / "vocab.txt").exists():
                return child
        return esm2_parent

    def _resolve_dpo_model(self) -> Path:
        p = self.config.model_dir / _DPO_MODEL
        if not p.exists():
            raise FileNotFoundError(f"DepoScope classifier model not found: {p}")
        return p

    def _build_command(self, fasta: Path, output_csv: Path) -> list[str]:
        return [
            "python", str(self.config.repo_dir / "deposcope-predict.py"),
            "-i", str(fasta),
            "-o", str(output_csv),
            "--esm2", str(self._resolve_esm2_dir()),
            "--Dpo", str(self._resolve_dpo_model()),
        ]

    def _outputs_present(self, outdir: Path) -> bool:
        return (outdir / "deposcope_results.csv").exists()

    def run(self) -> None:
        logger.info("Running DepoScope...")
        fasta_files = find_files(self.config.input_dir.expanduser(), expr="*.fasta")
        logger.info(f"Running DepoScope on {len(fasta_files)} genome(s) sequentially.")

        for fasta in fasta_files:
            outdir = self.config.output_dir / fasta.stem
            if not self.config.force and self._outputs_present(outdir):
                logger.info(f"Skipping {fasta.stem}: outputs already present.")
                continue

            outdir.mkdir(parents=True, exist_ok=True)
            out_csv = outdir / "deposcope_results.csv"

            cmd = self._build_command(fasta=fasta, output_csv=out_csv)
            run_single(cmd, fasta, self.config.conda_env)
            logger.success(f"Completed: {fasta.stem}")

        logger.success("DepoScope complete.")


if __name__ == "__main__":
    config = DeposcopeConfig(
        input_dir=Path("~/Downloads/test_fasta/"),
        force=True,
    )
    p = DeposcopeRunner(config=config)
    p.run()
