from importlib import import_module
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from whatsthediff import compare, Report, Change
from whatsthediff.compare import Cell, Value, _classify, _cell, _patterns
from whatsthediff.__main__ import main

HERE = Path(__file__).parent / "fixtures"
OLD, NEW = HERE / "original.xlsx", HERE / "revised.xlsx"


def number(n):
    return Cell(None, Value("number", n))


def formula(s, n=None):
    return Cell(s, None if n is None else number(n).result)


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.diff = compare(OLD, NEW)
        self.cells = {(c.sheet, c.address): c for c in self.diff.changes}

    def test_totals_count_each_cell_once(self):
        self.assertEqual(self.diff.summary, dict(
            cells=16, data=9, formulas=4, results=3, hardcoded=1, missing_results=0,
            sheets_added=1, sheets_removed=0))
        self.assertEqual(len(self.cells), len(self.diff.changes))
        self.assertEqual([s.status for s in self.diff.sheets],
                         ["Changed", "Changed", "Unchanged", "Added"])
        self.assertIn("Orders!E7", str(self.diff))

    def test_per_sheet_summary(self):
        sheets = self.diff.to_dict()["sheets"]
        self.assertEqual([(x["name"], x["data"], x["formulas"], x["results"],
                           x["cells"], x["hardcoded"]) for x in sheets],
                         [("Orders", 2, 4, 1, 7, 1), ("Packing", 3, 0, 2, 5, 0),
                          ("Contacts", 0, 0, 0, 0, 0), ("Pickup", 4, 0, 0, 4, 0)])
        for report in [self.diff, compare(NEW, OLD), compare(OLD, OLD),
                       compare(OLD, NEW, tolerance=20, context_limit=0)]:
            for key in ("cells", "data", "formulas", "results", "hardcoded"):
                self.assertEqual(sum(getattr(s, key) for s in report.sheets), report.summary[key])
            for sheet in report.sheets:
                self.assertLessEqual(sheet.hardcoded, sheet.formulas)
                self.assertEqual(sheet.cells, sum(c.sheet == sheet.name for c in report.changes))

    def test_same_value_lost_formula(self):
        c = self.cells["Orders", "E7"]
        self.assertEqual(c.action, "Formula to value")
        self.assertEqual(c.before, formula("=B7*C7", 18000))
        self.assertEqual(c.after, number(18000))

    def test_changed_formula_and_result_count_once(self):
        c = self.cells["Orders", "E4"]
        self.assertEqual(c.category, "formula")
        self.assertEqual(c.after, formula("=B4*C4+D4", 12100))
        self.assertEqual(c.before, formula("=B4*C4", 12000))
        self.assertEqual(self.diff.to_dict()["patterns"], [
            dict(sheet="Orders", start="E4", end="E6", count=3)])

    def test_result_only_and_data(self):
        c = self.cells["Packing", "C2"]
        self.assertEqual(c.category, "result")
        self.assertEqual(c.before.formula, c.after.formula)
        self.assertEqual((c.before.result.value, c.after.result.value), (3, 4))
        self.assertEqual(self.cells["Packing", "D6"].action, "Value cleared")
        self.assertEqual(self.cells["Packing", "D3"].action, "Value added")
        self.assertEqual(self.cells["Orders", "F3"].action, "Value edited")

    def test_reverse(self):
        reverse = compare(NEW, OLD)
        self.assertEqual(reverse.summary["sheets_removed"], 1)
        self.assertEqual(reverse.summary["hardcoded"], 0)
        for c in reverse.changes:
            orig = self.cells[c.sheet, c.address]
            self.assertEqual((c.before, c.after), (orig.after, orig.before))

    def test_self(self):
        self.assertFalse(compare(OLD, OLD).changes)

    def test_cli(self):
        with patch("builtins.print"):
            self.assertEqual(main([str(OLD), str(NEW), "--check"]), 1)
            self.assertEqual(main([str(NEW), str(NEW), "--check"]), 0)
            self.assertEqual(main(["not-supported.xls", str(NEW)]), 2)
            self.assertEqual(main([str(OLD), str(NEW), "-o", str(OLD)]), 2)

    def test_tolerance(self):
        self.assertIsNone(_classify(number(1), number(1.01), .01))
        self.assertIsNotNone(_classify(number(1), number(1.011), .01))
        self.assertEqual(_classify(formula("=1",1), formula("=2",2), 100)[0], "formula")
        for bad in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                compare(OLD, NEW, tolerance=bad)

    def test_types_and_blank(self):
        one = number(1)
        for kind, val in [("text","1"), ("boolean",True)]:
            self.assertEqual(_classify(one, Cell(None, Value(kind,val)),0)[0], "data")
        self.assertIsNone(_classify(one, number(1.0), 0))
        self.assertEqual(_classify(None, number(0), 0)[1], "Value added")
        self.assertEqual(_classify(None, formula("=1"), 0)[1], "Formula added")
        self.assertEqual(_classify(formula("=1"), None, 0)[1], "Formula cleared")
        raw = SimpleNamespace(data_type="s", value="=1")
        self.assertEqual(_cell(raw, raw), Cell(None, Value("text","=1")))

    def test_missing_cache(self):
        self.assertIsNone(_classify(formula("=C1",0), formula("=C1"), 0))
        self.assertEqual(_classify(formula("=C1"), formula("=C2"), 0)[0], "formula")
        self.assertEqual(_classify(formula("=C1",0), formula("=C1",1), 0)[0], "result")
        rows = [[(formula("=B1"),)], [(formula("=B1", 10),)], (), (), (), ()]
        with patch.object(import_module("whatsthediff.compare"), "_rows", side_effect=rows):
            report = compare(OLD, OLD)
        self.assertFalse(report.changes)
        self.assertEqual(report.summary["missing_results"], 1)

    def test_repeated_edits_respect_gaps_and_absolute_refs(self):
        changes = [Change('S',f'C{i}', 'formula','Formula edited',
                          formula(f'=B{i}*$A$1'),formula(f'=B{i}*$A$2')) for i in (1,2,4)]
        self.assertEqual(_patterns(changes), [dict(sheet='S', start='C1', end='C2', count=2)])

    def test_report_escapes_embedded_content(self):
        text = '</script><script>alert("unsafe")</script>'
        data = Change("A","B9","data","Value added",None,Cell(None,Value("text",text)))
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.html"
            Report("old","new",(),(data,),0).to_html(path)
            page = path.read_text(encoding="utf-8")
            self.assertNotIn(text,page)
            payload = json.loads(page.split('id="payload">')[1].split('</script>')[0])
            self.assertEqual(payload["changes"][0]["after"]["result"]["value"],text)

    def test_grid_context_is_separate_from_changes(self):
        self.assertEqual(self.diff.omitted, 0)
        self.assertNotIn("context", self.diff.to_dict())
        self.assertTrue(any(name == "Orders" and addr == "A2" and a.result.value == "Lark"
                            for name, addr, a, b in self.diff.context))
        original_count = len(self.diff.context)
        limited = compare(OLD, NEW, context_limit=2)
        self.assertEqual(len(limited.context), 2)
        self.assertEqual(limited.omitted, original_count - 2)
        self.assertEqual(self.diff.to_dict(), limited.to_dict())
        for bad in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                compare(OLD, NEW, context_limit=bad)

    def test_changes_only_drops_surrounding_values(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.html"
            with patch("builtins.print"):
                self.assertEqual(main([str(OLD), str(NEW), "--changes-only", "-o", str(path)]), 0)
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("Lark", text)
            self.assertIn("Small boxes", text)
            data = json.loads(text.split('id="payload">')[1].split('</script>')[0])
            self.assertEqual(data["context"], [])
            self.assertEqual(data["omitted"], len(self.diff.context))

    def test_context_retains_both_numeric_values_with_tolerance(self):
        with TemporaryDirectory() as tmp:
            diff = compare(OLD, NEW, tolerance=20)
            path = diff.to_html(Path(tmp) / "review.html")
            text = path.read_text(encoding="utf-8")
            data = json.loads(text.split('id="payload">')[1].split('</script>')[0])
            row = next(x for x in data["context"] if x[:2] == ["Orders", "B2"])
            self.assertEqual([c["result"]["value"] for c in row[2:]], ["36", "48"])

    def test_macro_extension_read_only(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.xlsm"
            original = OLD.read_bytes()
            path.write_bytes(original)
            self.assertFalse(compare(OLD, path).changes)
            self.assertEqual(path.read_bytes(),original)
            path.write_bytes(b"not a workbook")
            with self.assertRaisesRegex(ValueError, "unencrypted"):
                compare(OLD, path)


if __name__ == "__main__":
    unittest.main()
