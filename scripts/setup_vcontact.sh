#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories"
mkdir -p db/vcontact output/

echo "==> Creating vcontact_env..."
conda env remove -n vcontact_env -y 2>/dev/null || true
conda clean --all -y
conda create -n vcontact_env -c bioconda -c conda-forge python=3.10 vcontact3 vclust -y

# echo "==> Patching vConTACT3 profiles.py for pandas compatibility..."
# conda run -n vcontact_env python patch_vcontact3.py

echo "==> Preparing databases..."
conda run -n vcontact_env vcontact3 prepare_databases --get-version latest --set-location db/vcontact

echo "vcontact setup complete."
