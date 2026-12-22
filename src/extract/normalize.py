"""Derive Turkish search keys and typed fields without changing source text."""

import re
import unicodedata
from datetime import date

# A line-final hyphen between letters can also be part of a compound.
WRAP = re.compile(r"(?<=[^\W\d_])-[ \t]*\r?\n[ \t]*(?=[^\W\d_])")
CASUALTY = re.compile(
    r"(?<![\w.,])(?P<count>[0-9]+)\s*(?:(?:kişi|işçi|çalışan)\s+)?"
    r"(?:(?P<deaths>ölü|öldü|hayatını kaybetti|yaşamını yitirdi)"
    r"|(?P<injured>yaralı|yaralandı)"
    r"|(?P<affected>(?:dumandan )?etkilen(?:en|di|miş)))\b"
)


def turkish(value: str) -> str:
    text = unicodedata.normalize("NFC", value).translate(str.maketrans("Iİ", "ıi"))
    return " ".join(WRAP.sub("", text).lower().split())


def fold(normalized: str) -> str:
    text = unicodedata.normalize("NFKD", normalized.replace("ı", "i"))
    text = "".join(" " if unicodedata.category(c) == "Pd" or c == "−" else c for c in text)
    return " ".join(text.encode("ascii", "ignore").decode("ascii").split())


def parse_casualties(value: str) -> dict:
    """Only explicitly labelled numbers count. Keep missing categories unknown."""
    counts = dict(deaths_n=None, injured_n=None, affected_n=None)
    text = re.sub(r"(?<=[^\W\d_]),(?=\d)", ", ", turkish(value))
    for match in CASUALTY.finditer(text):
        key = match.lastgroup + "_n"
        counts[key] = (counts[key] or 0) + int(match["count"])
    remainder = re.sub(r"\bve\b|[\s,;/+().]", "", CASUALTY.sub(" ", text))
    if all(n is None for n in counts.values()):
        status = "unparsed"
    else:
        status = "partial" if remainder else "parsed"
    return {**counts, "casualty_parse_status": status}


def parse_date(value: str) -> tuple[str | None, str]:
    """Require a calendar-valid date or explicit month and four-digit year."""
    match = re.fullmatch(r"(?:(\d{1,2})[./-])?(\d{1,2})[./-](\d{4})", value)
    if match:
        day, month, year = match.groups()
        try:
            if day is None:
                if 1 <= int(month) <= 12 and int(year) > 0:
                    return f"{year}-{int(month):02d}", "month"
            else:
                return date(int(year), int(month), int(day)).isoformat(), "day"
        except ValueError:
            pass
    return None, "unknown"


def derive(cells: dict[str, str]) -> dict:
    result = {}
    for name, raw in cells.items():
        norm = turkish(raw)
        result[f"{name}_raw"] = raw
        result[f"{name}_norm"] = norm
        result[f"{name}_ascii"] = fold(norm)

    result["hyphen_review_fields"] = [key for key, raw in cells.items() if WRAP.search(raw)]
    result["date_iso"], result["date_precision"] = parse_date(result["date_norm"])
    result["date_basis"] = "unknown"
    result["event_type"] = {"yangın": "fire", "patlama": "explosion"}.get(
        result["event_type_norm"], "unknown"
    )
    result.update(parse_casualties(cells["casualties"]))
    return result
