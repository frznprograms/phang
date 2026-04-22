#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/phold output/

echo "==> Creating phold_env..."
conda env remove -n phold_env -y 2>/dev/null || true
ARCH=$(uname -m)
if [[ "$ARCH" == "arm64" ]]; then
    echo "    Detected Apple Silicon — using pytorch-first install order..."
    conda create -n phold_env python=3.12 -y
    conda run -n phold_env conda install pytorch::pytorch torchvision torchaudio -c pytorch -y
    conda run -n phold_env conda install -c conda-forge -c bioconda phold -y
else
    conda create -n phold_env -c conda-forge -c bioconda phold -y
fi

echo "==> Installing phold databases (~8GB, this will take a while)..."
conda run -n phold_env phold install -t 8 -d db/phold

echo "phold setup complete."