"""Synthetic review in disposable Git repositories. Never open a real report."""

import csv
import io
import json
import stat
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from src.extract import seal
from src.extract.errors import CheckError
from src.extract.normalize import parse_casualties
from tools import casualty_review as review

if __package__:
    from . import test_extract, test_seal
else:
    import test_extract
    import test_seal


class WordFormTests(unittest.TestCase):
    def test_frozen_phrases(self):
        # Reuse the complete synthetic phrase set, including future additions.
        with patch.object(test_extract, "parse_casualties", wraps=parse_casualties) as parser:
            test_extract.FieldTests("test_casualties").test_casualties()
        self.assertGreaterEqual(parser.call_count, 32)
        for call in parser.call_args_list:
            value, = call.args
            self.assertEqual(review.review_status(value)[0],
                             parse_casualties(value)["casualty_parse_status"])

    def test_allowed_forms(self):
        for label in ("ölü", "öldü", "ölüm", "yaralı", "yaralandı", "yaralanan",
                      "yaralanmış", "etkilenen", "etkilendi", "etkilenmiş",
                      "hayatını kaybetti", "yaşamını yitirdi", "dumandan etkilendi"):
            self.assertEqual(review.review_status("1 " + label), ("parsed", False))
        self.assertEqual(review.review_status("Ölü: 1"), ("parsed", False))
        self.assertEqual(review.review_status("1 ÖLÜ,2 YARA-\nLI"), ("parsed", False))

    def test_unlisted_forms_and_multiple_matches(self):
        for value in ("1 işçi öldürülmedi", "Öldürülmedi: 1", "1 kişi hayatını yitirdi",
                      "2 yaşamını kaybetti", "1 ölü,2 yaralıydı", "1 dumandan etkilendiler",
                      "3 yaralıydı ve 1 ölü"):
            self.assertEqual(review.review_status(value), ("parsed", True))
        self.assertEqual(review.review_status("1 yaralı (1 öldürülmedi)"), ("partial", False))
        self.assertEqual(review.review_status("1 yaralıydı ?"), ("partial", False))
        self.assertEqual(review.review_status("(1 öldürülmedi)"), ("unparsed", False))


class ReviewTests(unittest.TestCase):
    def setUp(self):
        # Reuse the isolated main branch, synthetic PDF bytes and mocked extract().
        fixture = self.fixture = test_seal.SealTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        self.path = fixture.root / review.TEMPLATE
        self.samples = ("1 yaralı (PRIVATE)", "SYNTHETIC", "2 işçi öldürülmedi", "Ölü: 1")
        for row, value in zip(fixture.rows, self.samples):
            row.update(casualties_raw=value, **parse_casualties(value))
        fixture.tag("ek1-v1.0")
        metadata = dict(seal.check_environment(), tag="ek1-v1.0",
                        commit_sha=fixture.git("rev-parse", "HEAD"),
                        csv_sha256=seal.sha(seal.csv_bytes(fixture.rows)))
        fixture.paths[2].write_text(json.dumps(metadata))
        fixture.git("add", review.MANIFEST)
        fixture.commit()

    def invoke(self, *args, error=None):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = review.main(args)
        self.assertEqual(result, int(error is not None))
        self.assertEqual(err.getvalue(), "" if error is None else error + "\n")
        if error:
            self.assertEqual(out.getvalue(), "")
        contents = self.path.read_text() if self.path.exists() else ""
        for marker in (*self.samples, "SENSITIVE", "PRIVATE", "öldürülmedi"):
            self.assertNotIn(marker, out.getvalue() + err.getvalue() + contents)
        return out.getvalue()

    def test_count_and_lists(self):
        self.assertEqual(self.invoke("--count"),
                         "{'parsed': 2, 'partial': 1, 'unparsed': 1, 'placeholder': 751}\n"
                         "partial+unparsed 2\nflagged parsed 1\n")
        base = ("report_year,page,row_index,frozen_status,word-form\n"
                "2025,15,1,partial,0\n2025,15,2,unparsed,0\n")
        self.assertEqual(self.invoke("--list"), base)
        self.assertEqual(self.invoke("--list", "--include-flagged"), base + "2025,15,3,parsed,1\n")
        self.assertFalse(self.path.exists())

    def test_private_template_and_no_overwrite(self):
        self.assertEqual(self.invoke("--template"), "")
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        original = self.path.read_bytes()
        self.invoke("--template", "--include-flagged", error="template-exists")
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(len(original.splitlines()), 3)
        self.path.unlink()
        self.assertEqual(self.invoke("--template", "--include-flagged"), "")
        rows = list(csv.reader(self.path.read_text().splitlines()))
        self.assertEqual(rows[0], ["report_year", "page", "row_index", "source_sha256",
                                   "frozen_status", "deaths_adj", "injured_adj", "affected_adj", "reason"])
        self.assertEqual(rows[1:], [["2025", "15", str(i), seal.sha(test_seal.SOURCE),
                                     status, "", "", "", ""]
                                    for i, status in enumerate(("partial", "unparsed", "parsed"), 1)])

    def test_digest_before_any_output(self):
        self.fixture.rows[-1]["company_raw"] = "PRIVATE"
        for mode in ("--count", "--list", "--template"):
            self.invoke(mode, error="digest")
        self.assertFalse(self.path.exists())

    def test_preconditions_before_pdf(self):
        f = self.fixture
        with patch.object(seal, "read_pdf") as read:
            for args in ([], ["--count", "--include-flagged"], ["--count", "--list"], ["PRIVATE"]):
                self.invoke(*args, error="arguments")
            f.git("checkout", "-qb", "side")
            self.invoke("--count", error="main-branch")
            f.git("checkout", "-q", "main")
            with patch.object(seal, "check_environment", side_effect=CheckError("environment")):
                self.invoke("--count", error="environment")
            with patch.object(seal, "check_version", side_effect=CheckError("pymupdf-pin")):
                self.invoke("--count", error="pymupdf-pin")
            f.pin.write_text("changed")
            self.invoke("--count", error="tracked-tree")
            f.git("add", "src")
            f.commit()
            self.invoke("--count", error="source-diff")
            read.assert_not_called()

    def test_source_hash_and_diagnostics(self):
        with patch.object(seal, "validated_rows") as validate:
            for failure in (ValueError("PRIVATE"), CheckError("PRIVATE page 1 row 2")):
                validate.side_effect = failure
                self.invoke("--count", error="validation")
        self.fixture.pdf.write_bytes(b"changed")
        self.invoke("--count", error="source-hash")
