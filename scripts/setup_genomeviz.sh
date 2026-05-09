#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p output/viz

echo "==> Creating genomeviz_env..."
conda env remove -n genomeviz_env -y 2>/dev/null || true
conda create -n genomeviz_env python=3.10 -y

echo "==> Installing dependencies..."
conda run -n genomeviz_env python -m pip install \
    biopython \
    matplotlib \
    numpy \
    pydantic \
    loguru

# echo "==> Verifying installation..."
# conda run -n genomeviz_env python -c \
#     "from Bio import SeqIO; import matplotlib; from pydantic import BaseModel; from loguru import logger; print('OK')"

echo "GenomeViz setup complete."
