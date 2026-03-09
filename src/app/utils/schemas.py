from pathlib import Path

from pydantic import BaseModel


class SingleFasta(BaseModel):
    path: str
    raw_header: str
    sequence: str


class MultiFasta(BaseModel):
    all_sequences: list[SingleFasta]


class ConformConfig(BaseModel):
    input_dir: Path
    output_dir: Path = Path("output/multi_fasta")
    wrap_width: int = 80
    organism_field: str = "Acinetobacter_phage_"


class PharokkaConfig(BaseModel):
    input_dir: Path
    output_dir: Path = Path("output/pharokka/")
    database: str = "db/"
    threads: int = 4
    force: bool = True
