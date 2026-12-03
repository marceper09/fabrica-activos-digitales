"""Bounded World Bank Group public dataset reconstruction with CC BY attribution."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import time
import shutil
import ssl
import subprocess
import time
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
METADATA_URL = "https://datacatalog.worldbank.org/search/dataset/0037582/corporate-procurement-contract-awards"
API_BASE = "https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice"
DATASET_ID = "DS00028"
RESOURCE_ID = "RS00025"
EXPECTED_HOSTS = {"datacatalog.worldbank.org", "datacatalogapi.worldbank.org", "api.github.com"}
EXPECTED_LICENSE = "Creative Commons Attribution 4.0"
MAX_ROWS = 5000
PAGE_SIZE = 1000
MAX_RESPONSE_BYTES = 8_000_000
FIELDS = ["award_date", "quarter_and_fiscal_year", "commodity_category", "contract_description",
          "wbg_organization", "selection_number", "supplier", "supplier_country", "supplier_country_code",
          "contract_award_amount", "fund_source", "vpu_description", "contract_awarded__calendar_year"]


def request_limited(url: str, max_bytes: int, timeout: int = 20) -> bytes:
    from urllib.parse import urlparse
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in EXPECTED_HOSTS:
        raise ValueError("unapproved URL")
    req = Request(url, headers={"User-Agent": "DigitalAssetFactory/0.1 (non-commercial public-data research)"})
    data = None
    failure = None
    for attempt in range(3):
        try:
            try:
                with urlopen(req, timeout=timeout) as response:
                    data = response.read(max_bytes + 1)
            except (PermissionError, ssl.SSLError, urllib.error.URLError):
                # Managed Windows may block Python's TLS backend. curl uses the
                # OS trust store there and still validates certificates.
                curl = shutil.which("curl.exe") or shutil.which("curl")
                if not curl:
                    raise
                response = subprocess.run([curl, "--fail", "--silent", "--show-error", "--max-time", str(timeout), url],
                                          capture_output=True, check=True)
                data = response.stdout
            break
        except Exception as exc:
            failure = exc
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    if data is None:
        raise RuntimeError("network request failed") from failure
    if len(data) > max_bytes:
        raise ValueError("response exceeds configured byte limit")
    return data


def verify_license() -> dict:
    body = request_limited(METADATA_URL, max_bytes=MAX_RESPONSE_BYTES).decode("utf-8", "replace")
    plain = re.sub(r"<[^>]+>", " ", body)
    plain = re.sub(r"\s+", " ", plain)
    verified = "0037582" in body and EXPECTED_LICENSE in plain
    result = {"metadata_url": METADATA_URL, "license": "CC-BY-4.0" if verified else None,
              "status": "verified_at_source" if verified else "blocked_license_not_confirmed",
              "checked_at": datetime.now(timezone.utc).isoformat(), "commercial_use_allowed_by_license": verified,
              "attribution_required": verified}
    if not verified:
        raise RuntimeError("Original dataset metadata did not confirm the expected license; download blocked.")
    return result


def fetch_records(max_rows: int = MAX_ROWS, pause_seconds: float = 0.25) -> tuple[list[dict], int]:
    if not 1 <= max_rows <= MAX_ROWS:
        raise ValueError(f"max_rows must be between 1 and {MAX_ROWS}")
    rows, expected = [], None
    for offset in range(0, max_rows, PAGE_SIZE):
        params = {"datasetId": DATASET_ID, "resourceId": RESOURCE_ID,
                  "top": min(PAGE_SIZE, max_rows - offset), "skip": offset, "type": "json"}
        payload = json.loads(request_limited(API_BASE + "?" + urlencode(params), MAX_RESPONSE_BYTES))
        if not isinstance(payload.get("data"), list):
            raise ValueError("unexpected API response")
        if expected is None:
            expected = int(payload.get("count", 0))
        batch = payload["data"]
        rows.extend(batch)
        if not batch or len(rows) >= expected or len(batch) < min(PAGE_SIZE, max_rows - offset):
            break
        time.sleep(max(0, min(pause_seconds, 2)))
    return rows, expected or 0


def health_check() -> dict:
    license_info = verify_license()
    params = {"datasetId": DATASET_ID, "resourceId": RESOURCE_ID, "top": 1, "skip": 0, "type": "json"}
    response = json.loads(request_limited(API_BASE + "?" + urlencode(params), MAX_RESPONSE_BYTES))
    data = response.get("data")
    if not isinstance(data, list) or not data:
        raise RuntimeError("Original public-data API returned no usable row")
    return {"status": "healthy", "license": license_info["license"],
            "available_rows": int(response.get("count", 0)),
            "api_endpoint": API_BASE, "checked_at": datetime.now(timezone.utc).isoformat(),
            "full_dataset_downloaded": False}


def run(max_rows: int = MAX_ROWS, out_dir: Path = ROOT / "outputs" / "public_data") -> dict:
    license_info = verify_license()
    rows, total_available = fetch_records(max_rows)
    if not rows or any(not all(key in row for key in FIELDS) for row in rows):
        raise ValueError("API data failed expected-schema validation")
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "wbg_corporate_procurement_contract_awards.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    manifest = {"source": "World Bank Group Finances One", "dataset_id": DATASET_ID,
                "dataset_url": "https://financesone.worldbank.org/d/DS00028",
                "api_url": API_BASE, "retrieved_at": datetime.now(timezone.utc).isoformat(),
                "data_as_of": "2026-06-30", "expected_rows_at_research": total_available,
                "rows_retrieved": len(rows), "max_rows_configured": max_rows,
                "license": license_info, "attribution": "World Bank Group, Corporate Procurement Contract Awards, CC BY 4.0",
                "file": csv_path.name, "sha256": sha, "commercial_publication": False}
    (out_dir / "wbg_corporate_procurement_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-rows", type=int, default=MAX_ROWS)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "outputs" / "public_data")
    args = parser.parse_args()
    print(json.dumps(run(args.max_rows, args.out_dir), indent=2))
