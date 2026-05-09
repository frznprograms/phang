#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/rbpdetect tools/ output/

echo "==> Creating rbpdetect_env (Python 3.10)..."
conda env remove -n rbpdetect_env -y 2>/dev/null || true
conda create -n rbpdetect_env python=3.10 -y

echo "==> Installing Python dependencies..."
conda run -n rbpdetect_env python -m pip install \
    torch \
    fair-esm \
    scikit-learn \
    biopython \
    transformers \
    pandas

# echo "==> Cloning PhageRBPdetection repo..."
# if [ -d "tools/rbpdetect" ]; then
#     echo "    tools/rbpdetect already exists, pulling latest..."
#     git -C tools/rbpdetect pull
# else
#     git clone https://github.com/dimiboeckaerts/PhageRBPdetection.git tools/rbpdetect
# fi

echo "==> Downloading RBPdetect v4 ESM-finetuned model from Zenodo..."
(
    cd db/rbpdetect
    curl -L -o RBPdetect_v4_ESMfine.zip \
        https://zenodo.org/records/14810759/files/RBPdetect_v4_ESMfine.zip
    unzip -o RBPdetect_v4_ESMfine.zip > /dev/null
    rm -f RBPdetect_v4_ESMfine.zip
)

echo "rbpdetect setup complete."
