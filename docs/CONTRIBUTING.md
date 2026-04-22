# Contributing to Phang

I am glad you are here and considering contributing. In the spirit of open source, I hope you found Phang a useful tool for your work. Please abide by the following guidelines when contributing.

## Community Standards

- **Be respectful.** I will not accept issues opened in bad faith or attempts to use this repository to direct abuse toward myself or others.
- **Communicate clearly.** It is more challenging to communicate issues over text, so let's communicate clearly to solve issues as fast as possible.
- **No bots.** Please do not use bots or AI to open issues or PRs.

## Bug Fixes and Issues

If you encounter an issue with using any of the code, feel free to open an issue, and I will respond as soon as I can. When you open an issue, please state:

1. What is the issue you encountered?
2. What was the code you ran and what was the full error traceback?
3. What operating system are you on and are you using CUDA GPUs?

## New Feature Requests

In the spirit of open source, I'm happy to take suggestions on what features you'd like to see implemented in this tool, or what other bioinformatics tools you'd like to see integrated here. It doesn't have to be phage-related! For new feature requests, please open an issue too, and state:

1. What is the new feature you'd like to see?
2. If it's a new tool, a link to the github or documentation where I can take a look.
3. What does the new feature or new tool do?

The next section details some conventions I hope everyone can follow if you wish to contribute to this repo **directly** via PRs.

## Code Structure and Quality

A few things to note about the repository structure. If you are contributing, feel free to use AI to help you verify that your code conforms to these rules.

- All tool implementations live in `src/backend/`. Each tool gets its own script.
- Each tool must inherit from `Runnable`, found in `src/utils/abc.py`. This keeps functionality consistent across the pipeline.
- Each tool must have a corresponding Pydantic `BaseModel` schema in `src/utils/schemas.py`. However, if a schema or some sort of configuration would not be of any help to the implementation, you may exercise you discretion to omit one. This is actually was done for `src/backend/bankit.py`.
- Each tool must also have a default configuration file at `src/conf/<tool_name>/<tool_name>_default.yaml`.
- If you are adding a new tool under `src/backend/`, you must also register it in `src/pipeline/registry.py`.
- All function signatures must be statically typed. Every parameter and every return value must have a type hint. Variables within a function body do not need type hints, but you are free to add them where the type is non-obvious.
- All functions must have docstrings in the following format:

```python
def some_function(arg1: SomeType) -> ReturnType:
    '''
    A short description of what this function does.
    If it is a helper function, state what it is meant to help.

    Args:
        arg1 (SomeType): What is this argument? What does it represent?

    Returns:
        ReturnType: What is this function returning?
    '''
```

- Private functions must start with an underscore, e.g. `def _some_private_func()`.
- Module-level docstrings (for the entire `.py` script) are optional.
- Format your imports using a good formatter such as `ruff` or `pyright`. Messy imports will not be accepted. You may choose to import at a nested level (i.e. not at the module level) if there is a compelling reason (e.g. performance) to scope an import.
- Helper functions that may be used anywhere in the repository belong in `src/utils/helpers.py`. Helper functions that are specific to a class should be defined as methods on that class.

## Getting Around the Repository

A file tree with descriptions is coming soon to help you navigate the repository, especially if this is your first time here.
