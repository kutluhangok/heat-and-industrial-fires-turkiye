"""Local extraction. The default batch never opens the validation year."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

from .layout import REPORTS, page_rows
from .normalize import derive

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
OUTPUT = DATA / "processed"
DEFAULT_YEARS = (2018, 2019, 2020, 2021, 2022)
# Annual KMO report text, PDF page references in docs/extraction_summary.md.
REPORTED = {
    2018: (25, 72), 2019: (30, 134), 2020: (29, 239),
    2021: (8, 103), 2022: (22, 139), 2025: (20, 173),
}


def extract(year, *, holdout=False):
    start, end, _ = REPORTS[year]
    if (year == 2025) != holdout:
        raise ValueError("Validation year requires separate extraction")
    path = DATA / "raw" / f"kmo{year}.pdf"
    if path.is_symlink() or path.parent.is_symlink() or DATA.is_symlink():
        raise ValueError("Use local files in data/raw")
    source = path.read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    rows = []
    with pymupdf.open(stream=source, filetype="pdf") as document:
        for page in range(start, end + 1):
            for index, method, cells in page_rows(document[page - 1], year):
                rows.append({
                    "report_year": year,
                    "source_sha256": digest,
                    "page": page,
                    "row_index": index,
                    "extraction_method": method,
                    "pymupdf_version": pymupdf.__version__,
                    **derive(cells),
                })
    return rows


def validate(year, rows):
    start, end, expected = REPORTS[year]
    if len(rows) != expected:
        raise ValueError(f"{year} expected {expected} rows, found {len(rows)}")
    per_page = Counter()
    for row in rows:
        page = row["page"]
        per_page[page] += 1
        if row["report_year"] != year or row["row_index"] != per_page[page]:
            raise ValueError(f"{year} invalid provenance or duplicate row index")
        if row["event_type"] not in {"fire", "explosion"}:
            raise ValueError(f"{year} unexpected event type")
        if not row["date_iso"] or int(row["date_iso"][:4]) != year:
            raise ValueError(f"{year} missing or inconsistent date year")
    if set(per_page) != set(range(start, end + 1)):
        raise ValueError(f"{year} missing or unexpected pages")


def totals(year, rows):
    """Discrepancies are diagnostics, never targets for changing the table."""
    observed = tuple(sum(row[key] or 0 for row in rows) for key in ("deaths_n", "injured_n"))
    print(f"{year} rows {len(rows)} deaths/injuries {observed} text {REPORTED[year]} "
          f"delta {tuple(a-b for a, b in zip(observed, REPORTED[year]))}", flush=True)


def diff_cells(year, before, after):
    """Only the development period gets a private cell-level change file."""
    if year not in DEFAULT_YEARS:
        raise ValueError("Cell diff restricted to development years")
    validate(year, before)
    changes = []
    for old, new in zip(before, after, strict=True):
        ref = {k: old[k] for k in ("report_year", "page", "row_index")}
        if any(new[k] != old[k] for k in (*ref, "source_sha256")):
            raise ValueError(f"{year} unmatched source or row reference")
        for key in sorted(old.keys() | new.keys()):
            if key in old and key in new and old[key] == new[key]:
                continue
            if key.endswith("_raw") and old.get(key) is not None:
                raise ValueError(f"{year} changed a previously retained raw cell")
            changes.append({**ref, "field": key,
                            "change": "added" if key not in old else "removed" if key not in new else "modified",
                            "before": old.get(key), "after": new.get(key)})
    return changes


def read_jsonl(path):
    with path.open(encoding="utf-8") as saved:
        return [json.loads(line) for line in saved]


def save(batch, *, diff=False):
    """Validate and stage the entire batch before any per-file atomic rename."""
    if OUTPUT.is_symlink() or DATA.is_symlink():
        raise ValueError("Use a local data/processed directory")
    files = {}
    changes = []
    for year, rows in batch.items():
        if year not in DEFAULT_YEARS:
            raise ValueError("No validation plaintext output")
        validate(year, rows)
        totals(year, rows)
        name = f"ek1_{year}.jsonl"
        files[name] = rows
        if diff:
            baseline = OUTPUT / name
            if baseline.is_symlink():
                raise ValueError("Use local baseline files")
            changes.extend(diff_cells(year, read_jsonl(baseline), rows))
    if diff:
        name = "ek1_diff_2018_2022.jsonl"
        if (OUTPUT / name).exists():
            raise FileExistsError("Preserve the existing cell diff")
        files[name] = changes

    OUTPUT.mkdir(mode=0o700, exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        for name, rows in files.items():
            pending = Path(tmp) / name
            with pending.open("x", encoding="utf-8") as out:
                pending.chmod(0o600)
                for row in rows:
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
            if read_jsonl(pending) != rows:
                raise ValueError("JSONL round-trip failed")
        for name in files:
            (Path(tmp) / name).replace(OUTPUT / name)


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--diff", action="store_true", help="also save private changes against existing files")
    mode.add_argument("--seal-2025", metavar="AGE_RECIPIENT", help="tagged validation run only")
    args = parser.parse_args(argv)
    if args.seal_2025 is not None:
        from .seal import seal
        seal(ROOT, args.seal_2025, extract, validate, totals)
        return
    save({year: extract(year) for year in DEFAULT_YEARS}, diff=args.diff)


if __name__ == "__main__":
    main()
