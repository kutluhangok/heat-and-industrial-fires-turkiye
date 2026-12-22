"""Read-only development-period checks. Run with python -B -m src.extract.qa."""

from collections import Counter
from pathlib import Path

import pdfplumber

from .__main__ import DATA, DEFAULT_YEARS, OUTPUT, extract, read_jsonl, totals, validate
from .errors import require
from .layout import REPORTS, SCHEMAS


def keep_object(obj):
    """Remove the same footer from pdfplumber's line geometry."""
    return not (obj["object_type"] == "line" and abs(obj["top"] - 559.36) < .05
                and abs(obj["x0"] - 36) < .05 and abs(obj["x1"] - 383.53) < .05)


def cross_check(year, rows):
    require(year in DEFAULT_YEARS, "development-years-only")
    schema = SCHEMAS[year]
    start, end, _ = REPORTS[year]
    compared = whitespace = different = 0
    with pdfplumber.open(DATA / "raw" / f"kmo{year}.pdf") as pdf:
        for number in range(start, end + 1):
            page = pdf.pages[number - 1]
            if 2019 <= year <= 2021:
                page = page.filter(keep_object)
            # The 2022 layout also has a small decorative grid.
            tables = [t for t in page.find_tables() if len(t.columns) == len(schema)]
            require(len(tables) == 1, f"qa-table {year} page {number}")
            header, *cells = tables[0].extract()
            require(["".join((c or "").split()) for c in header] == [h for _, h in schema],
                    f"qa-header {year} page {number}")
            reference = [r for r in rows if r["page"] == number]
            for row, values in zip(reference, cells, strict=True):
                for (stem, _), value in zip(schema, values, strict=True):
                    compared += 1
                    raw = row[stem + "_raw"]
                    if value != raw:
                        if value is not None and "".join(value.split()) == "".join(raw.split()):
                            whitespace += 1
                        else:
                            different += 1
    print(year, "pdfplumber cells", compared, "whitespace-only differences", whitespace,
          "other differences", different, flush=True)
    require(different == 0, "qa-cell-mismatch")


def compare(year, before, rows):
    validate(year, before)
    validate(year, rows)
    changes = Counter()
    raw = 0
    for old, new in zip(before, rows, strict=True):
        require(old.keys() == new.keys(), "qa-schema")
        for key, value in new.items():
            if key.endswith("_raw"):
                require(old[key].encode("utf-8") == value.encode("utf-8"), "qa-raw")
                raw += 1
            elif key in ("page", "row_index", "report_year", "source_sha256"):
                require(old[key] == value, "qa-provenance")
            elif old[key] != value:
                changes[key] += 1
    print(year, "identical raw cells", raw, "changed fields", dict(changes))
    print(year, "statuses", dict(Counter(r["casualty_parse_status"] for r in rows)))
    totals(year, rows)


def main():
    pins = Path(__file__).with_name("requirements-qa.txt").read_text().splitlines()
    require(f"pdfplumber=={pdfplumber.__version__}" in pins, "pdfplumber-pin")
    for year in DEFAULT_YEARS:
        rows = extract(year)
        compare(year, read_jsonl(OUTPUT / f"ek1_{year}.jsonl"), rows)
        cross_check(year, rows)


if __name__ == "__main__":
    main()
