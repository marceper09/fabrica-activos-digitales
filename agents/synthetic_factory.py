"""Independent synthetic-data product line (demo fixtures only)."""
import argparse
import json
from pathlib import Path
from factory import generate_synthetic_csv, validate_csv

ROOT = Path(__file__).resolve().parents[1]


def run(rows=250, out_dir=ROOT / "outputs" / "synthetic"):
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "synthetic_uy_procurement_scenarios.csv"
    generate_synthetic_csv(path, rows=rows)
    return {"path": str(path), **validate_csv(path), "commercial_value_validated": False,
            "note": "Synthetic scenarios only; no demand or purchase intent is inferred."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=250)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "outputs" / "synthetic")
    args = parser.parse_args()
    print(json.dumps(run(args.rows, args.out_dir), ensure_ascii=False, indent=2))
