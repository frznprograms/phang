#!/usr/bin/env bash
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/conda_init.sh"

echo "==> Creating project directories..."
mkdir -p db/phastyle output/

echo "==> Creating phastyle_env (Python 3.12)..."
conda env remove -n phastyle_env -y 2>/dev/null || true
conda create -n phastyle_env python=3.12 -y

echo "==> Installing phastyle from GitHub..."
conda run -n phastyle_env python -m pip install git+https://github.com/nbrg-ppcu/prokbert.git
conda run -n phastyle_env python -m pip install "transformers<4.46" datasets

# echo "==> Cloning PhaStyle repo..."
# mkdir -p tools
# if [ -d "tools/phastyle" ]; then
#     echo "    tools/phastyle already exists, pulling latest..."
#     git -C tools/phastyle pull
# else
#     git clone https://github.com/nbrg-ppcu/PhaStyle.git tools/phastyle
# fi

echo "==> Patching missing 'import argparse' in PhaStyle.py..."
PHASTYLE_SCRIPT="tools/phastyle/bin/PhaStyle.py"
if ! grep -q "^import argparse" "$PHASTYLE_SCRIPT"; then
    python3 -c "
import pathlib
p = pathlib.Path('$PHASTYLE_SCRIPT')
p.write_text('import argparse\n' + p.read_text())
"
    echo "    Patched: added 'import argparse' to $PHASTYLE_SCRIPT"
else
    echo "    Already patched."
fi

echo "phastyle setup complete."
