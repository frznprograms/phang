from pydantic import BaseModel
from pathlib import Path


class SingleFasta(BaseModel):
    path: str
    raw_header: str
    sequence: str


class MultiFasta(BaseModel):
    all_sequences: list[SingleFasta]


class ConformConfig(BaseModel):
    root_dir: Path
    output_dir: Path
    wrap_width: int = 80
    organism_field: str = "Acinetobacter_phage_"


class PharokkaConfig(BaseModel):
    input: str
    output: str
    database: str
    threads: int
    force: bool
