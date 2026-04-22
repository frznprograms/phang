_find_conda() {
    if command -v conda &>/dev/null; then
        conda info --base
        return
    fi
    for candidate in \
        "$HOME/miniconda3" \
        "$HOME/anaconda3" \
        "$HOME/miniforge3" \
        "$HOME/mambaforge" \
        "/opt/miniconda3" \
        "/opt/anaconda3" \
        "/opt/homebrew/Caskroom/miniforge/base"
    do
        [ -f "$candidate/etc/profile.d/conda.sh" ] && echo "$candidate" && return
    done
    echo "ERROR: Could not find conda installation." >&2
    exit 1
}

CONDA_BASE=$(_find_conda)
source "$CONDA_BASE/etc/profile.d/conda.sh"