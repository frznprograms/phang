from pathlib import Path
from typing import Any

from src.utils.abc import Runnable
from loguru import logger
from omegaconf import DictConfig, OmegaConf
from src.pipeline.registry import (
    REGISTRY,
    _import_class,
    _list_conda_envs,
    ensure_ready,
    resolve_order,
)


class Pipeline(Runnable):
    def __init__(
        self,
        cfg: DictConfig,
        components: list[str] | None = None,
    ) -> None:
        self.cfg = cfg
        all_names = list(REGISTRY.keys())
        selected = components or cfg.get("components", all_names)
        self.execution_order = resolve_order(selected)

    @classmethod
    def from_config(
        cls,
        config_path: str | Path = "config.yaml",
        components: list[str] | None = None,
        overrides: dict[str, Any] | None = None,
    ) -> "Pipeline":
        cfg = OmegaConf.load(config_path)
        if overrides:
            cfg = OmegaConf.merge(cfg, OmegaConf.create(overrides))
        return cls(cfg=cfg, components=components)

    def _build_runner(self, name: str) -> Any:
        meta = REGISTRY[name]
        config_cls = _import_class(meta.config_cls_path)
        runner_cls = _import_class(meta.runner_cls_path)

        component_cfg = OmegaConf.to_container(
            self.cfg.get(name, OmegaConf.create({})),
            resolve=True,
        )
        config = config_cls(**component_cfg)
        return runner_cls(config=config) if name != "bankit" else runner_cls()

    def setup(self) -> None:
        existing_envs = _list_conda_envs()
        logger.info(f"Found {len(existing_envs)} existing conda environments.")

        for name in self.execution_order:
            meta = REGISTRY[name]
            ensure_ready(meta, existing_envs)

    def run(self) -> None:
        logger.info(
            f"Pipeline execution order: {' → '.join(self.execution_order)}"
        )
        self.setup()

        for name in self.execution_order:
            logger.info(f"{'─' * 40}")
            logger.info(f"Running: {name}")
            try:
                runner = self._build_runner(name)
                runner.run()
                logger.success(f"Finished: {name}")
            except Exception as e:
                logger.error(f"Failed: {name} — {e}")
                raise


if __name__ == "__main__":
    p = Pipeline.from_config("config.yaml")
    p.run()
