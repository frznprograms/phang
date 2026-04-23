import importlib
import json
import subprocess
from graphlib import TopologicalSorter
from pathlib import Path
from typing import Any

from hydra import compose, initialize_config_dir
from hydra.core.global_hydra import GlobalHydra
from loguru import logger
from omegaconf import DictConfig, OmegaConf

from src.pipeline.registry import REGISTRY, ComponentMeta
from src.utils.abc import Runnable
from src.utils.helpers import find_files


class Pipeline(Runnable):
    @classmethod
    def build(
        cls,
        config_dir: str | Path = "src/conf",
        components: list[str] | None = None,
        overrides: list[str] | None = None,
    ) -> "Pipeline":
        logger.debug("build() called.")
        abs_dir = str(Path(config_dir).resolve())
        logger.debug(f"Loading config from: {abs_dir}")
        cfg = cls._load_config(abs_dir, overrides or [])
        logger.debug("Config loaded. Constructing Pipeline...")
        instance = cls(cfg=cfg, components=components)
        logger.debug("Pipeline constructed.")
        return instance

    @staticmethod
    def _load_config(config_dir: str, overrides: list[str]) -> DictConfig:
        logger.debug("Clearing Hydra global state...")
        GlobalHydra.instance().clear()
        logger.debug("Initialising Hydra config dir...")
        with initialize_config_dir(config_dir=config_dir, version_base=None):
            logger.debug("Composing config...")
            cfg = compose(config_name="config", overrides=overrides)
            logger.debug("Config composed.")
            return cfg

    def _resolve_order(self, selected: list[str]) -> list[str]:
        logger.debug(f"Resolving execution order for {len(selected)} component(s)...")
        for name in selected:
            if name not in REGISTRY:
                raise ValueError(f"Unknown component: '{name}'")

        needed: set[str] = set()

        def _collect(name: str) -> None:
            if name in needed:
                return
            needed.add(name)
            for dep in REGISTRY[name].requires:
                _collect(dep)

        for s in selected:
            _collect(s)

        graph = {name: set(REGISTRY[name].requires) for name in needed}
        logger.debug(f"Checking for dependency cycles across {len(graph)} component(s)...")
        list(TopologicalSorter(graph).static_order())  # raises CycleError if circular
        order = sorted(needed, key=lambda n: REGISTRY[n].priority)
        logger.debug(f"Resolved order: {order}")
        return order

    def __init__(
        self,
        cfg: DictConfig,
        components: list[str] | None = None,
    ) -> None:
        logger.debug("Pipeline.__init__() called.")
        self.config = cfg
        all_names = list(REGISTRY.keys())
        selected = components or cfg.get("components", all_names)
        logger.debug(f"Selected components: {selected}")
        self.execution_order = self._resolve_order(selected)
        logger.debug("Pipeline.__init__() complete.")

    def _env_ready(self, meta: ComponentMeta, existing_envs: set[str]) -> bool:
        if not meta.conda_env:
            return True
        return meta.conda_env in existing_envs

    def _db_ready(self, meta: ComponentMeta) -> bool:
        if not meta.db_dir:
            return True
        db_path = Path(meta.db_dir)
        return db_path.exists() and any(db_path.iterdir())

    def _ensure_ready(self, meta: ComponentMeta, existing_envs: set[str]) -> None:        
        env_ok = self._env_ready(meta, existing_envs)
        db_ok = self._db_ready(meta)

        if env_ok and db_ok:
            return

        if not meta.setup_script:
            missing = []
            if not env_ok:
                missing.append(f"conda env '{meta.conda_env}'")
            if not db_ok:
                missing.append(f"database '{meta.db_dir}'")
            raise RuntimeError(
                f"Component '{meta.name}' requires {', '.join(missing)} "
                f"but has no setup script configured."
            )

        logger.info(f"Setting up {meta.name} (env={env_ok}, db={db_ok})...")
        script = Path(meta.setup_script)
        if not script.exists():
            raise FileNotFoundError(f"Setup script not found: {script}")

        subprocess.run(["bash", str(script)], check=True)
        logger.success(f"Setup complete for {meta.name}.")

    def _list_conda_envs(self) -> set[str]:
        try:
            result = subprocess.run(
                ["conda", "env", "list", "--json"],
                capture_output=True, text=True, check=True,
            )
            data = json.loads(result.stdout)
            return {Path(p).name for p in data.get("envs", [])}
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("Could not query conda environments.")
            return set()

    def setup(self) -> None:
        existing_envs = self._list_conda_envs()
        logger.info(f"Found {len(existing_envs)} existing conda environments.")

        for name in self.execution_order:
            meta = REGISTRY[name]
            self._ensure_ready(meta, existing_envs)

    @staticmethod
    def _import_class(dotted: str) -> type:
        module_path, cls_name = dotted.rsplit(".", 1)
        mod = importlib.import_module(module_path)
        return getattr(mod, cls_name)

    def _build_runner(self, name: str) -> Any:
        meta = REGISTRY[name]
        config_cls = self._import_class(meta.config_cls_path)
        runner_cls = self._import_class(meta.runner_cls_path)

        component_cfg = OmegaConf.to_container(
            self.config.get(name, OmegaConf.create({})),
            resolve=True,
        )
        config = config_cls(**component_cfg)
        return runner_cls(config=config) if name != "bankit" else runner_cls()

    def run(self, skip_setup: bool = False) -> None:
        logger.info("Running pipeline...")
        logger.info(
            f"Pipeline execution order: {' → '.join(self.execution_order)}"
        )
        if skip_setup:
            logger.warning("Skipping setup steps")
        else:
            self.setup()

        for name in self.execution_order:
            logger.info(f"{'─' * 40}")
            logger.info(f"Running: {name}")
            try:
                runner = self._build_runner(name)
                runner.run()
            except Exception as e:
                logger.error(f"Failed: {name} — {e}")
                raise # TODO: change to continue once community finds common bugs


if __name__ == "__main__":
    _conf_dir = Path(__file__).parent.parent / "conf"
    p = Pipeline.build(config_dir=_conf_dir)
    p.run()
