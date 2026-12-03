"""Build one reviewable, non-commercial static analysis prototype."""
import argparse
import csv
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(source=ROOT / "outputs" / "public_data" / "wbg_corporate_procurement_contract_awards.csv",
          out=ROOT / "reports" / "wbg_awards_snapshot.html"):
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError("Run the public-data reconstructor before building the snapshot")
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or len(rows) > 5000:
        raise ValueError("expected 1–5000 licensed source rows")
    categories = Counter((row.get("commodity_category") or "Unknown").strip() for row in rows)
    body = "\n".join(f"<tr><td>{escape(name)}</td><td>{count}</td></tr>" for name, count in categories.most_common(20))
    html = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>World Bank Group award snapshot</title>
<style>body{{font:16px system-ui;max-width:850px;margin:3rem auto;padding:0 1rem;color:#172b3a}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccd5dd;padding:.6rem;text-align:left}}small{{color:#52677a}}</style>
<h1>World Bank Group corporate procurement awards</h1>
<p>{len(rows):,} published records · non-commercial research preview</p>
<h2>Recorded categories</h2><table><thead><tr><th>Category</th><th>Records</th></tr></thead><tbody>{body}</tbody></table>
<p><small>Source: World Bank Group Finances One, Corporate Procurement Contract Awards, CC BY 4.0. This is not a complete list of contracts. Amount and coverage caveats are in the original metadata. No affiliation or endorsement is implied.</small></p>
</html>"""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return {"path": str(out), "source_rows": len(rows), "commercial_status": "not_for_sale",
            "buyer_demand_validated": False, "license": "CC-BY-4.0"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT / "outputs" / "public_data" / "wbg_corporate_procurement_contract_awards.csv")
    parser.add_argument("--out", type=Path, default=ROOT / "reports" / "wbg_awards_snapshot.html")
    args = parser.parse_args()
    print(build(args.source, args.out))
