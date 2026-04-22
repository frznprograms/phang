#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/pharokka output/

echo "==> Creating pharokka_env..."
conda env remove -n pharokka_env -y 2>/dev/null || true
conda create -n pharokka_env -c bioconda pharokka -y

echo "==> Installing pharokka databases..."
conda run -n pharokka_env install_databases.py -o db/pharokka

echo "pharokka setup complete."