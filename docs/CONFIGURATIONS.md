# Configuring the Pipeline

Phang uses [Hydra](https://hydra.cc/) to manage its configuration. When the pipeline starts, Hydra reads `src/conf/config.yaml`, which lists a set of *defaults*. Each default points to a YAML file in the matching subdirectory under `src/conf/`, and Hydra composes all of them into a single config object before the pipeline runs.

The composed config has one key per tool (e.g. `pharokka`, `phold`), and each key's values come from that tool's default YAML file.

## Option 1: Add a New Config File and Swap It In

To create a custom configuration for a tool, add a new YAML file to that tool's config directory and reference it by name in the `overrides` list.

**Step 1.** Create `src/conf/pharokka/pharokka_fast.yaml` with your custom values:

```yaml
conda_env: "pharokka_env"
input_dir: "data/"
output_dir: "output/pharokka/"
database: "db/pharokka"
threads: 16
force: true
```

**Step 2.** Pass the file name as a config group override when building the pipeline. The string `"pharokka=pharokka_fast"` tells Hydra to load `pharokka_fast.yaml` instead of `pharokka_default.yaml`:

```python
from src.pipeline import Pipeline

p = Pipeline.build(
    config_dir="src/conf",
    overrides=["pharokka=pharokka_fast"],
)
p.run()
```

To change the defaults permanently for everyone, edit the relevant values in `src/conf/pharokka/pharokka_default.yaml` directly.

## Option 2: Runtime Overrides and Selective Tool Activation

### Overriding Specific Values

Use dot-notation override strings to change individual values at runtime without touching any files. Any key you omit keeps its default value.

```python
from src.pipeline import Pipeline

p = Pipeline.build(
    config_dir="src/conf",
    overrides=[
        "pharokka.threads=16",
        "phold.threads=16",
        "phold.force=false",
    ],
)
p.run()
```

### Activating Only Specific Tools

Pass a `components` list to run only the tools you need. The pipeline resolves dependencies automatically. Any required upstream tools are included even if you do not list them explicitly.

```python
from src.pipeline import Pipeline

p = Pipeline.build(
    config_dir="src/conf",
    components=["phynteny"],
)
p.run()
```

Requesting `phynteny` alone is sufficient. The pipeline sees that `phynteny` depends on `phold`, which in turn depends on `pharokka`, and includes both automatically.

### Combining All Three

`overrides`, `components`, and a custom config file can all be used together:

```python
from src.pipeline import Pipeline

p = Pipeline.build(
    config_dir="src/conf",
    components=["pharokka", "phold"],
    overrides=["pharokka=pharokka_fast", "phold.threads=16"],
)
p.run()
```
