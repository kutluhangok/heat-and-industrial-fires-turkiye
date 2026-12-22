"""One tagged validation run. Only ciphertext and a CSV digest are persisted."""

import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

# The only legacy plaintext eligible for automatic removal, documented as O1.
LEGACY_SHA256 = "30838ae7dfdf29088679ebee37df46de2fe07550f3d6ae365ba621dc60802c17"


def check_tag(root):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    git("describe", "--tags", "--exact-match", "HEAD")
    git("ls-files", "--error-unmatch", "src/extract/seal.py")
    if git("status", "--porcelain", "--untracked-files=all", "--", "src/extract"):
        raise ValueError("Extractor must match the tagged commit")


def csv_bytes(rows):
    # Fields are serialized as UTF-8 text. Blank typed counts mean unknown.
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator="\r\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({**row, "hyphen_review_fields": json.dumps(row["hyphen_review_fields"])})
    buffer.seek(0)
    for original, saved in zip(rows, csv.DictReader(buffer), strict=True):
        for key, value in original.items():
            if isinstance(value, list):
                value = json.dumps(value)
            if saved[key] != ("" if value is None else str(value)):
                raise ValueError("CSV round-trip failed")
    return buffer.getvalue().encode("utf-8")


def compare_legacy(legacy, rows):
    """Keep validation diagnostics aggregate. Never create a validation diff file."""
    restored = changed = 0
    for line, new in zip(legacy.splitlines(), rows, strict=True):
        old = json.loads(line)
        if any(old[k] != new[k] for k in ("source_sha256", "page", "row_index", "report_year")):
            raise ValueError("Validation provenance mismatch")
        for key in new:
            if key.endswith("_raw"):
                if old[key] is None:
                    restored += 1
                elif old[key] != new[key]:
                    changed += 1
    print(f"2025 restored cells {restored}, changed retained cells {changed}")
    if changed:
        raise ValueError("Validation raw cell mismatch")


def encrypt(recipient, payload):
    return subprocess.run(["age", "-r", recipient], input=payload,
                          stdout=subprocess.PIPE, check=True).stdout


def seal(root, recipient, extract, validate, totals):
    check_tag(root)
    if not re.fullmatch(r"age1[a-z0-9]+", recipient):
        raise ValueError("Supply a public age recipient")
    data = root / "data"
    folder = data / "sealed"
    old = data / "processed" / "ek1_2025.jsonl"
    target = folder / "kmo_2025.enc"
    digest = folder / "kmo_2025.sha256"
    if any(p.is_symlink() for p in (data, folder, old.parent, old, target, digest)):
        raise ValueError("Unexpected symlink in validation paths")
    if target.exists() or digest.exists():
        raise FileExistsError("Validation output already exists")
    legacy = old.read_bytes()
    if hashlib.sha256(legacy).hexdigest() != LEGACY_SHA256:
        raise ValueError("Unexpected legacy plaintext")
    # Check tool availability and recipient syntax before opening the report.
    encrypt(recipient, b"preflight")
    rows = extract(2025, holdout=True)
    validate(2025, rows)
    totals(2025, rows)
    compare_legacy(legacy, rows)
    payload = csv_bytes(rows)
    checksum = hashlib.sha256(payload).hexdigest()
    encrypted = encrypt(recipient, payload)
    if not encrypted.startswith(b"age-encryption.org/v1\n"):
        raise ValueError("Invalid age output")
    with TemporaryDirectory(dir=folder) as tmp:
        pending = Path(tmp) / "ciphertext"
        pending.write_bytes(encrypted)
        pending.chmod(0o600)
        manifest = Path(tmp) / "digest"
        manifest.write_text(checksum + "\n", encoding="ascii")
        if pending.read_bytes() != encrypted or manifest.read_text().strip() != checksum:
            raise ValueError("Staged validation artifact mismatch")
        target.hardlink_to(pending)
        digest.hardlink_to(manifest)
    if (target.read_bytes() != encrypted or digest.read_text().strip() != checksum
            or old.is_symlink() or old.read_bytes() != legacy):
        raise ValueError("Verify artifacts before removing plaintext")
    old.unlink()
