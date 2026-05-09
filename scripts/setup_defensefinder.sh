#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/defensedetect output/

echo "==> Creating defensedetect_env..."
conda env remove -n defensedetect_env -y 2>/dev/null || true
conda create -n defensedetect_env python=3.10 -y

echo "==> Installing runtime dependencies (hmmer, prodigal)..."
conda install -n defensedetect_env -c bioconda -c conda-forge hmmer prodigal -y

echo "==> Installing DefenseFinder from PyPI..."
conda run -n defensedetect_env python -m pip install mdmparis-defense-finder

echo "==> Downloading DefenseFinder models..."
conda run -n defensedetect_env defense-finder update --models-dir db/defensedetect

echo "DefenseFinder setup complete."
