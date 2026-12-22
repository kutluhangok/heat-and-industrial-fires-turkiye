"""Tagged validation, ciphertext publication to local disk and read-only verification."""

import csv
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import unicodedata
from collections import Counter
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

from .errors import CheckError, cell_check, require
from .layout import SCHEMAS

LEGACY_SHA256 = "30838ae7dfdf29088679ebee37df46de2fe07550f3d6ae365ba621dc60802c17"
PDF_SHA256 = "bb9e36d192fe6e56fa6d33419af43f6c7b0840a74caee7d42956454bb7d59a6d"
TAG = re.compile(r"ek1-v[0-9]+\.[0-9]+")
HEADER = b"age-encryption.org/v1\n"
PREFLIGHT = b"KMO synthetic age preflight v1\n"
RECIPIENTS = "data/sealed/recipients.txt"
FORMAT = "canonical CSV v1"
PINNED_RUNTIME = ("3.10", "13.0.0", "1.27.2.3", "1.27.2")
VERIFY_REASONS = frozenset({
    "main-branch", "tracked-tree", "untracked-source", "artifact-path", "manifest-tag",
    "tag-type", "tag-commit", "ancestry", "source-diff", "environment", "pymupdf-pin",
    "source-path", "source-hash", "validation", "digest", "git-error",
})
FIELDS = [
    "report_year", "source_sha256", "page", "row_index", "extraction_method", "pymupdf_version",
    *(f"{key}_{suffix}" for key, _ in SCHEMAS[2025] if key != "gutter"
      for suffix in ("raw", "norm", "ascii")),
    "hyphen_review_fields", "date_iso", "date_precision", "date_basis", "event_type",
    "deaths_n", "injured_n", "affected_n", "casualty_parse_status",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


@contextmanager
def checking(name):
    """Convert I/O and library exceptions to a single safe diagnostic."""
    try:
        yield
    except CheckError:
        raise
    except Exception:
        raise CheckError(name) from None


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
    executable = shutil.which("age")
    require(executable is not None, "age-path")
    age_path = Path(executable).absolute()
    git_path = Path(shutil.which("git")).absolute()
    version = subprocess.run(["age", "--version"], cwd=root, capture_output=True)
    require(version.returncode == 0 and version.stdout.strip(), "age-version")
    encrypt(root, PREFLIGHT)
    return {"age_version": version.stdout.decode().strip(), "recipients_sha256": sha(raw),
            "age_path": str(age_path), "age_sha256": sha(age_path.read_bytes()),
            "git_path": str(git_path)}


def check_version(root):
    pin = (root / "src/extract/requirements.txt").read_text(encoding="utf-8").splitlines()
    require(pin == [f"PyMuPDF=={pymupdf.__version__}"], "pymupdf-pin")


def runtime_signature(info):
    return (".".join(info["python_version"].split(".")[:2]), info["unidata_version"],
            info["pymupdf_version"], info["mupdf_version"])


def check_environment(manifest=None):
    """Pin the CSV-producing runtime. OS fields are recorded for diagnostics."""
    info = dict(python_version=platform.python_version(),
                unidata_version=unicodedata.unidata_version,
                pymupdf_version=pymupdf.__version__, mupdf_version=pymupdf.mupdf_version,
                system=platform.system(), machine=platform.machine(),
                os_release=platform.mac_ver()[0] or platform.release())
    require(runtime_signature(info) == PINNED_RUNTIME, "environment")
    if manifest is not None:
        require(runtime_signature(manifest) == runtime_signature(info), "environment")
    return info


def read_pdf(root):
    path = root / "data/raw/kmo2025.pdf"
    require(not any(p.is_symlink() for p in (root / "data", path.parent, path)), "source-path")
    source = path.read_bytes()
    require(sha(source) == PDF_SHA256, "source-hash")
    return source


def csv_bytes(rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\r\n")
    writer.writeheader()
    for row in rows:
        cell_check(row.keys() == set(FIELDS), "csv-schema", row["page"], row["row_index"])
        writer.writerow({**row, "hyphen_review_fields": json.dumps(row["hyphen_review_fields"])})
    buffer.seek(0)
    for original, saved in zip(rows, csv.DictReader(buffer), strict=True):
        for key, value in original.items():
            if isinstance(value, list):
                value = json.dumps(value)
            cell_check(saved[key] == ("" if value is None else str(value)),
                       "csv-round-trip", original["page"], original["row_index"])
    return buffer.getvalue().encode("utf-8")


def compare_legacy(legacy, rows):
    restored = 0
    for line, new in zip(legacy.splitlines(), rows, strict=True):
        old = json.loads(line)
        page, index = new["page"], new["row_index"]
        cell_check(all(old[k] == new[k] for k in ("source_sha256", "page", "row_index", "report_year")),
                   "legacy-provenance", page, index)
        for key in FIELDS:
            if key.endswith("_raw"):
                if old[key] is None:
                    restored += 1
                else:
                    cell_check(old[key] == new[key], "legacy-raw", page, index)
    return restored


def validated_rows(source, extract, validate):
    # PyMuPDF may emit a one-time layout recommendation. Keep both streams private.
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        rows = extract(2025, source=source)
        require(len(rows) == 755, "row-count")
        validate(2025, rows)
    return rows


def artifact_paths(root):
    folder = root / "data/sealed"
    paths = tuple(folder / f"kmo_2025.{ext}" for ext in ("enc", "sha256", "manifest"))
    require(not any(p.is_symlink() for p in (root / "data", folder, *paths)), "artifact-path")
    return paths


def check_outputs(root, paths):
    require(not any(p.exists() for p in paths), "existing-artifact")
    names = [str(p.relative_to(root)) for p in paths]
    ignored = git(root, "check-ignore", "--no-index", "--", *names).splitlines()
    require(ignored == [names[0]], "ignore-policy")


def readback(paths, encrypted, checksum, metadata):
    target, digest, manifest = paths
    stored = target.read_bytes()
    require(stored.startswith(HEADER) and stored == encrypted, "ciphertext-readback")
    text = digest.read_bytes()
    require(re.fullmatch(rb"[0-9a-f]{64}\n", text) and text == (checksum + "\n").encode(),
            "digest-readback")
    require(json.loads(manifest.read_bytes()) == metadata, "manifest-readback")


def publish(paths, encrypted, metadata):
    checksum = metadata["csv_sha256"]
    contents = [encrypted, (checksum + "\n").encode("ascii"),
                (json.dumps(metadata, sort_keys=True, indent=2) + "\n").encode("utf-8")]
    with TemporaryDirectory(dir=paths[0].parent) as tmp:
        for path, content in zip(paths, contents, strict=True):
            pending = Path(tmp) / path.name
            pending.write_bytes(content)
            pending.chmod(0o600)
            path.hardlink_to(pending)  # Never overwrite even after a concurrent start.
    readback(paths, encrypted, checksum, metadata)


def sync_artifacts(paths):
    """Flush the three final files and their directory after readback."""
    for path in paths:
        with path.open("rb") as stream:
            os.fsync(stream.fileno())
    directory = os.open(paths[0].parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def remove_legacy(old, legacy):
    require(not old.is_symlink() and old.read_bytes() == legacy, "legacy-changed")
    old.unlink()
    require(not old.exists() and not old.is_symlink(), "legacy-removal")


def seal(root, extract, validate, totals):
    with checking("environment"):
        metadata = check_environment()
    with checking("git-state"):
        metadata.update(check_tag(root))
    with checking("output-policy"):
        paths = artifact_paths(root)
        check_outputs(root, paths)
    with checking("pymupdf-pin"):
        check_version(root)
    with checking("preflight"):
        metadata.update(preflight(root))
    with checking("legacy-hash"):
        old = root / "data/processed/ek1_2025.jsonl"
        require(not old.parent.is_symlink() and not old.is_symlink(), "legacy-path")
        legacy = old.read_bytes()
        require(sha(legacy) == LEGACY_SHA256, "legacy-hash")
    with checking("source-hash"):
        source = read_pdf(root)
    with checking("validation"):
        rows = validated_rows(source, extract, validate)
    with checking("legacy-comparison"):
        restored = compare_legacy(legacy, rows)
    with checking("csv-round-trip"):
        payload = csv_bytes(rows)
    metadata.update(source_sha256=sha(source), legacy_sha256=sha(legacy), row_count=len(rows),
                    csv_sha256=sha(payload), csv_format=FORMAT, field_order=FIELDS,
                    encoding="UTF-8", record_separator="CRLF", lists="JSON", null="blank")
    with checking("encryption"):
        require(sha((root / RECIPIENTS).read_bytes()) == metadata["recipients_sha256"],
                "recipients-changed")
        encrypted = encrypt(root, payload)
        require(sha((root / RECIPIENTS).read_bytes()) == metadata["recipients_sha256"],
                "recipients-changed")
    with checking("publication"):
        publish(paths, encrypted, metadata)
    with checking("artifact-sync"):
        sync_artifacts(paths)
    with checking("legacy-removal"):
        remove_legacy(old, legacy)
    print(f"2025 restored cells {restored}, changed retained cells 0")
    counts = Counter(row["casualty_parse_status"] for row in rows)
    print({status: counts[status] for status in ("parsed", "partial", "unparsed", "placeholder")})
    totals(2025, rows)


def verify(root, extract, validate):
    """Allow later documentation commits only with byte-identical tagged source."""
    with checking("git-error"):
        clean_main(root)
    _, digest, manifest = artifact_paths(root)
    with checking("manifest-tag"):
        metadata = json.loads(manifest.read_bytes())
        tag = metadata["tag"]
        require(TAG.fullmatch(tag), "manifest-tag")
    ref = f"refs/tags/{tag}"
    with checking("git-error"):
        require(git(root, "cat-file", "-t", ref) == "tag", "tag-type")
        commit = git(root, "rev-parse", ref + "^{commit}")
        require(commit == metadata["commit_sha"], "tag-commit")
        try:
            git(root, "merge-base", "--is-ancestor", commit, "HEAD")
        except subprocess.CalledProcessError as exc:
            raise CheckError("ancestry" if exc.returncode == 1 else "git-error") from None
        try:
            git(root, "diff", "--quiet", commit, "--", "src/")
        except subprocess.CalledProcessError as exc:
            raise CheckError("source-diff" if exc.returncode == 1 else "git-error") from None
    with checking("environment"):
        check_environment(metadata)
    with checking("pymupdf-pin"):
        check_version(root)
    with checking("source-hash"):
        source = read_pdf(root)
    rows = validated_rows(source, extract, validate)
    checksum = sha(csv_bytes(rows))
    with checking("digest"):
        return (metadata["csv_sha256"] == checksum
                and digest.read_bytes() == (checksum + "\n").encode("ascii"))
