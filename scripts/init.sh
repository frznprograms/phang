#!bin/bash/

# uv preparation
uv venv .venv --python 3.12
uv sync

source .venv/bin/activate

# create directory for use by pharokka
mkdir db/

# prepare pharokka environment
conda config --add channels defaults
conda config --add channels bioconda
conda config --add channels conda-forge

conda create -n pharokka_env
conda activate pharokka_env
conda install -c bioconda pharokka

# install pharokka database to specified directory
install_databases.py -o db/
