# Phang: Comprehensive Report Card for Phage Genomes

## Background

In modern research, genomic sequencing for Phages comes in many inconsistent formats. To our knowledge, there is no unified code/library/package that handles common Phage genome manipulation and basic analysis on behalf of users. To address this loophole and source of frustration in many workflows, we present Phang - a webpage with API support to assist researchers around the world.

## Authors

1. Shane Bharathan, NUS Data Science
2. Sean Pang, NTU Biological Sciences

## Set Up

While we provide a user interface on our website, we offer an easy-to-use API in Python to support users who prefer to interact with the sequences on a more granular level.

This project uses the `uv` package manager, a lightning-fast package manager written in Rust. If you do not have it installed, please install the appropriate version for your operating system at this [download site](https://docs.astral.sh/uv/getting-started/installation/). Then run:

```{bash}
uv venv
uv sync
```
And that's it! For those who prefer to use pip instead, we also provide a `requirements.txt` file too:

```{bash}
uv venv
uv pip install -r requirements.txt
```
After running either of the above, activate your Python environment as per usual:

```{bash}
source .venv/bin/activate
```

## Running the Pipeline

Our `Pipeline` object was designed to be adaptable and fully configurable from a single configuration file. The Pipeline will search for configurations at the path `src/conf` by default. For an example, please see the YAML file we provided under this directory.

You may optionally run individual components that make up the pipeline, but we recommend using the components as their standalone classes for simplicity. The pipeline is really more for users who wish to run all components in one call. For more details on each component and what it does, please refer to the file tree included below.
