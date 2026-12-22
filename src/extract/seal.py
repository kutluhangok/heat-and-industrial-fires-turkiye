"""One tagged validation run. Only ciphertext and a CSV digest are persisted."""

import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

# The only legacy plaintext eligible for automatic removal, documented as O1.
LEGACY_SHA256 = "30838ae7dfdf29088679ebee37df46de2fe07550f3d6ae365ba621dc60802c17"


TAG = re.compile(r"ek1-v[0-9]+\.[0-9]+")


def git(root, *args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=root,
                                   text=True, stderr=subprocess.DEVNULL).strip()


def clean_main(root):
    require(git(root, "branch", "--show-current") == "main", "main-branch")
    require(not git(root, "status", "--porcelain", "-uno", "--ignore-submodules=none"),
            "tracked-tree")
    require(not git(root, "ls-files", "--others", "--exclude-standard", "--", "src"),
            "untracked-source")
    git(root, "ls-files", "--error-unmatch", "src/extract/seal.py", RECIPIENTS)


def check_tag(root):
    clean_main(root)
    commit = git(root, "rev-parse", "HEAD")
    refs = git(root, "for-each-ref", "--points-at=HEAD",
               "--format=%(objecttype) %(refname:strip=2)", "refs/tags")
    tags = [name for kind, name in (line.split() for line in refs.splitlines())
            if kind == "tag" and TAG.fullmatch(name)]
    require(len(tags) == 1, "annotated-tag")
    return {"tag": tags[0], "commit_sha": commit}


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


HEADER = b"age-encryption.org/v1\n"
PREFLIGHT = b"KMO synthetic age preflight v1\n"
RECIPIENTS = "data/sealed/recipients.txt"


class CheckError(ValueError):
    """Safe diagnostic containing only a check name and optional coordinates."""


def require(ok, name):
    if not ok:
        raise CheckError(name)


def encrypt(root, payload):
    result = subprocess.run(["age", "-R", RECIPIENTS], cwd=root, input=payload,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    require(result.returncode == 0, "age-exit")
    require(result.stdout.startswith(HEADER), "age-header")
    return result.stdout


def preflight(root):
    path = root / RECIPIENTS
    require(path.is_file() and not path.is_symlink(), "recipients-file")
    raw = path.read_bytes()
    keys = raw.splitlines()
    require(len(keys) == 2 and keys[0] != keys[1], "recipient-count")
    # Check syntax first. age checks the actual recipients during the dry run.
    require(all(re.fullmatch(rb"age1[023456789acdefghjklmnpqrstuvwxyz]{58}", k)
                for k in keys), "recipient-format")
    require(shutil.which("age") is not None, "age-path")
    version = subprocess.run(["age", "--version"], cwd=root, capture_output=True)
    require(version.returncode == 0 and version.stdout.strip(), "age-version")
    encrypt(root, PREFLIGHT)
    return {"age_version": version.stdout.decode().strip(),
            "recipients_sha256": hashlib.sha256(raw).hexdigest()}


def seal(root, extract, validate, totals):
    check_tag(root)
    data = root / "data"
    folder = data / "sealed"
    old = data / "processed" / "ek1_2025.jsonl"
    target = folder / "kmo_2025.enc"
    digest = folder / "kmo_2025.sha256"
    if any(p.is_symlink() for p in (data, folder, old.parent, old, target, digest)):
        raise ValueError("Unexpected symlink in validation paths")
    if target.exists() or digest.exists():
        raise FileExistsError("Validation output already exists")
    metadata = preflight(root)
    legacy = old.read_bytes()
    if hashlib.sha256(legacy).hexdigest() != LEGACY_SHA256:
        raise ValueError("Unexpected legacy plaintext")
    rows = extract(2025, holdout=True)
    validate(2025, rows)
    totals(2025, rows)
    compare_legacy(legacy, rows)
    payload = csv_bytes(rows)
    checksum = hashlib.sha256(payload).hexdigest()
    require(hashlib.sha256((root / RECIPIENTS).read_bytes()).hexdigest()
            == metadata["recipients_sha256"], "recipients-changed")
    encrypted = encrypt(root, payload)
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
