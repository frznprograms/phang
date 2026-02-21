from pydantic import BaseModel
from pathlib import Path


class SingleFasta(BaseModel):
    path: str
    orig_id: int
    raw_header: str
    header_in_brackets: str
    sequence: str


class MultiFasta(BaseModel):
    all_sequences: list[SingleFasta]


class ConformConfig(BaseModel):
    root_dir: Path
    output_dir: Path
    wrap_width: int
    organism_field: str


class PharokkaConfig(BaseModel):
    input: str
    output: str
    database: str
    threads: int
    force: bool
