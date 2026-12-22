"""Synthetic validation only. Git and fake age run inside temporary directories."""

import csv
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import unicodedata
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pymupdf

from src.extract import __main__ as cli
from src.extract import seal
from src.extract.errors import CheckError
from src.extract.layout import SCHEMAS
from src.extract.normalize import derive

KEYS = ["age1" + c * 58 for c in "qp"]  # syntax fixtures, never real recipients
SOURCE = b"synthetic input"
TAG = "ek1-v99.0"
FAKE_AGE = r"""
import hashlib, os, sys
from pathlib import Path
mode = os.getenv("SYNTHETIC_AGE", "")
if sys.argv[1:] == ["--version"]:
    if mode == "no-version":
        sys.exit(1)
    print("vTEST")
    sys.exit(0)
if sys.argv[1:] != ["-R", "data/sealed/recipients.txt"]:
    sys.exit(2)
payload = sys.stdin.buffer.read()
pre = payload == b"KMO synthetic age preflight v1\n"
if not pre and mode == "edit-pre":
    sys.exit(4)
if mode == "pre-error" and pre:
    print("SENSITIVE", file=sys.stderr)
    sys.stdout.buffer.write(b"age-encryption.org/v1\n")
    sys.exit(3)
if mode == ("pre-header" if pre else "bad-header"):
    print("bad")
    sys.exit(0)
if mode == ("edit-pre" if pre else "edit-final"):
    Path(sys.argv[-1]).write_bytes(b"changed")
sys.stdout.buffer.write(b"age-encryption.org/v1\n" + hashlib.sha256(payload).digest())
"""


def synthetic_rows():
    cells = {k: "" for k, _ in SCHEMAS[2025] if k != "gutter"}
    cells.update(date="1.1.2025", event_type="Yangın", casualties="-", company='A,"B"\nC')
    template = dict(report_year=2025, source_sha256=seal.sha(SOURCE), page=0, row_index=0,
                    extraction_method="test", pymupdf_version=pymupdf.__version__, **derive(cells))
    rows = [dict(template, page=p, row_index=i+1)
            for p in range(15, 37) for i in range(35 if p < 22 else 34)]
    rows[0].update(derive({**cells, "casualties": "20 ölü, 173 yaralı"}))
    return rows


class SealTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        folder = self.root / "data/sealed"
        src = self.root / "src/extract"
        self.bin = self.root / "bin"
        for directory in (folder, src, self.bin, self.root / "data/raw", self.root / "data/processed"):
            directory.mkdir(parents=True)
        # Keep test subprocesses independent of the user's repository and signing setup.
        self.patch_env = patch.dict(os.environ, {
            "PATH": str(self.bin) + os.pathsep + os.environ["PATH"],
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Fixture", "GIT_COMMITTER_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "SYNTHETIC_AGE": "",
        })
        self.patch_env.start()
        self.addCleanup(self.patch_env.stop)
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
            os.environ.pop(key, None)
        (self.bin / "git").symlink_to(shutil.which("git"))
        fake = self.bin / "age"
        fake.write_text("#!" + sys.executable + "\n" + FAKE_AGE)
        fake.chmod(0o700)
        (src / "seal.py").write_text("# synthetic")
        self.pin = src / "requirements.txt"
        self.pin.write_text("PyMuPDF==" + pymupdf.__version__ + "\n")
        self.keys = folder / "recipients.txt"
        self.keys.write_text("\n".join(KEYS) + "\n")
        self.pdf = self.root / "data/raw/kmo2025.pdf"
        self.pdf.write_bytes(SOURCE)
        self.rows = synthetic_rows()
        self.old = self.root / "data/processed/ek1_2025.jsonl"
        self.legacy = b"".join((json.dumps(dict(r, company_raw=None)) + "\n").encode()
                               for r in self.rows)
        self.old.write_bytes(self.legacy)
        self.paths = seal.artifact_paths(self.root)
        self.ignore = self.root / ".gitignore"
        self.ignore.write_text("data/raw/\ndata/processed/\ndata/sealed/*.enc\nbin/\n")
        self.git("init", "-q", "-b", "main")
        self.git("add", ".gitignore", "src", seal.RECIPIENTS)
        self.commit()
        for p in (patch.object(cli, "ROOT", self.root),
                  patch.object(cli, "DATA", self.root / "data"),
                  patch.object(seal, "PDF_SHA256", seal.sha(SOURCE)),
                  patch.object(seal, "LEGACY_SHA256", seal.sha(self.legacy)),
                  patch.object(cli, "extract", side_effect=self.extract)):
            p.start()
            self.addCleanup(p.stop)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True,
                                       stderr=subprocess.PIPE).strip()

    def commit(self):
        self.git("status", "--short")
        staged = self.git("diff", "--cached", "--name-only").splitlines()
        self.assertTrue(set(staged) <= {".gitignore", "src/extract/seal.py", "src/extract/normalize.py",
                                       "src/extract/requirements.txt", seal.RECIPIENTS,
                                       "data/sealed/kmo_2025.manifest", "data/sealed/kmo_2025.sha256"})
        self.git("commit", "-qm", "Synthetic fixture")

    def tag(self, name=TAG):
        self.git("tag", "-a", name, "-m", "synthetic")

    def extract(self, year, *, source):
        self.assertEqual((year, source), (2025, SOURCE))
        print("SENSITIVE")
        return self.rows

    def invoke(self, option="--seal-2025", error=None):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            if error is None:
                cli.main([option])
            else:
                with self.assertRaises(SystemExit) as exc:
                    cli.main([option])
                self.assertEqual(exc.exception.code, error)
        self.assertNotIn("SENSITIVE", output.getvalue())
        return output.getvalue()

    def refused(self, check):
        self.assertEqual(self.invoke(error=check), "")
        self.assertTrue(self.old.exists() or self.old.is_symlink())

    def mismatch(self, reason):
        self.assertEqual(self.invoke("--verify-2025", 1), f"MISMATCH {reason}\n")

    def test_tag_selection(self):
        self.refused("annotated-tag")
        self.git("tag", "ek1-v1.0")
        self.refused("annotated-tag")
        self.tag("ek1-v2.1-extra")
        self.refused("annotated-tag")
        self.tag()
        self.assertEqual(seal.check_tag(self.root)["tag"], TAG)
        self.tag("ek1-v3.0")
        self.refused("annotated-tag")

    def test_head_main_and_clean(self):
        self.tag()
        self.git("checkout", "-qb", "side")
        self.refused("main-branch")
        self.git("checkout", "-q", "main")
        untracked = self.root / "src/new.py"
        untracked.touch()
        self.refused("untracked-source")
        untracked.unlink()
        self.ignore.write_text(self.ignore.read_text() + "another\n")
        self.refused("tracked-tree")
        self.git("add", ".gitignore")
        self.refused("tracked-tree")
        self.commit()
        self.refused("annotated-tag")

    def test_tracked_recipients(self):
        self.git("rm", "--cached", seal.RECIPIENTS)
        self.commit()
        self.tag()
        self.refused("git-state")

    def test_recipient_grammar(self):
        for keys, error in [([], "recipient-count"), (KEYS[:1], "recipient-count"),
                            (KEYS + ["other"], "recipient-count"), ([KEYS[0]]*2, "recipient-count"),
                            ([KEYS[0], "not-a-key"], "recipient-format"),
                            ([KEYS[0], "age1short"], "recipient-format"),
                            ([KEYS[0], "age1" + "p"*57], "recipient-format"),
                            ([KEYS[0], "age1" + "p"*59], "recipient-format"),
                            ([KEYS[0], ""], "recipient-format")]:
            with self.subTest(error=error, count=len(keys)):
                self.keys.write_text("\n".join(keys) + "\n")
                with self.assertRaisesRegex(CheckError, error):
                    seal.preflight(self.root)
        self.keys.unlink()
        with self.assertRaisesRegex(CheckError, "recipients-file"):
            seal.preflight(self.root)
        link = self.root / "static"
        link.write_text("\n".join(KEYS))
        self.keys.symlink_to(link)
        with self.assertRaisesRegex(CheckError, "recipients-file"):
            seal.preflight(self.root)

    def test_preflight_before_either_input(self):
        self.tag()
        reads = []
        read_bytes = Path.read_bytes

        def watch(path):
            # Count attempted reads even when privileged test users bypass chmod.
            if path in (self.old, self.pdf):
                reads.append(path)
            return read_bytes(path)

        self.old.chmod(0)
        self.pdf.chmod(0)
        with patch.object(Path, "read_bytes", watch):
            for mode, error in [("pre-header", "age-header"), ("pre-error", "age-exit"),
                                ("no-version", "age-version")]:
                os.environ["SYNTHETIC_AGE"] = mode
                self.refused(error)
            (self.bin / "age").unlink()
            os.environ["PATH"] = str(self.bin)
            self.refused("age-path")
        self.assertFalse(reads)

    def test_preexisting_outputs(self):
        self.tag()
        for path in self.paths:
            path.write_bytes(b"partial")
            self.refused("existing-artifact")
            self.assertEqual(path.read_bytes(), b"partial")
            path.unlink()
        self.paths[0].symlink_to(self.root / "missing")
        self.refused("artifact-path")
        cli.extract.assert_not_called()

    def test_ignore_and_pin(self):
        self.tag()
        for name in ("*.manifest", "*.sha256", "!*.enc"):
            self.ignore.write_text("data/sealed/*.enc\n" + name + "\n")
            with self.assertRaises((CheckError, subprocess.CalledProcessError)):
                seal.check_outputs(self.root, self.paths)
        self.pin.write_text("PyMuPDF==0\n")
        with self.assertRaisesRegex(CheckError, "pymupdf-pin"):
            seal.check_version(self.root)

    def test_input_hashes(self):
        self.tag()
        self.old.write_bytes(b"wrong")
        self.refused("legacy-hash")
        self.old.write_bytes(self.legacy)
        self.pdf.write_bytes(b"wrong")
        self.refused("source-hash")
        cli.extract.assert_not_called()

    def test_wrong_pin_before_inputs(self):
        self.pin.write_text("PyMuPDF==0\n")
        self.git("add", "src")
        self.commit()
        self.tag()
        with patch.object(Path, "read_bytes", side_effect=AssertionError) as read:
            self.refused("pymupdf-pin")
            read.assert_not_called()
        # Satisfy the independent tag checks without touching the synthetic inputs.
        meta = dict(seal.check_tag(self.root), **seal.check_environment())
        self.paths[2].write_text(json.dumps(meta))
        self.mismatch("pymupdf-pin")
        cli.extract.assert_not_called()

    def test_verification_checkout(self):
        self.tag()
        self.invoke()
        self.git("checkout", "-qb", "side")
        self.mismatch("main-branch")
        self.git("checkout", "-q", "main")
        self.ignore.write_text(self.ignore.read_text() + "changed\n")
        self.mismatch("tracked-tree")
        (self.root / "src/extract/normalize.py").write_text("changed")
        self.git("add", ".gitignore", "src")
        self.commit()
        self.mismatch("source-diff")

    def test_input_symlinks(self):
        self.tag()
        for path, error in [(self.old, "legacy-path"), (self.pdf, "source-path")]:
            external = path.with_suffix(".fixture")
            path.rename(external)
            path.symlink_to(external)
            self.refused(error)
            path.unlink()
            external.rename(path)

    def test_secret_free_errors(self):
        self.tag()
        self.rows[0]["event_type"] = "SENSITIVE"
        self.refused("event-type page 15 row 1")
        cli.extract.side_effect = RuntimeError("SENSITIVE")
        self.refused("validation")
        self.assertFalse(any(p.exists() for p in self.paths))

    def test_validation_size(self):
        self.tag()
        self.rows.pop()
        self.refused("row-count")

    def test_legacy_cells(self):
        self.tag()
        self.rows[0]["source_sha256"] = "SENSITIVE"
        self.refused("legacy-provenance page 15 row 1")
        self.rows[0]["source_sha256"] = seal.sha(SOURCE)
        self.rows[0]["event_type_raw"] = "SENSITIVE"
        self.refused("legacy-raw page 15 row 1")

    def test_csv(self):
        row = self.rows[0]
        data = seal.csv_bytes([row])
        self.assertTrue(data.endswith(b"\r\n"))
        self.assertEqual(seal.csv_bytes([dict(reversed(list(row.items())))]), data)
        decoded, = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
        self.assertEqual(decoded["company_raw"], 'A,"B"\nC')
        self.assertEqual(decoded["affected_n"], "")
        self.assertEqual(decoded["hyphen_review_fields"], "[]")
        with patch.object(csv, "DictReader", return_value=[dict(decoded, date_raw="SENSITIVE")]):
            with self.assertRaisesRegex(CheckError, "csv-round-trip page 15 row 1"):
                seal.csv_bytes([row])
        del row["equipment_raw"]
        with self.assertRaisesRegex(CheckError, "csv-schema"):
            seal.csv_bytes([row])

    def test_age_failure_and_recipient_changes(self):
        self.tag()
        for mode, name in [("bad-header", "age-header"), ("edit-pre", "recipients-changed"),
                           ("edit-final", "recipients-changed")]:
            os.environ["SYNTHETIC_AGE"] = mode
            self.refused(name)
            self.assertFalse(any(p.exists() for p in self.paths))
            self.keys.write_text("\n".join(KEYS) + "\n")

    def test_readback_guards(self):
        encrypted = seal.HEADER + b"fake"
        digest = "a"*64
        meta = {"csv_sha256": digest}
        seal.publish(self.paths, encrypted, meta)
        for path, value, name in [
                (self.paths[0], seal.HEADER + b"wrong", "ciphertext-readback"),
                (self.paths[1], digest.encode(), "digest-readback"),
                (self.paths[1], b"b"*64+b"\n", "digest-readback"),
                (self.paths[2], b"{}", "manifest-readback")]:
            original = path.read_bytes()
            path.write_bytes(value)
            with self.assertRaisesRegex(CheckError, name):
                seal.readback(self.paths, encrypted, digest, meta)
            path.write_bytes(original)
        self.paths[0].write_bytes(b"invalid")
        with self.assertRaisesRegex(CheckError, "ciphertext-readback"):
            seal.readback(self.paths, b"invalid", digest, meta)

    def test_publication_readback_before_removal(self):
        self.tag()
        with patch.object(Path, "hardlink_to", autospec=True) as link:
            def corrupt(path, pending):
                path.write_bytes(b"{}" if path == self.paths[2] else pending.read_bytes())
            link.side_effect = corrupt
            self.refused("manifest-readback")

    def test_no_overwrite_during_publication(self):
        self.paths[0].write_bytes(b"created by concurrent writer")
        with self.assertRaises(FileExistsError):
            seal.publish(self.paths, seal.HEADER + b"fake", {"csv_sha256": "a"*64})
        self.assertEqual(self.paths[0].read_bytes(), b"created by concurrent writer")

    def test_removal_guards(self):
        with self.assertRaisesRegex(CheckError, "legacy-changed"):
            seal.remove_legacy(self.old, b"wrong")
        with patch.object(Path, "unlink"):
            with self.assertRaisesRegex(CheckError, "legacy-removal"):
                seal.remove_legacy(self.old, self.legacy)

    def test_fsync_order(self):
        self.tag()
        calls = []
        fsync, unlink, readback = os.fsync, Path.unlink, seal.readback

        def record_sync(fd):
            stat = os.fstat(fd)
            for path in (*self.paths, self.paths[0].parent):
                if path.exists() and os.path.samestat(stat, path.stat()):
                    calls.append(path.name)
            fsync(fd)

        def record_unlink(path, *args, **kwargs):
            if path == self.old:
                calls.append("unlink")
            return unlink(path, *args, **kwargs)

        def record_readback(*args):
            readback(*args)
            calls.append("readback")

        with patch.object(os, "fsync", record_sync), patch.object(Path, "unlink", record_unlink), \
                patch.object(seal, "readback", record_readback):
            self.invoke()
        self.assertEqual(calls, ["readback", *(p.name for p in self.paths), "sealed", "unlink"])

    def test_fsync_failure_preserves_legacy(self):
        self.tag()
        with patch.object(os, "fsync", side_effect=OSError("SENSITIVE")):
            self.refused("artifact-sync")
        self.assertEqual(self.old.read_bytes(), self.legacy)

    def test_manifest_and_read_only_verification(self):
        self.tag()
        output = self.invoke()
        self.assertIn("restored cells 755, changed retained cells 0", output)
        self.assertIn("'placeholder': 754", output)
        self.assertIn("text (20, 173) delta (0, 0)", output)
        enc, digest, manifest = self.paths
        payload = seal.csv_bytes(self.rows)
        self.assertEqual(enc.read_bytes(), seal.HEADER + hashlib.sha256(payload).digest())
        self.assertFalse(self.old.exists())
        self.assertEqual(digest.read_bytes(), (seal.sha(payload) + "\n").encode())
        metadata = json.loads(manifest.read_bytes())
        self.assertEqual(metadata, dict(
            tag=TAG, commit_sha=self.git("rev-parse", "HEAD"),
            python_version=platform.python_version(), pymupdf_version=pymupdf.__version__,
            unidata_version=unicodedata.unidata_version, mupdf_version=pymupdf.mupdf_version,
            system=platform.system(), machine=platform.machine(),
            os_release=platform.mac_ver()[0] or platform.release(),
            age_path=str(self.bin / "age"), git_path=str(self.bin / "git"),
            age_sha256=hashlib.sha256((self.bin / "age").read_bytes()).hexdigest(),
            age_version="vTEST", source_sha256=seal.sha(SOURCE), legacy_sha256=seal.sha(self.legacy),
            recipients_sha256=seal.sha(self.keys.read_bytes()), row_count=755,
            csv_sha256=seal.sha(payload), csv_format="canonical CSV v1", field_order=list(self.rows[0]),
            encoding="UTF-8", record_separator="CRLF", lists="JSON", null="blank"))
        enc.unlink()
        (self.bin / "age").unlink()
        self.git("add", str(manifest), str(digest))
        self.commit()
        snapshot = {p: p.stat().st_mtime_ns for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(self.invoke("--verify-2025"), "MATCH\n")
        self.assertEqual(snapshot, {p: p.stat().st_mtime_ns for p in self.root.rglob("*") if p.is_file()})
        self.rows[0]["company_raw"] = "SENSITIVE"
        self.mismatch("digest")
        self.rows[0]["company_raw"] = 'A,"B"\nC'
        (self.root / "src/extract/seal.py").write_text("changed")
        self.git("add", "src")
        self.commit()
        self.mismatch("source-diff")

    def test_environment_before_inputs(self):
        self.tag()
        runtime_changes = [
            (platform, "python_version", lambda: "3.11.1"),
            (unicodedata, "unidata_version", "14.0.0"),
            (pymupdf, "__version__", "0.0"),
            (pymupdf, "mupdf_version", "0.0"),
        ]
        for obj, attr, value in runtime_changes:
            with self.subTest(attr=attr), patch.object(obj, attr, value), \
                    patch.object(Path, "read_bytes", side_effect=AssertionError) as read:
                self.refused("environment")
                read.assert_not_called()
        self.invoke()
        for obj, attr, value in runtime_changes:
            with self.subTest(verify=attr), patch.object(obj, attr, value):
                self.mismatch("environment")

    def test_environment_manifest(self):
        self.tag()
        self.invoke()
        manifest = self.paths[2]
        meta = json.loads(manifest.read_bytes())
        for field in ("python_version", "unidata_version", "pymupdf_version", "mupdf_version"):
            with self.subTest(field=field):
                manifest.write_text(json.dumps({**meta, field: "0.0"}))
                self.mismatch("environment")
        manifest.write_text(json.dumps({**meta, "python_version": "3.10.99"}))
        self.assertEqual(self.invoke("--verify-2025"), "MATCH\n")

    def test_verification_guards(self):
        self.tag()
        self.invoke()
        _, digest, manifest = self.paths
        meta = json.loads(manifest.read_text())
        self.git("tag", "ek1-v0.0")
        self.tag("unrelated")
        for field, value, reason in [("tag", "unrelated", "manifest-tag"),
                                     ("tag", "ek1-v0.0", "tag-type"),
                                     ("tag", "ek1-v123.123", "git-error"),
                                     ("commit_sha", "0"*40, "tag-commit"),
                                     ("csv_sha256", "0"*64, "digest")]:
            manifest.write_text(json.dumps({**meta, field: value}))
            self.mismatch(reason)
        manifest.write_text(json.dumps(meta))
        digest.write_text("a"*64 + "\n")
        self.mismatch("digest")
        self.pdf.write_bytes(b"wrong")
        self.mismatch("source-hash")

    def test_verification_private_errors(self):
        self.tag()
        self.invoke()
        for exc in (RuntimeError("SENSITIVE"), CheckError("SENSITIVE")):
            cli.extract.side_effect = exc
            self.mismatch("validation")

    def test_unrelated_tag_history(self):
        self.tag()
        self.invoke()
        manifest = self.paths[2]
        meta = json.loads(manifest.read_text())
        self.git("checkout", "--orphan", "independent", "-q")
        self.ignore.write_text(self.ignore.read_text() + "other\n")
        self.git("add", ".gitignore")
        self.commit()
        self.tag("ek1-v88.0")
        meta.update(tag="ek1-v88.0", commit_sha=self.git("rev-parse", "HEAD"))
        manifest.write_text(json.dumps(meta))
        self.git("checkout", "-q", "main")
        self.mismatch("ancestry")
