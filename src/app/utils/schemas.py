from pydantic import BaseModel


class SingleFasta(BaseModel):
    path: str
    orig_id: int
    raw_header: str
    header_in_brackets: str
    sequence: str


class MultiFasta(BaseModel):
    all_sequences: list[SingleFasta]
