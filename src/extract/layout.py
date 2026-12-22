"""Reviewed page ranges and header signatures for the local annual reports."""

import pymupdf

from .errors import cell_check, require

# Inclusive, one-based PDF pages. A count mismatch blocks output replacement.
REPORTS = {
    2018: (13, 18, 436),
    2019: (19, 31, 541),
    2020: (20, 38, 493),
    2021: (21, 39, 394),
    2022: (22, 44, 587),
    2025: (15, 36, 755),
}

# Match headers ignoring whitespace only. Keep the printed spelling.
COMMON = (
    ("date", "Tarih"),
    ("event_type", "OlayTürü"),
    ("casualties", "Kayıp"),
    ("company", "Firmaİsmi"),
    ("ignition_source", "TutuşturmaKaynağı"),
    ("mechanism", "OluşBiçimleri"),
)
LOCATION = ("province_district", "İl/İlçe")
FACTORY = ("facility_type", "FabrikaTürü")
FACILITY = ("facility_type", "TesisTürü")
SECTOR = ("sector", "Sektör")
SECTION = ("section", "Bölüm")
EQUIPMENT = ("equipment_material", "Ekipman/Malzeme")
MIDDLE = COMMON + (LOCATION, FACTORY, SECTOR, SECTION, EQUIPMENT)
LATER = COMMON + (LOCATION, ("place", "Yer"), FACILITY, SECTOR, SECTION)

SCHEMAS = {
    2018: COMMON[:2] + (("casualties", "Ölü/YaralıSayısı"),) + COMMON[3:5]
    + (LOCATION, FACTORY, SECTOR, ("section_equipment", "Bölüm/Ekipman")),
    2019: MIDDLE,
    2020: MIDDLE,
    2021: LATER + (EQUIPMENT, ("other", "Diğer")),
    2022: LATER + (("equipment_material", "EkipmanMalzeme"), ("other", "Diğer")),
    2025: COMMON + (
        ("province", "İl"), ("gutter", ""), ("district", "İlçe"),
        ("neighborhood_osb", "Mahalle/OSB"), FACILITY, SECTOR,
        ("section", "Bölümz"), ("equipment", "Ekipman"),
    ),
}


def crossing_rule(path):
    """The common footer rule can cross the final row in this layout."""
    return path["type"] == "s" and all(
        abs(value - target) < 0.05
        for value, target in zip(path["rect"], (36.0, 559.36, 383.53, 559.36))
    )


def page_rows(page: pymupdf.Page, year: int):
    number = page.number + 1
    paths = page.get_drawings()
    method = "pymupdf.find_tables"
    if 2019 <= year <= 2021:
        filtered = [path for path in paths if not crossing_rule(path)]
        require(len(filtered) == len(paths) - 1, f"one crossing rule page {number}")
        paths = filtered
        method += ".exclude_crossing_rule"

    tables = page.find_tables(paths=paths).tables
    require(len(tables) == 1, f"one table page {number}")
    table = tables[0]
    header, *rows = table.extract()
    schema = SCHEMAS[year]
    require(["".join((cell or "").split()) for cell in header] == [h for _, h in schema],
            f"header page {number}")

    # Cross-check with text positions independently of horizontal grid lines.
    left, _, right, top = table.rows[0].cells[1]
    words = page.get_text("words", clip=(left, top, right, table.bbox[3]))
    require(len(words) == len(rows), f"type words page {number}")

    for index, values in enumerate(rows, 1):
        cell_check(len(values) == len(schema), "grid-width", number, index)
        cells = {key: v for (key, _), v in zip(schema, values)}
        # The blank gutter spans the entire body between two facing halves.
        if year == 2025:
            gutter = cells.pop("gutter")
            cell_check(gutter in ("", None), "gutter", number, index)
        cell_check(None not in cells.values(), "missing grid cell", number, index)
        yield index, method, cells
