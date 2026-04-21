import subprocess
from dataclasses import dataclass
from graphlib import TopologicalSorter
from pathlib import Path

from loguru import logger


@dataclass(frozen=True)
class ComponentMeta:
    name: str
    runner_cls_path: str
    config_cls_path: str
    conda_env: str = ""
    db_dir: str = ""
    setup_script: str = ""
    requires: tuple[str, ...] = ()
    priority: int = 50


REGISTRY: dict[str, ComponentMeta] = {}


def register(meta: ComponentMeta) -> None:
    REGISTRY[meta.name] = meta


def _import_class(dotted: str) -> type:
    module_path, cls_name = dotted.rsplit(".", 1)
    import importlib
    mod = importlib.import_module(module_path)
    return getattr(mod, cls_name)


def resolve_order(selected: list[str]) -> list[str]:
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
    order = list(TopologicalSorter(graph).static_order())
    order.sort(key=lambda n: (order.index(n), REGISTRY[n].priority))
    return order


def _list_conda_envs() -> set[str]:
    try:
        result = subprocess.run(
            ["conda", "env", "list", "--json"],
            capture_output=True, text=True, check=True,
        )
        import json
        data = json.loads(result.stdout)
        return {Path(p).name for p in data.get("envs", [])}
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.warning("Could not query conda environments.")
        return set()


def _env_ready(meta: ComponentMeta, existing_envs: set[str]) -> bool:
    if not meta.conda_env:
        return True
    return meta.conda_env in existing_envs


def _db_ready(meta: ComponentMeta) -> bool:
    if not meta.db_dir:
        return True
    db_path = Path(meta.db_dir)
    return db_path.exists() and any(db_path.iterdir())


def ensure_ready(meta: ComponentMeta, existing_envs: set[str]) -> None:
    env_ok = _env_ready(meta, existing_envs)
    db_ok = _db_ready(meta)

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


register(ComponentMeta(
    name="conform",
    runner_cls_path="src.backend.conform.ConformMultiFasta",
    config_cls_path="src.utils.schemas.ConformConfig",
    priority=0,
))

register(ComponentMeta(
    name="pharokka",
    runner_cls_path="src.backend.pharokka.PharokkaRunner",
    config_cls_path="src.utils.schemas.PharokkaConfig",
    conda_env="pharokka_env",
    db_dir="db/pharokka",
    setup_script="scripts/setup_pharokka.sh",
    priority=10,
))

register(ComponentMeta(
    name="cherry",
    runner_cls_path="src.backend.cherry.CherryRunner",
    config_cls_path="src.utils.schemas.CherryConfig",
    conda_env="phabox_env",
    db_dir="db/phabox/phabox_db_v2_1",
    setup_script="scripts/setup_cherry.sh",
    requires=("conform",),
    priority=10,
))

register(ComponentMeta(
    name="vcontact",
    runner_cls_path="src.backend.vcontact.VcontactRunner",
    config_cls_path="src.utils.schemas.VcontactConfig",
    conda_env="vcontact_env",
    db_dir="db/vcontact",
    setup_script="scripts/setup_vcontact.sh",
    priority=10,
))

register(ComponentMeta(
    name="phastyle",
    runner_cls_path="src.backend.phastyle.PhaStyleRunner",
    config_cls_path="src.utils.schemas.PhaStyleConfig",
    conda_env="phastyle_env",
    setup_script="scripts/setup_phastyle.sh",
    priority=10,
))

register(ComponentMeta(
    name="deposcope",
    runner_cls_path="src.backend.deposcope.DeposcopeRunner",
    config_cls_path="src.utils.schemas.DeposcopeConfig",
    conda_env="deposcope_env",
    db_dir="db/deposcope",
    setup_script="scripts/setup_deposcope.sh",
    priority=10,
))

register(ComponentMeta(
    name="phold",
    runner_cls_path="src.backend.phold.PholdRunner",
    config_cls_path="src.utils.schemas.PholdConfig",
    conda_env="phold_env",
    db_dir="db/phold",
    setup_script="scripts/setup_phold.sh",
    requires=("pharokka",),
    priority=20,
))

register(ComponentMeta(
    name="defensefinder",
    runner_cls_path="src.backend.defensefinder.DefenseDetectRunner",
    config_cls_path="src.utils.schemas.DefenseDetectConfig",
    conda_env="defensedetect_env",
    db_dir="db/defensedetect",
    setup_script="scripts/setup_defensefinder.sh",
    requires=("pharokka",),
    priority=20,
))

register(ComponentMeta(
    name="rbpdetect",
    runner_cls_path="src.backend.rbpdetect.RBPDetectRunner",
    config_cls_path="src.utils.schemas.RBPDetectConfig",
    conda_env="rbpdetect_env",
    db_dir="db/rbpdetect",
    setup_script="scripts/setup_rbpdetect.sh",
    requires=("pharokka",),
    priority=20,
))

register(ComponentMeta(
    name="phynteny",
    runner_cls_path="src.backend.phynteny.PhyntenyRunner",
    config_cls_path="src.utils.schemas.PhyntenyConfig",
    conda_env="phynteny_env",
    db_dir="db/phynteny",
    setup_script="scripts/setup_phynteny.sh",
    requires=("phold",),
    priority=30,
))

register(ComponentMeta(
    name="genomeviz",
    runner_cls_path="src.backend.genomeviz.GenomeVizRunner",
    config_cls_path="src.utils.schemas.GenomeVizConfig",
    requires=("phynteny",),
    priority=90,
))

register(ComponentMeta(
    name="bankit",
    runner_cls_path="src.backend.bankit.BankIT",
    config_cls_path="src.utils.schemas.BankITConfig",
    requires=("pharokka", "conform"),
    priority=95,
))
