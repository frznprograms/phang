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
    conda_env: str = "pharokka_env"
    input_dir: Path
    output_dir: Path = Path("output/pharokka/")
    database: str = "db/pharokka"
    threads: int = 8
    max_workers: int = 4
    force: bool = True


class PholdConfig(BaseModel):
    conda_env: str = "phold_env"
    input_dir: Path
    output_dir: Path = Path("output/phold/")
    database: str = "db/phold"
    threads: int = 8
    max_workers: int = 1
    force: bool = True


class PhyntenyConfig(BaseModel):
    conda_env: str = "phynteny_env"
    input_dir: Path
    output_dir: Path = Path("output/phynteny/")
    models: str = "db/phynteny"
    threads: int = 8
    max_workers: int = 2
    force: bool = True


class PhaStyleConfig(BaseModel):
    conda_env: str = "phastyle_env"
    input_dir: Path
    output_dir: Path = Path("output/phastyle/")
    repo_dir: Path = Path("tools/phastyle/")
    model: str = "neuralbioinfo/PhaStyle-mini"
    batch_size: int = 196
    num_cores: int = 8
    max_workers: int = 1
    threads: int = 8


class CherryConfig(BaseModel):
    conda_env: str = "phabox_env"
    input_dir: Path
    output_dir: Path = Path("output/phabox/")
    database: str = "db/phabox/phabox_db_v2_1"
    threads: int = 8
    min_length: int = 0


class VcontactConfig(BaseModel):
    conda_env: str = "vcontact_env"
    input_dir: Path
    output_dir: Path = Path("output/vcontact/")
    database: str = "db/vcontact"
    threads: int = 8
    max_workers: int = 2


class DefenseDetectConfig(BaseModel):
    conda_env: str = "defensedetect_env"
    input_dir: Path
    output_dir: Path = Path("output/defensedetect/")
    database: str = "db/defensedetect"
    threads: int = 8
    max_workers: int = 4
    force: bool = True

class RBPDetectConfig(BaseModel):
    conda_env: str = "rbpdetect_env"
    input_dir: Path = Path("output/pharokka/")
    output_dir: Path = Path("output/rbpdetect/")
    repo_dir: Path = Path("tools/rbpdetect")
    model: str = "db/rbpdetect"
    threads: int = 8
    max_workers: int = 1
    force: bool = False


class DeposcopeConfig(BaseModel):
    conda_env: str = "deposcope_env"
    input_dir: Path
    output_dir: Path = Path("output/deposcope/")
    repo_dir: Path = Path("tools/deposcope")
    model_dir: Path = Path("db/deposcope")
    force: bool = False


class GenomeVizConfig(BaseModel):
    conda_env: str = "genomeviz_env"
    output_dir: Path = Path("output/viz/")
    dpi: int = 180
    force: bool = False
    bg_color: str = "#020617"
    gc_skew_positive_color: str = "#22c55e"
    gc_skew_negative_color: str = "#a855f7"
    gc_content_above_color: str = "#334155"
    gc_content_below_color: str = "#1e293b"
    phrog_colors: dict[str, str] = {
        "unknown function": "#9CA3AF",
        "other": "#22D3EE",
        "transcription regulation": "#FACC15",
        "dna, rna and nucleotide metabolism": "#E879F9",
        "lysis": "#2563EB",
        "moron, auxiliary metabolic gene and host takeover": "#7C3AED",
        "integration and excision": "#F0ABFC",
        "head and packaging": "#EC4899",
        "connector": "#57534E",
        "tail": "#4ADE80",
    }


class BankITConfig(BaseModel):
    pass