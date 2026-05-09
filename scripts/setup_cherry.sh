#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/phabox output/

echo "==> Creating phabox_env..."
conda env remove -n phabox_env -y 2>/dev/null || true
conda create -n phabox_env python=3.10 -y

echo "==> Installing PhaBOX from GitHub (avoids diamond 0.9.14 pin)..."
conda run -n phabox_env python -m pip install git+https://github.com/KennthShang/PhaBOX.git

echo "==> Installing missing runtime dependencies..."
conda run -n phabox_env python -m pip install \
    datasets \
    torch \
    transformers \
    numpy \
    pandas \
    biopython \
    tqdm \
    pyarrow \
    scipy \
    scikit-learn \
    networkx \
    matplotlib \
    seaborn \
    joblib \
    kcounter

echo "==> Installing CLI tools via conda (arm64-compatible)..."
conda install -n phabox_env -c bioconda -c conda-forge \
    diamond blast mcl prodigal-gv openjdk -y

echo "==> Downloading PhaBOX database v2.1..."
(
    cd db/phabox
    curl -L -o phabox_db_v2_1.zip \
        https://github.com/KennthShang/PhaBOX/releases/download/v2/phabox_db_v2_1.zip
    unzip -o phabox_db_v2_1.zip > /dev/null
    rm -f phabox_db_v2_1.zip
)

# echo "==> Rebuilding CRISPR BLAST database for local compatibility..."
# conda run -n phabox_env makeblastdb \
#     -in db/phabox/phabox_db_v2_1/crispr_db/allCRISPRs \
#     -dbtype nucl \
#     -out db/phabox/phabox_db_v2_1/crispr_db/allCRISPRs
#
echo "==> Rebuilding RefVirus Diamond database for local compatibility..."
conda run -n phabox_env diamond makedb \
    --in db/phabox/phabox_db_v2_1/RefVirus.faa \
    -d db/phabox/phabox_db_v2_1/RefVirus \
    --quiet

echo "PhaBOX setup complete."
