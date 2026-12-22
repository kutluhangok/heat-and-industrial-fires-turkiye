"""Reproducible synthetic fault injection in a disposable source copy.

Run from the project root with python -B tests/mutations.py. Each mutation
runs its targeted regression tests in a fresh interpreter after a clean suite.
"""

import ast
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

# Each named guard removal must be detected by a specific synthetic test.
GUARDS = {
    "main-branch": "head_main", "tracked-tree": "head_main", "untracked-source": "head_main",
    "annotated-tag": "tag_selection",
    "age-exit": "preflight_before", "age-header": "preflight_before",
    "recipients-file": "recipient_grammar", "recipient-count": "recipient_grammar",
    "recipient-format": "recipient_grammar", "age-path": "preflight_before",
    "age-version": "preflight_before", "pymupdf-pin": "ignore_and_pin",
    "source-path": "input_symlinks", "source-hash": "input_hashes",
    "csv-schema": "test_csv", "csv-round-trip": "test_csv",
    "legacy-provenance": "legacy_cells", "legacy-raw": "legacy_cells",
    "row-count": "validation_size", "artifact-path": "preexisting_outputs",
    "existing-artifact": "preexisting_outputs", "ignore-policy": "ignore_and_pin",
    "ciphertext-readback": "readback_guards", "digest-readback": "readback_guards",
    "manifest-readback": "readback_guards", "legacy-changed": "removal_guards",
    "legacy-removal": "removal_guards", "legacy-path": "input_symlinks",
    "legacy-hash": "input_hashes", "recipients-changed": "recipient_changes",
    "manifest-tag": "verification_guards", "tag-type": "verification_guards",
    "tag-commit": "verification_guards",
}


def mutations(folder):
    path = folder / "seal.py"
    source = path.read_text()
    seen = set()
    for stmt in ast.walk(ast.parse(source)):
        if not isinstance(stmt, ast.Expr) or not isinstance(stmt.value, ast.Call):
            continue
        call = stmt.value
        if not isinstance(call.func, ast.Name) or call.func.id not in {"require", "cell_check"}:
            continue
        name = call.args[1].value
        seen.add(name)
        lines = source.splitlines(keepends=True)
        lines[stmt.lineno-1:stmt.end_lineno] = [" " * stmt.col_offset + "pass\n"]
        yield f"{name}@{stmt.lineno}", path, "".join(lines), GUARDS[name]
    if seen != GUARDS.keys():
        raise RuntimeError("Seal guard inventory changed")

    for module, cases in EXTRA.items():
        path = folder / f"{module}.py"
        source = path.read_text()
        for name, needle, replacement, test in cases:
            if source.count(needle) != 1:
                raise RuntimeError(f"Mutation anchor changed for {name}")
            yield name, path, source.replace(needle, replacement), test


EXTRA = {
    "seal": [
        ("tracked-keys", 'git(root, "ls-files", "--error-unmatch", "src/extract/seal.py", RECIPIENTS)', "pass", "tracked_recipients"),
        ("tag-type-at-head", 'kind == "tag" and ', "", "tag_selection"),
        ("tag-pattern", "and TAG.fullmatch(name)", "", "tag_selection"),
        ("tag-at-head", '"--points-at=HEAD",', "", "head_main"),
        ("duplicate-key", " and keys[0] != keys[1]", "", "recipient_grammar"),
        ("extra-recipient", "len(keys) == 2", "len(keys) >= 2", "recipient_grammar"),
        ("skip-preflight", "encrypt(root, PREFLIGHT)", "pass", "preflight_before"),
        ("wrong-age-flag", '"-R", RECIPIENTS', '"-r", RECIPIENTS', "manifest_and_read"),
        ("skip-validation", "validate(2025, rows)", "pass", "secret_free"),
        ("skip-readback", "    readback(paths, encrypted, checksum, metadata)", "    pass", "publication_readback"),
        ("unlink-before-confirmation", "old.unlink()", "pass", "manifest_and_read"),
        ("verify-ancestry", 'git(root, "merge-base", "--is-ancestor", commit, "HEAD")', "pass", "unrelated_tag"),
        ("verify-source", 'git(root, "diff", "--quiet", commit, "--", "src/")', "pass", "manifest_and_read"),
        ("verify-digest", 'and digest.read_bytes() == (checksum + "\\n").encode("ascii")', "", "verification_guards"),
        ("verify-manifest", 'metadata["csv_sha256"] == checksum', "True", "verification_guards"),
    ],
    "layout": [
        ("page-range", "13, 18, 436", "14, 18, 436", "pinned_ranges"),
        ("schema-key", '"mechanism",', '"renamed",', "pinned_ranges"),
        ("footer-filter", "paths = filtered", "paths = paths", "footer_count"),
        ("footer-count", "len(filtered) == len(paths) - 1", "True", "footer_count"),
        ("missing-cell", "None not in cells.values()", "True", "gutter_and_grid"),
        ("multi-table", "len(tables) == 1", "True", "footer_count"),
        ("gutter", 'gutter in ("", None)', "True", "gutter_and_grid"),
    ],
    "__main__": [
        ("duplicate-index", "index == per_page[page]", "True", "validation_precedes"),
        ("missing-page", "set(per_page) == set(range(start, end + 1))", "True", "validation_precedes"),
        ("jsonl-round-trip", "if read_jsonl(pending) != rows:", "if False:", "late_round_trip"),
        ("event-type", 'row["event_type"] in {"fire", "explosion"}', "True", "validation_precedes"),
        ("annual-count", "len(rows) == expected", "True", "validation_precedes"),
        ("date-year", 'row["date_iso"] and row["date_iso"][:4] == str(year)', "True", "validation_precedes"),
        ("default-isolation", "2021, 2022)", "2021, 2022, 2025)", "main_default"),
        ("diff-overwrite", "if (OUTPUT / name).exists():", "if False:", "private_diff"),
    ],
    "normalize": [
        ("turkish-I", '"Iİ", "ıi"', '"Iİ", "ii"', "turkish_raw"),
        ("line-wrap", 'WRAP.sub("", text)', "text", "unredacted"),
        ("digit-wrap", r"(?<=[^\W\d_])-", r"(?<=[^\W_])-", "turkish_raw"),
        ("person-noun", "kişi|işçi", "işçi", "casualties"),
        ("word-boundary", r"(?<![\w.,])", "", "casualties"),
    ],
}


def run(root, test=None):
    cmd = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"]
    if test:
        cmd += ["-k", test]
    result = subprocess.run(cmd, cwd=root, text=True, capture_output=True)
    if not re.search(r"Ran [1-9]\d* tests?", result.stderr) or "_FailedTest" in result.stderr:
        raise RuntimeError(f"Test discovery failed for {test}")
    return result.returncode


def main():
    survivors = []
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "src/extract"
        shutil.copytree("src/extract", folder, ignore=shutil.ignore_patterns("__pycache__"))
        (root / "tests").mkdir()
        for path in Path("tests").glob("test_*.py"):
            shutil.copy(path, root / "tests")
        if run(root):
            raise RuntimeError("Unmodified baseline failed")
        for count, (name, path, modified, test) in enumerate(mutations(folder), 1):
            compile(modified, str(path), "exec")
            original = path.read_text()
            try:
                path.write_text(modified)
                if not run(root, test):
                    survivors.append(name)
                print(count, name, "survived" if name in survivors else "detected", flush=True)
            finally:
                path.write_text(original)
    print("Mutations", count, "survivors", survivors)
    return int(bool(survivors))


if __name__ == "__main__":
    sys.exit(main())
