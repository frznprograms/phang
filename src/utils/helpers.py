import os
import platform
import sys
from pathlib import Path
import subprocess

from loguru import logger

from src.utils.schemas import MultiFasta, SingleFasta

_MAIN_PID = os.getpid()


def run_single(cmd: list[str], file: Path, conda_env: str, timeout: int = 3600) -> None:
    if os.getpid() != _MAIN_PID:
        logger.remove()
        logger.add(sys.stderr, colorize=True)

    cmd = ["conda", "run", "--no-capture-output", "-n", conda_env] + cmd
    try:
        subprocess.run(cmd, capture_output=False, check=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        logger.error(f"Timed out after {timeout}s for {file.stem}. Skipping...")
    except subprocess.CalledProcessError as e:
        logger.warning(f"Failed for {file.stem}. Skipping...")
        logger.error(e)


def detect_device() -> str:
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        return "mps"
    try:
        result = subprocess.run(
            ["nvidia-smi"], capture_output=True, timeout=5,
        )
        if result.returncode == 0:
            return "cuda"
    except Exception:
        return "cpu"
    
    return "cpu"


def find_files(dir: Path, expr: str) -> list[Path]:
    files = list(dir.expanduser().rglob(expr))
    if not files:
        logger.error("No files found in this folder")
        raise RuntimeError("No files of desired type found.")
    return [p.resolve() for p in files]


def parse_fasta_file(path: Path) -> MultiFasta:
    raw_header: str = ""
    seq_parts: list[str] = []

    res = []
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            if line.startswith(">"):
                # flush previous entry
                if raw_header:
                    res.append(
                        SingleFasta(
                            path=str(path.resolve()),
                            raw_header=raw_header,
                            sequence="".join(seq_parts),
                        )
                    )
                raw_header = line[1:].strip()  # ignore the >
                seq_parts = []
            else:
                seq_parts.append(line)

        # flush last entry if required
        if raw_header:
            res.append(
                SingleFasta(
                    path=str(path.resolve()),
                    raw_header=raw_header,
                    sequence="".join(seq_parts),
                )
            )

    return MultiFasta(all_sequences=res)


if __name__ == "__main__":
    fasta_files = find_files(dir=Path("~/Downloads/test_fasta/"), expr="*.fasta")
    print(len(fasta_files))