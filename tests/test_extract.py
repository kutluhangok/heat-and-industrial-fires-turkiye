"""Only synthetic records, in-memory PDFs and temporary directories."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import pymupdf

from src.extract import __main__ as cli
from src.extract.layout import REPORTS, SCHEMAS, crossing_rule, page_rows
from src.extract.normalize import derive, fold, parse_casualties, parse_date, turkish


def record(year=2020, page=1):
    return dict(report_year=year, page=page, row_index=1, source_sha256="synthetic",
                **derive(dict(date=f"1.1.{year}", event_type="YANGIN", casualties="-",
                              company="Test\nA", other="Örnek")))


class FieldTests(unittest.TestCase):
    def test_turkish_raw_and_ascii(self):
        raw = "  Iİ I\u0307\nÇĞÖŞÜ  "
        row = derive(dict(date="", event_type="YANGIN", place=raw, casualties=""))
        self.assertEqual(row["place_raw"], raw)
        self.assertEqual(row["place_norm"], "ıi i çğöşü")
        self.assertEqual(row["place_ascii"], "ii i cgosu")
        self.assertEqual(row["event_type"], "fire")
        self.assertEqual(turkish("İIıi"), "iııi")
        self.assertEqual(fold("a–b—c-d−e"), "a b c d e")
        self.assertEqual(turkish("12-\nK K-\n2 3-\n4"), "12- k k- 2 3- 4")

    def test_unredacted_and_wrap_flag(self):
        row = derive(dict(date="", event_type="Patlama", company="A-B",
                          other="içerik", province_district="İs-\ntan-\nbul",
                          casualties="4 kişi yaralı"))
        self.assertEqual(row["company_norm"], "a-b")
        self.assertEqual(row["other_ascii"], "icerik")
        self.assertEqual(row["province_district_norm"], "istanbul")
        self.assertEqual(row["province_district_raw"], "İs-\ntan-\nbul")
        self.assertEqual(row["hyphen_review_fields"], ["province_district"])
        self.assertEqual(row["casualties_raw"], "4 kişi yaralı")
        self.assertNotIn("withheld_fields", row)

    def test_date_precision(self):
        for value, iso, precision in [
            ("29.2.2020", "2020-02-29", "day"), ("2.2021", "2021-02", "month"),
            ("29.2.2021", None, "unknown"), ("0.2020", None, "unknown"), ("", None, "unknown"),
        ]:
            self.assertEqual(parse_date(value), (iso, precision))
            row = derive(dict(date=value, event_type="Patlama", casualties=""))
            self.assertEqual(row["date_iso"], iso)
            self.assertEqual(row["event_type"], "explosion")
            self.assertEqual(row["date_basis"], "unknown")
            self.assertNotIn("press_date_offset_possible", row)

    def test_casualties(self):
        for value, deaths, injuries, affected, status in [
            ("4 kişi yaralı", None, 4, None, "parsed"),
            ("1 Ölü,2\nYaralı", 1, 2, None, "parsed"),
            ("1 ölü 2 yaralı ve 5 kişi dumandan etkilendi", 1, 2, 5, "parsed"),
            ("0 ölü, 1 yaralı + 2 yaralı", 0, 3, None, "parsed"),
            ("1 yaralı, 3 ?", None, 1, None, "partial"),
            ("2 etkilenen", None, None, 2, "parsed"),
            ("-", None, None, None, "placeholder"),
            ("", None, None, None, "placeholder"),
            ("5 kişi", None, None, None, "unparsed"),
            ("1 kişi yaralanmadı", None, None, None, "unparsed"),
            ("5 işçi yaralanmadan kurtarıldı", None, None, None, "unparsed"),
            ("1 kişi hayatını kaybetmedi", None, None, None, "unparsed"),
            ("1 kişi hayatını yitirmedi", None, None, None, "unparsed"),
            ("1 kişi ölümden döndü", None, None, None, "unparsed"),
            ("1 kişi ölümcül şekilde yaralandı", None, 1, None, "parsed"),
            ("iki itfaiye eri ağır şekilde yaralandı", None, 2, None, "parsed"),
            ("üç itfaiyeci hafif yaralıydı", None, 3, None, "parsed"),
            ("bir çalışan hayatını yitirdi", 1, None, None, "parsed"),
            ("Ölü: 1, Yaralı: beş", 1, 5, None, "parsed"),
            ("on işçi ağır/hafif şekilde yaralandı", None, 10, None, "parsed"),
            ("4 yaralı (1 ağır)", None, 4, None, "partial"),
            ("4 (1 ağır) yaralı", None, 4, None, "partial"),
            ("3 yaralı (1 ağır yaralı)", None, 3, None, "partial"),
            ("6 ölüm, 2 kişi hayatını kaybetti", 8, None, None, "parsed"),
            ("3 kişi öldü", 3, None, None, "parsed"),
            ("a1 yaralı", None, None, None, "unparsed"),
            ("birkaç yaralı", None, None, None, "unparsed"),
            ("yedişer yaralı", None, None, None, "unparsed"),
            ("xölü: 3", None, None, None, "unparsed"),
            ("—", None, None, None, "placeholder"),
            ("–", None, None, None, "placeholder"),
            ("?", None, None, None, "placeholder"),
        ]:
            with self.subTest(value=value):
                self.assertEqual(parse_casualties(value), dict(
                    deaths_n=deaths, injured_n=injuries, affected_n=affected,
                    casualty_parse_status=status))

    def test_number_words(self):
        words = "bir iki üç dört beş altı yedi sekiz dokuz on"
        for n, word in enumerate(words.split(), 1):
            self.assertEqual(parse_casualties(word + " yaralı")["injured_n"], n)


class LayoutTests(unittest.TestCase):
    def test_pinned_ranges_and_schemas(self):
        self.assertEqual(REPORTS, {2018: (13, 18, 436), 2019: (19, 31, 541),
                                   2020: (20, 38, 493), 2021: (21, 39, 394),
                                   2022: (22, 44, 587), 2025: (15, 36, 755)})
        base = "date event_type casualties company ignition_source "
        middle = base + "mechanism province_district "
        recent = middle + "place facility_type sector section equipment_material other"
        previous = middle + "facility_type sector section equipment_material"
        expected = {
            2018: base + "province_district facility_type sector section_equipment",
            2019: previous, 2020: previous, 2021: recent, 2022: recent,
            2025: base + "mechanism province gutter district neighborhood_osb facility_type sector section equipment",
        }
        self.assertEqual({y: " ".join(k for k, _ in schema) for y, schema in SCHEMAS.items()}, expected)
        self.assertEqual(SCHEMAS[2025][12][1], "Bölümz")
        self.assertEqual(SCHEMAS[2022][11][1], "EkipmanMalzeme")
        for year in (2017, 2023, 2024):
            with self.assertRaises(KeyError):
                cli.extract(year)

    def test_synthetic_pdf_crossing_stroke(self):
        schema = (("date", "Date"), ("event_type", "Type"), ("other", "Note"))
        with pymupdf.open() as doc, patch.dict(SCHEMAS, {2019: schema}):
            page = doc.new_page(width=420, height=595)
            for x in (36, 150, 240, 383.53):
                page.draw_line((x, 520), (x, 570))
            for y in (520, 540, 559.36, 570):
                page.draw_line((36, y), (383.53, y))
            for x, title, value in [(40, "Date", "1.1.2019"), (154, "Type", "Fire"), (244, "Note", "top")]:
                page.insert_text((x, 534), title, fontsize=8)
                page.insert_text((x, 552), value, fontsize=8)
            page.insert_text((244, 567), "bottom", fontsize=8)
            self.assertEqual(page.find_tables().tables[0].row_count, 3)
            rows = list(page_rows(page, 2019))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][2]["other"], "top\nbottom")
            self.assertEqual(rows[0][1], "pymupdf.find_tables.exclude_crossing_rule")

    def test_footer_count_and_filter(self):
        stroke = dict(type="s", rect=(36, 559.36, 383.53, 559.36))
        border = dict(type="s", rect=(36, 563.6, 70, 563.6))
        self.assertTrue(crossing_rule(stroke))
        self.assertFalse(crossing_rule(border))
        page = Mock(number=20)
        for year in (2019, 2020, 2021):
            for paths in ([border], [stroke, stroke]):
                page.get_drawings.return_value = paths
                with self.assertRaisesRegex(ValueError, "one crossing"):
                    list(page_rows(page, year))
            page.get_drawings.return_value = [stroke, border]
            page.find_tables.return_value.tables = [Mock(), Mock()]
            with self.assertRaisesRegex(ValueError, "one table"):
                list(page_rows(page, year))
            page.find_tables.assert_called_with(paths=[border])

    def test_gutter_and_grid_guards(self):
        header = [label for _, label in SCHEMAS[2025]]
        body = ["-"] * len(header)
        body[7] = None
        table = Mock()
        table.extract.return_value = [header, body]
        table.rows = [Mock(cells=[None, (1, 2, 3, 4)])]
        table.bbox = (1, 2, 3, 6)
        page = Mock(number=14)
        page.find_tables.return_value.tables = [table]
        page.get_text.return_value = ["word"]
        index, _, fields = next(page_rows(page, 2025))
        self.assertEqual(index, 1)
        self.assertNotIn("gutter", fields)
        self.assertEqual(len(fields), 13)
        body[2] = None
        with self.assertRaisesRegex(ValueError, "missing grid cell"):
            list(page_rows(page, 2025))
        body[2], body[7] = "-", "unexpected"
        with self.assertRaisesRegex(ValueError, "gutter"):
            list(page_rows(page, 2025))
        body[7] = None
        page.get_text.return_value = []
        with self.assertRaisesRegex(ValueError, "type words"):
            list(page_rows(page, 2025))
        header.reverse()
        with self.assertRaisesRegex(ValueError, "header"):
            list(page_rows(page, 2025))


class BatchTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "data"
        self.out = self.data / "processed"
        self.out.mkdir(parents=True)
        for p in (patch.object(cli, "OUTPUT", self.out), patch.object(cli, "DATA", self.data),
                  patch.dict(REPORTS, {y: (1, 1, 1) for y in REPORTS}), redirect_stdout(io.StringIO())):
            p.__enter__()
            self.addCleanup(p.__exit__, None, None, None)

    def test_extract_version_and_missing_year_guard(self):
        (self.data / "raw").mkdir()
        with pymupdf.open() as pdf:
            pdf.new_page()
            pdf.save(self.data / "raw" / "kmo2020.pdf")
        cells = dict(date="1.1.2020", event_type="Yangın", casualties="2 yaralı")
        with patch.object(cli, "page_rows", return_value=[(1, "test", cells)]):
            row, = cli.extract(2020)
        self.assertEqual(row["pymupdf_version"], pymupdf.__version__)
        self.assertEqual(row["injured_n"], 2)
        with self.assertRaisesRegex(ValueError, "^validation-source$"):
            cli.extract(2025)
        with self.assertRaises(ValueError):
            cli.save({2025: [record(2025)]})

    def test_main_default(self):
        with patch.object(cli, "extract", side_effect=lambda y: [record(y)]) as extract:
            cli.main([])
            self.assertEqual([c.args[0] for c in extract.call_args_list], list(range(2018, 2023)))
        self.assertEqual(len(list(self.out.glob("*.jsonl"))), 5)
        self.assertEqual(cli.read_jsonl(self.out / "ek1_2020.jsonl"), [record()])

    def test_validation_precedes_replacement(self):
        first = self.out / "ek1_2018.jsonl"
        first.write_bytes(b"original")
        for bad in [[], [record(), dict(record(), row_index=2)],
                    [dict(record(), event_type="unknown")],
                    [dict(record(), date_iso="2019-01-01")], [dict(record(), date_iso=None)]]:
            with self.assertRaises(ValueError):
                cli.save({2018: [record(2018)], 2020: bad})
            self.assertEqual(first.read_bytes(), b"original")
        REPORTS[2020] = (1, 2, 2)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            cli.validate(2020, [record(), record()])
        with self.assertRaisesRegex(ValueError, "missing"):
            cli.validate(2020, [record(), dict(record(), row_index=2)])

    def test_late_round_trip_failure(self):
        first = self.out / "ek1_2018.jsonl"
        first.write_bytes(b"original")
        with patch.object(cli, "read_jsonl", side_effect=[[record(2018)], []]):
            with self.assertRaisesRegex(ValueError, "round-trip"):
                cli.save({2018: [record(2018)], 2020: [record()]})
        self.assertEqual(first.read_bytes(), b"original")
        self.assertEqual(list(self.out.iterdir()), [first])

    def test_private_diff(self):
        before = dict(record(), company_raw=None)
        target = self.out / "ek1_2020.jsonl"
        target.write_text(json.dumps(before) + "\n")
        cli.save({2020: [record()]}, diff=True)
        change, = cli.read_jsonl(self.out / "ek1_diff_2018_2022.jsonl")
        self.assertEqual(change["field"], "company_raw")
        self.assertEqual(change["after"], "Test\nA")
        with self.assertRaises(FileExistsError):
            cli.save({2020: [record()]}, diff=True)
        self.assertEqual(cli.read_jsonl(self.out / "ek1_diff_2018_2022.jsonl"), [change])
        with self.assertRaisesRegex(ValueError, "raw cell"):
            cli.diff_cells(2020, [record()], [dict(record(), date_raw="changed")])
        with self.assertRaises(ValueError):
            cli.diff_cells(2025, [], [])

    def test_no_command_line_recipient(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli.main(["--seal-2025", "age1test"])
