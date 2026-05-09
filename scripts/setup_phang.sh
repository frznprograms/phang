#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating phang_env (Python 3.12)..."
conda env remove -n phang_env -y 2>/dev/null || true
conda create -n phang_env python=3.12 -y

echo "==> Installing Python dependencies..."
conda run -n phang_env python -m pip install \
    polars \
    loguru \
    pydantic \
    hydra-core \
    omegaconf \
    ipykernel \
    matplotlib \
    biopython

conda activate phang_env

echo "phang setup complete."