<div align="center">
  <img src="assets/icon.png" alt="Icon">
</div>

# Phang: Comprehensive Report Card for Phage Genomes

## Background

Phang is an end-to-end bioinformatics pipeline designed to give researchers and clinicians a complete genomic picture of novel phages. Starting from an input fasta sequence, the pipeline **automates three major deliverables**:

1. Auto-formatted NCBI BankIt submission package: a single multi-fasta and five feature tables
2. Clinical Report Card: a structured preliminary therapeutic suitability assessment for phage therapy contexts
3. Detailed Research Report: a comprehensive genomic characterisation document for novel phages

## Authors

1. Shane Bharathan, NUS Data Science
2. Sean Pang, NTU Interdisciplinary graduate program, Institute for Digital Molecular Analytics and Science

Supervised by: Assoc Prof. Eric Yap Peng Huat, NTU Lee Kong Chian School of Medicine, Institute for Digital Molecular Analytics and Science


## Set Up

While we provide a user interface on our website, we offer an easy-to-use API in Python to support users who prefer to interact with the sequences on a more granular level.

We also require an installation of `conda`. We are aware that faster package managers like `uv` exist, but many established libraries for bioinformatic research are `conda`-dependent. For our project, we recommend using `miniconda` to maintain only the needed packages. Please refer to this [website](https://www.anaconda.com/docs/getting-started/miniconda/install) for more information.

The exact set up can be found in `scripts/init.sh`. You may run this shell script as an alternative to running the commands yourself.

>> [!NOTE]
> Some programs like `pharo.py` which depend on Pharokka require installations in specific locations. We recommend using the defaults, but just take note that if you change the location of your downloads some code may break.

## Running the Pipeline

Our `Pipeline` object was designed to be adaptable and fully configurable from a single configuration file. The Pipeline will search for configurations at the path `src/conf` by default. For an example, please see the YAML file we provided under this directory.

You may optionally run individual components that make up the pipeline, but we recommend using the components as their standalone classes for simplicity. The pipeline is really more for users who wish to run all components in one call. For more details on each component and what it does, please refer to the file tree included below.
