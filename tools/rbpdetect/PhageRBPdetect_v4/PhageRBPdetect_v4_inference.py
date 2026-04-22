"""
PhageRBPdetect (ESM2-fine) — inference (CLI wrapper)

Drop-in replacement for the original PhageRBPdetect_v4_inference.py that adds
proper CLI argument handling while preserving identical model loading, inference
logic, and output format.

Original author : dimiboeckaerts (2023-12-21)
CLI wrapper     : auto-generated for phang pipeline compatibility

Inputs  : a FASTA file of protein sequences, a fine-tuned ESM-2 model directory
Outputs : rbp_predictions.csv with columns [protein_name, preds, score]
"""

import argparse
import os
from pathlib import Path

import pandas as pd
import torch
from Bio import SeqIO
from tqdm import tqdm
from transformers import AutoModelForSequenceClassification, AutoTokenizer


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="PhageRBPdetect v4 — RBP identification via fine-tuned ESM-2",
    )
    parser.add_argument(
        "--input", required=True, type=str,
        help="Path to input FASTA file (protein sequences).",
    )
    parser.add_argument(
        "--output", required=True, type=str,
        help="Directory to write rbp_predictions.csv into.",
    )
    parser.add_argument(
        "--model", required=True, type=str,
        help="Path to the fine-tuned ESM-2 model directory (containing config.json, pytorch_model.bin, etc.).",
    )
    parser.add_argument(
        "--device", type=str, default=None, choices=["cpu", "cuda", "mps"],
        help="Compute device. Auto-detected if omitted.",
    )
    return parser.parse_args()


def resolve_device(requested: str | None) -> torch.device:
    if requested is not None:
        return torch.device(requested)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def main() -> None:
    args = parse_args()

    fasta_path = Path(args.input)
    output_dir = Path(args.output)
    model_path = Path(args.model)

    if not fasta_path.exists():
        raise FileNotFoundError(f"Input FASTA not found: {fasta_path}")
    if not model_path.exists():
        raise FileNotFoundError(f"Model directory not found: {model_path}")

    output_dir.mkdir(parents=True, exist_ok=True)

    device = resolve_device(args.device)
    print(f"Using device: {device}")

    if device.type == "cuda":
        os.environ["CUDA_VISIBLE_DEVICES"] = "0"

    tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    model = AutoModelForSequenceClassification.from_pretrained(str(model_path))
    model.eval()
    model.to(device)

    records = list(SeqIO.parse(str(fasta_path), "fasta"))
    names = [r.id for r in records]
    sequences = [str(r.seq) for r in records]
    print(f"Loaded {len(sequences)} protein sequences from {fasta_path.name}")

    predictions: list[int] = []
    scores: list[float] = []

    for sequence in tqdm(sequences, desc="Classifying proteins"):
        encoding = tokenizer(
            sequence, return_tensors="pt", truncation=True,
        ).to(device)
        with torch.no_grad():
            output = model(**encoding)
            predictions.append(int(output.logits.argmax(-1)))
            scores.append(float(output.logits.softmax(-1)[:, 1]))

    results = pd.DataFrame({
        "protein_name": names,
        "preds": predictions,
        "score": scores,
    })

    out_csv = output_dir / "rbp_predictions.csv"
    results.to_csv(out_csv, index=False)
    print(f"Saved {len(results)} predictions to {out_csv}")


if __name__ == "__main__":
    main()