import shutil
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from loguru import logger

from src.utils.abc import Runnable
from src.utils.helpers import find_files, run_single
from src.utils.schemas import DefenseDetectConfig

_SYSTEMS = "defense_finder_systems.tsv"
_GENES = "defense_finder_genes.tsv"
_HMMER = "defense_finder_hmmer.tsv"
_EXPECTED_OUTPUTS = (_SYSTEMS, _GENES, _HMMER)


class DefenseDetectRunner(Runnable):
    def __init__(self, config: DefenseDetectConfig) -> None:
        self.config = config

    def _build_command(self, faa: Path, output_dir: Path, threads: int) -> list[str]:
        output_dir.mkdir(parents=True, exist_ok=True)
        return [
            "defense-finder",
            "run",
            "-A",
            "--skip-model-version-check",
            "--models-dir",
            str(self.config.database),
            "-w",
            str(threads),
            "-o",
            str(output_dir),
            str(faa),
        ]

    def _outputs_present(self, outdir: Path) -> bool:
        return all((outdir / name).exists() for name in _EXPECTED_OUTPUTS)

    def _normalise_outputs(self, outdir: Path) -> bool:
        """Defense-finder sometimes prefixes output filenames with the input
        stem (e.g. ``pharokka_defense_finder_systems.tsv``).  Rename them to
        the stable canonical names so downstream code can find them."""
        for name in _EXPECTED_OUTPUTS:
            stable = outdir / name
            if stable.exists():
                continue
            suffix = name.removeprefix("defense_finder_")
            matches = sorted(outdir.glob(f"*_defense_finder_{suffix}"))
            if not matches:
                return False
            shutil.copy2(matches[0], stable)
        return True

    def _safe_run(self, faa: Path, outdir: Path, threads: int) -> None:
        """Wrapper that copies to a temp dir when paths contain spaces
        (defense-finder chokes on them), then copies results back."""
        with tempfile.TemporaryDirectory(prefix="phang-defensefinder-") as tmp:
            tmp_root = Path(tmp)
            safe_faa = tmp_root / faa.name.replace(" ", "_")
            safe_outdir = tmp_root / "defensefinder_out"
            shutil.copy2(faa, safe_faa)

            cmd = self._build_command(faa=safe_faa, output_dir=safe_outdir, threads=threads)
            run_single(cmd, safe_faa, self.config.conda_env)

            # copy results back to the real output location
            outdir.mkdir(parents=True, exist_ok=True)
            for item in safe_outdir.iterdir():
                shutil.copy2(item, outdir / item.name)

    def _submit(self, faa: Path, threads: int) -> None:
        outdir = self.config.output_dir / faa.parent.name
        if not self.config.force and self._outputs_present(outdir):
            logger.info(f"Skipping {faa.parent.name}: outputs already present.")
            return
 
        if " " in str(faa) or " " in str(outdir):
            self._safe_run(faa, outdir, threads)
        else:
            cmd = self._build_command(faa=faa, output_dir=outdir, threads=threads)
            run_single(cmd, faa, self.config.conda_env)
 
        if not self._normalise_outputs(outdir):
            logger.error(f"DefenseFinder produced incomplete output for {faa.parent.name}.")
            return
 
    def run(self) -> None:
        logger.info("Running DefenseFinder...")
        try:
            faa_files = find_files(self.config.input_dir.expanduser(), expr="*.faa")
        except RuntimeError:
            logger.warning("No .faa files found in input directory!")
            return

        max_workers = min(len(faa_files), self.config.max_workers)
        threads_per_job = max(1, self.config.threads // max_workers)
        logger.info(
            f"Running {len(faa_files)} files | "
            f"{max_workers} parallel workers | "
            f"{threads_per_job} threads each."
        )
 
        with ProcessPoolExecutor(max_workers=max_workers) as ex:
            futures = {
                ex.submit(self._submit, faa, threads_per_job): faa
                for faa in faa_files
            }
            for future in as_completed(futures):
                faa = futures[future]
                try:
                    future.result()
                    logger.success(f"Completed: {faa.parent.name}")
                except Exception as e:
                    logger.error(f"Unhandled error for {faa.parent.name}: {e}")

        logger.success("DefenseFinder complete.")


if __name__ == "__main__":
    config = DefenseDetectConfig(
        input_dir=Path("output/pharokka/"),
        database="db/defensedetect",
        threads=8,
    )
    p = DefenseDetectRunner(config=config)
    p.run()