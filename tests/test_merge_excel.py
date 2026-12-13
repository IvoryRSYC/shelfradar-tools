"""Run: python -m unittest discover -s tests -v   (needs openpyxl)"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook, load_workbook

from shelfradar_tools import merge_excel as m

EX = Path(__file__).resolve().parent.parent / "examples"


def run(*argv):
    err = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
        code = m.main([str(a) for a in argv])
    return code, err.getvalue()


def rows(path, sheet=0):
    wb = load_workbook(path)
    ws = wb.worksheets[sheet]
    return [list(r) for r in ws.iter_rows(values_only=True)], wb.sheetnames


class StackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_examples_header_union_and_source(self):
        out = self.tmp / "m.xlsx"
        code, _ = run(EX / "shopify-orders.csv", EX / "marketplace-orders.csv", "-o", out)
        self.assertEqual(code, 0)
        data, names = rows(out)
        self.assertEqual(names, ["Merged"])
        self.assertEqual(data[0], ["Source", "Order ID", "Date", "Product", "Qty", "Price", "Channel"])
        self.assertEqual(len(data), 5)
        self.assertEqual(data[1][0], "shopify-orders.csv")
        self.assertIn(data[1][6], (None, ""))           # column missing in file 1 stays blank
        self.assertEqual(data[3][6], "Amazon")
        self.assertEqual(data[1][4], 2)                  # numbers typed
        self.assertEqual(data[1][5], 18.5)

    def test_case_insensitive_headers_dedupe_blank(self):
        a = self.tmp / "a.csv"
        b = self.tmp / "b.csv"
        a.write_text("SKU,qty\n00123,5\n,\nX,1\n", encoding="utf-8")
        b.write_text("sku;QTY\nX;1\nY;2\n", encoding="utf-8")   # semicolon CSV
        out = self.tmp / "m.xlsx"
        code, _ = run(a, b, "-o", out, "--dedupe", "--no-source")
        self.assertEqual(code, 0)
        data, _ = rows(out)
        self.assertEqual(data[0], ["SKU", "qty"])
        self.assertEqual(data[1:], [["00123", 5], ["X", 1], ["Y", 2]])   # leading zero kept as text

    def test_xlsx_multi_sheet_and_sheets_mode(self):
        src = self.tmp / "book.xlsx"
        wb = Workbook()
        wb.active.title = "Jan"
        wb.active.append(["Item", "Qty"])
        wb.active.append(["Pen", 3])
        ws = wb.create_sheet("Feb")
        ws.append(["Item", "Qty"])
        ws.append(["Ink", 7])
        wb.save(src)
        out = self.tmp / "s.xlsx"
        code, _ = run(src, EX / "shopify-orders.csv", "--mode", "sheets", "-o", out)
        self.assertEqual(code, 0)
        _, names = rows(out)
        self.assertEqual(names, ["book-Jan", "book-Feb", "shopify-orders"])
        data, _ = rows(out, 1)
        self.assertEqual(data, [["Source", "Item", "Qty"], ["book.xlsx / Feb", "Ink", 7]])

    def test_folder_input_skips_output_and_bad_files(self):
        d = self.tmp / "in"
        d.mkdir()
        (d / "ok.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        (d / "old.xls").write_bytes(b"not really xls")
        (d / "notes.md").write_text("ignored", encoding="utf-8")
        out = d / "merged.xlsx"
        code, err = run(d, "-o", out)
        self.assertEqual(code, 0)
        self.assertIn("old.xls", err)
        code2, err2 = run(d, "-o", out)                 # exists, no --force
        self.assertEqual(code2, 2)
        code3, _ = run(d, "-o", out, "--force")         # output itself is not re-read
        self.assertEqual(code3, 0)
        data, _ = rows(out)
        self.assertEqual(len(data), 2)

    def test_no_readable_input(self):
        code, _ = run(self.tmp / "missing.csv", "-o", self.tmp / "x.xlsx")
        self.assertEqual(code, 1)

    def test_cp1252_csv(self):
        p = self.tmp / "eu.csv"
        p.write_bytes("Produit,Prix\nCafé crème,3\n".encode("cp1252"))
        out = self.tmp / "e.xlsx"
        self.assertEqual(run(p, "-o", out)[0], 0)
        self.assertEqual(rows(out)[0][1][1], "Café crème")


if __name__ == "__main__":
    unittest.main()
