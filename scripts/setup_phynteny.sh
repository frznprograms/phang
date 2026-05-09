#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/phynteny output/

echo "==> Creating phynteny_env (Python 3.10)..."
conda env remove -n phynteny_env -y 2>/dev/null || true
conda create -n phynteny_env python=3.10 -y

echo "==> Installing phynteny from GitHub..."
conda run -n phynteny_env python -m pip install git+https://github.com/susiegriggo/Phynteny.git

echo "==> Pinning setuptools for pkg_resources compatibility..."
conda run -n phynteny_env python -m pip install --force-reinstall "setuptools<72"

echo "==> Pinning biopython for SeqFeature.strand compatibility..."
conda run -n phynteny_env python -m pip install "biopython==1.81"

echo "==> Installing phynteny models..."
conda run -n phynteny_env install_models -o db/phynteny

echo "phynteny setup complete."
