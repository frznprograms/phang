from pathlib import Path
import re

from src.app.utils.schemas import MultiFasta, SingleFasta


def parse_fasta_file(path: Path) -> MultiFasta:
    raw_header: str = ""
    header_in_brackets: str = ""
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
                            orig_id=int(raw_header[1:5]),
                            raw_header=raw_header,
                            header_in_brackets=header_in_brackets,
                            sequence="".join(seq_parts),
                        )
                    )
                raw_header = line[1:].strip()  # ignore the >
                find_brackets_regex = re.compile(r"\[(.*?)\]")
                m = find_brackets_regex.search(raw_header)
                header_in_brackets = m.group(1) if m else ""
                seq_parts = []
            else:
                seq_parts.append(line)

        # flush last entry if required
        if raw_header:
            res.append(
                SingleFasta(
                    path=str(path.resolve()),
                    orig_id=int(raw_header[1:5]),
                    raw_header=raw_header,
                    header_in_brackets=header_in_brackets,
                    sequence="".join(seq_parts),
                )
            )

        return MultiFasta(res)
