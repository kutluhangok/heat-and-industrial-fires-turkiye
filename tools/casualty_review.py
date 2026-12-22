"""Count or locate 2025 casualty cells for author review without exposing text."""

import csv
import io
import json
import os
import re
import sys
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    from src.extract import __main__ as cli
    from src.extract import seal
    from src.extract.errors import CheckError, require
    from src.extract.normalize import CASUALTY, turkish
except Exception:
    raise SystemExit("environment") from None


TAG = "ek1-v1.0"
MANIFEST = "data/sealed/kmo_2025.manifest"
TEMPLATE = "data/processed/casualty_adjudication_2025.csv"
STATUSES = ("parsed", "partial", "unparsed", "placeholder")
ALLOWED = {
    "ölü", "öldü", "ölüm", "yaralı", "yaralandı", "yaralanan", "yaralanmış",
    "etkilenen", "etkilendi", "etkilenmiş", "hayatını kaybetti", "yaşamını yitirdi",
}
REFERENCE = ("report_year", "page", "row_index")
FIELDS = (*REFERENCE, "source_sha256", "frozen_status",
          "deaths_adj", "injured_adj", "affected_adj", "reason")
CHECKS = seal.VERIFY_REASONS | {"arguments", "template", "template-exists", "status"}


def verified_rows(root):
    with seal.checking("git-error"):
        seal.clean_main(root)
        require(not seal.git(root, "diff", "--name-only", TAG, "HEAD", "--", "src/"),
                "source-diff")
        # Use the committed manifest even if a local copy is replaced during the run.
        metadata = json.loads(seal.git(root, "show", "HEAD:" + MANIFEST))
        require(metadata["tag"] == TAG, "manifest-tag")
        ref = "refs/tags/" + TAG
        require(seal.git(root, "cat-file", "-t", ref) == "tag", "tag-type")
        commit = seal.git(root, "rev-parse", ref + "^{commit}")
        require(commit == metadata["commit_sha"], "tag-commit")
        seal.git(root, "merge-base", "--is-ancestor", commit, "HEAD")
    with seal.checking("environment"):
        seal.check_environment(metadata)
    with seal.checking("pymupdf-pin"):
        seal.check_version(root)
    with seal.checking("source-hash"):
        source = seal.read_pdf(root)
    rows = seal.validated_rows(source, cli.extract, cli.validate)
    require(seal.sha(seal.csv_bytes(rows)) == metadata.get("csv_sha256"), "digest")
    return rows


def review_status(value):
    """Mirror the frozen parser's preprocessing and check every matched label."""
    text = re.sub(r"(?<=[^\W\d_]),(?=\d)", ", ", turkish(value))
    if text in {"", "-", "–", "—", "?"}:
        return "placeholder", False
    text, details = re.subn(r"\([^)]*(?:\)|$)", " ", text)
    text = " ".join(text.split())
    if not CASUALTY.search(text):
        return "unparsed", False
    if details or re.sub(r"\bve\b|[\s,;/+().]", "", CASUALTY.sub(" ", text)):
        return "partial", False
    for match in CASUALTY.finditer(text):
        label = (match["label"] or match["first"]).removeprefix("dumandan ")
        if not label.startswith(("hayatını ", "yaşamını ")):
            label = label.split()[-1]
        if label not in ALLOWED:
            return "parsed", True
    return "parsed", False


def write_template(root, selected):
    path = root / TEMPLATE
    require(not (root / "data").is_symlink() and not path.parent.is_symlink(), "template")
    require(seal.git(root, "check-ignore", "--", TEMPLATE) == TEMPLATE, "template")
    path.parent.mkdir(mode=0o700, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        pending = Path(directory) / path.name
        with pending.open("x", newline="", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            for reference, digest, status, _ in selected:
                writer.writerow((*reference, digest, status, "", "", "", ""))
        try:
            path.hardlink_to(pending)
        except FileExistsError:
            raise CheckError("template-exists") from None


def run(root, args):
    flags = set(args)
    include = "--include-flagged" in flags
    modes = flags - {"--include-flagged"}
    require(len(flags) == len(args) and len(modes) == 1, "arguments")
    mode = modes.pop()
    require(mode in ("--list", "--template") or (mode == "--count" and not include), "arguments")
    counts = Counter()
    flagged = 0
    selected = []
    for row in verified_rows(root):
        status, flag = review_status(row["casualties_raw"])
        require(status == row["casualty_parse_status"], "status")
        counts[status] += 1
        flagged += flag
        if mode == "--count":
            continue
        if status in ("partial", "unparsed") or (flag and include):
            reference = tuple(row[key] for key in REFERENCE)
            selected.append((reference, row["source_sha256"], status, flag))

    if mode == "--count":
        summary = {s: counts[s] for s in STATUSES}
        return (f"{summary}\n"
                f"partial+unparsed {counts['partial'] + counts['unparsed']}\n"
                f"flagged parsed {flagged}\n")
    if mode == "--template":
        with seal.checking("template"):
            write_template(root, selected)
        return ""
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow((*REFERENCE, "frozen_status", "word-form"))
    for reference, _, status, flag in selected:
        writer.writerow((*reference, status, int(flag)))
    return output.getvalue()


def main(argv=None):
    try:
        with open(os.devnull, "w") as sink, redirect_stdout(sink), redirect_stderr(sink):
            output = run(cli.ROOT, sys.argv[1:] if argv is None else argv)
        sys.stdout.write(output)
        sys.stdout.flush()
        return 0
    except CheckError as exc:
        name = exc.args[0] if exc.args else None
        print(name if isinstance(name, str) and name in CHECKS else "validation", file=sys.stderr)
    except (Exception, KeyboardInterrupt):
        print("validation", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
