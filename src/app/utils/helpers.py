from pathlib import Path
import subprocess

from loguru import logger

from src.app.utils.schemas import MultiFasta, SingleFasta


def run_single(cmd: list[str], fasta: Path):
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.success(f"Completed pharokka for: {fasta.stem}")
    except subprocess.CalledProcessError as e:
        logger.warning(f"Pharokka failed for {fasta.stem}. Skipping...")
        logger.error(e)


def find_files(dir: Path, expr: str) -> list[Path]:
    files = list(dir.expanduser().rglob(expr))
    if not files:
        logger.error("No .fasta files found in this folder")
        raise RuntimeError("No files of desired .fasta type found.")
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
