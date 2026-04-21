#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Making all scripts executable..."
chmod +x "$SCRIPT_DIR"/*.sh

echo "==> Configuring conda channels..."
conda config --add channels defaults
conda config --add channels bioconda
conda config --add channels conda-forge

bash "$SCRIPT_DIR/setup_phang.sh"
bash "$SCRIPT_DIR/setup_pharokka.sh"
bash "$SCRIPT_DIR/setup_phold.sh"
bash "$SCRIPT_DIR/setup_phynteny.sh"
bash "$SCRIPT_DIR/setup_cherry.sh"
bash "$SCRIPT_DIR/setup_defensefinder.sh"
bash "$SCRIPT_DIR/setup_vcontact.sh"
bash "$SCRIPT_DIR/setup_phastyle.sh"
bash "$SCRIPT_DIR/setup_rbpdetect.sh"
bash "$SCRIPT_DIR/setup_deposcope.sh"
bash "$SCRIPT_DIR/setup_genomeviz.sh"

echo ""
echo "Setup complete."
echo "Environments created: phang_env | pharokka_env | phold_env | phynteny_env | phabox_env | defensedetect_env | vcontact_env | phastyle_env | rbpdetect_env | deposcope_env | genomeviz_env"
echo "Run the pipeline with: conda run -n phang_env python main.py"
