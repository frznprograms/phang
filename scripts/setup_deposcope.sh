#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/deposcope tools/ output/

echo "==> Creating deposcope_env (Python 3.10)..."
conda env remove -n deposcope_env -y 2>/dev/null || true
conda create -n deposcope_env python=3.10 -y

echo "==> Installing Python dependencies..."
conda run -n deposcope_env python -m pip install \
    torch \
    fair-esm \
    biopython \
    transformers \
    tqdm \
    pandas \
    scikit-learn \
    "setuptools<72" \
    protobuf \
    sentencepiece \
    phanotate

echo "==> Ensuring clang is available (required by phanotate)..."
if ! which clang > /dev/null 2>&1; then
    echo "    WARNING: clang not found. phanotate may fail at runtime."
    echo "    Install with: sudo apt install clang  (Linux) or xcode-select --install (macOS)"
fi

# echo "==> Cloning DepoScope repo..."
# if [ -d "tools/deposcope" ]; then
#     echo "    tools/deposcope already exists, pulling latest..."
#     git -C tools/deposcope pull
# else
#     git clone https://github.com/dimiboeckaerts/DepoScope.git tools/deposcope
# fi

echo "==> Downloading DepoScope models from Zenodo..."
(
    cd db/deposcope

    echo "    Downloading finetuned ESM-2 checkpoint..."
    curl -L -o esm2_t12_finetuned_depolymerases.zip \
        https://zenodo.org/records/10957073/files/esm2_t12_finetuned_depolymerases.zip
    unzip -o esm2_t12_finetuned_depolymerases.zip > /dev/null
    rm -f esm2_t12_finetuned_depolymerases.zip

    echo "    Downloading DepoScope classifier model..."
    curl -L -o Deposcope.esm2_t12_35M_UR50D.2203.full.model \
        https://zenodo.org/records/10957073/files/Deposcope.esm2_t12_35M_UR50D.2203.full.model
)

echo "deposcope setup complete."
