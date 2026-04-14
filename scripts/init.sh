#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# add conda channel configurations
echo "==> Configuring conda channels..."
conda config --add channels defaults
conda config --add channels bioconda
conda config --add channels conda-forge

bash "$SCRIPT_DIR/setup_pharokka.sh"
bash "$SCRIPT_DIR/setup_phold.sh"
bash "$SCRIPT_DIR/setup_phang.sh"

echo ""
echo "Setup complete."
echo "Environments created: phang_env | pharokka_env | phold_env"
echo "Run the pipeline with: conda run -n phang_env python main.py"