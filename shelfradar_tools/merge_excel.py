#!/usr/bin/env python3
"""
merge_excel — merge many .xlsx / .xlsm / .csv / .tsv files into one Excel workbook.

Runs 100% locally. Nothing is uploaded anywhere.
Browser version (no install): https://getshelfradar.com/merge-excel/

Examples
  shelfradar-merge *.csv -o merged.xlsx
  shelfradar-merge ./exports --recursive --dedupe
  shelfradar-merge jan.xlsx feb.xlsx --mode sheets -o by-month.xlsx
  python -m shelfradar_tools.merge_excel ./exports
"""
import argparse
import csv
import io
import re
import sys
from pathlib import Path

__all__ = ["read_tables", "merge_stack", "merge_sheets", "main"]

TEXT_EXT = {".csv", ".tsv", ".txt"}
BOOK_EXT = {".xlsx", ".xlsm"}
SUPPORTED = TEXT_EXT | BOOK_EXT
WEB_URL = "https://getshelfradar.com/merge-excel/"
_NUM = re.compile(r"^-?(?:0|[1-9]\d*)(?:\.\d+)?$")


class MergeError(Exception):
    """A user-facing problem with one input file."""


# ---------------------------------------------------------------- reading
def _decode(raw, encoding=None):
    if encoding:
        return raw.decode(encoding)
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1")  # never fails


def _cell(v, typed):
    """CSV cells: '12' -> 12, '3.5' -> 3.5. Leading-zero codes like '00123' stay text."""
    if not typed or v == "":
        return v
    if _NUM.match(v):
        return float(v) if "." in v else int(v)
    return v


def read_text_table(path, encoding=None, typed=True):
    text = _decode(Path(path).read_bytes(), encoding)
    if Path(path).suffix.lower() == ".tsv":
        delim = "\t"
    else:
        try:
            delim = csv.Sniffer().sniff(text[:20000], delimiters=",;\t|").delimiter
        except csv.Error:
            delim = ","
    rows = [[_cell(c, typed) for c in r] for r in csv.reader(io.StringIO(text), delimiter=delim)]
    return [(None, rows)]


def read_book(path):
    try:
        from openpyxl import load_workbook
    except ImportError:  # pragma: no cover
        raise MergeError("openpyxl is required for .xlsx files: pip install openpyxl")
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        out = []
        for ws in wb.worksheets:
            rows = [["" if v is None else v for v in r] for r in ws.iter_rows(values_only=True)]
            out.append((ws.title, rows))
        return out
    finally:
        wb.close()


def read_tables(path, encoding=None, typed=True):
    """Return [(sheet_name_or_None, rows)] for one file."""
    ext = Path(path).suffix.lower()
    if ext == ".xls":
        raise MergeError("legacy .xls is not supported by the CLI; save it as .xlsx, "
                         "or use the browser tool (reads .xls): " + WEB_URL)
    if ext not in SUPPORTED:
        raise MergeError("unsupported file type %r" % ext)
    try:
        return read_text_table(path, encoding, typed) if ext in TEXT_EXT else read_book(path)
    except MergeError:
        raise
    except Exception as ex:  # corrupt / password-protected / not a spreadsheet
        raise MergeError("could not read (%s: %s)" % (type(ex).__name__, ex))


# ---------------------------------------------------------------- merging
def _blank(row):
    return all(v is None or v == "" for v in row)


def _sig(row):
    return repr(tuple(row))


def merge_stack(tables, add_source=True, dedupe=False, skip_blank=True):
    """Stack every table into one sheet; columns matched by header text (case-insensitive).

    tables: [(source_label, rows)] where rows[0] is the header row.
    Returns (aoa, stats) — aoa[0] is the merged header.
    """
    headers, idx, merged, seen = [], {}, [], set()
    stats = {"rows": 0, "duplicates": 0, "tables": 0}
    for label, rows in tables:
        if not rows:
            continue
        stats["tables"] += 1
        head = [str(h).strip() or "Column %d" % (i + 1) for i, h in enumerate(rows[0])]
        colmap = []
        for h in head:
            key = h.lower()
            if key not in idx:
                idx[key] = len(headers)
                headers.append(h)
            colmap.append(idx[key])
        for r in rows[1:]:
            if skip_blank and _blank(r):
                continue
            row = {}
            for c, v in enumerate(r[:len(colmap)]):
                # Two source columns with the same header: keep the first non-empty value.
                if colmap[c] not in row or row[colmap[c]] in ("", None):
                    row[colmap[c]] = v
            if dedupe:
                s = _sig([row.get(i, "") for i in range(len(headers))])
                if s in seen:
                    stats["duplicates"] += 1
                    continue
                seen.add(s)
            merged.append((label, row))
    width = len(headers)
    aoa = [(["Source"] if add_source else []) + headers]
    for label, row in merged:
        line = [row.get(i, "") for i in range(width)]
        aoa.append(([label] if add_source else []) + line)
    stats["rows"] = len(merged)
    return aoa, stats


def merge_sheets(tables, add_source=True, dedupe=False, skip_blank=True):
    """One output sheet per input table. Returns ([(label, aoa)], stats)."""
    out, stats = [], {"rows": 0, "duplicates": 0, "tables": 0}
    for label, rows in tables:
        stats["tables"] += 1
        body = rows[1:] if rows else []
        if skip_blank:
            body = [r for r in body if not _blank(r)]
        if dedupe:
            seen, kept = set(), []
            for r in body:
                s = _sig(r)
                if s in seen:
                    stats["duplicates"] += 1
                    continue
                seen.add(s)
                kept.append(r)
            body = kept
        aoa = ([rows[0]] if rows else []) + body
        if add_source and aoa:
            aoa = [["Source"] + list(aoa[0])] + [[label] + list(r) for r in aoa[1:]]
        stats["rows"] += len(body)
        out.append((label, aoa))
    return out, stats


# ---------------------------------------------------------------- writing
def _safe_sheet(name, used):
    base = re.sub(r"[\\/?*\[\]:]", "_", str(name))[:28] or "Sheet"
    n, k = base, 2
    while n.lower() in used:
        n = "%s_%d" % (base[:25], k)
        k += 1
    used.add(n.lower())
    return n


def _style_sheet(ws, aoa):
    from openpyxl.styles import Font
    from openpyxl.utils import get_column_letter
    if not aoa or not aoa[0]:
        return
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:%s%d" % (get_column_letter(len(aoa[0])), max(1, len(aoa)))
    for i in range(len(aoa[0])):
        w = max(len(str(r[i])) if i < len(r) and r[i] is not None else 0 for r in aoa[:200])
        ws.column_dimensions[get_column_letter(i + 1)].width = min(50, max(10, w + 2))


def write_book(sheets, out_path):
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    used = set()
    for name, aoa in sheets:
        ws = wb.create_sheet(_safe_sheet(name, used))
        for r in aoa:
            ws.append(list(r))
        _style_sheet(ws, aoa)
    if not wb.worksheets:
        wb.create_sheet("Merged")
    wb.save(out_path)


# ---------------------------------------------------------------- CLI
def collect_inputs(items, recursive=False, exclude=None):
    files, missing = [], []
    for it in items:
        p = Path(it).expanduser()
        if p.is_dir():
            pattern = "**/*" if recursive else "*"
            files += sorted(q for q in p.glob(pattern)
                            if q.is_file() and q.suffix.lower() in SUPPORTED | {".xls"}
                            and not q.name.startswith(("~$", ".")))
        elif p.is_file():
            files.append(p)
        else:
            missing.append(str(p))
    ex = exclude.resolve() if exclude else None
    seen, uniq = set(), []
    for f in files:
        r = f.resolve()
        if r != ex and r not in seen:
            seen.add(r)
            uniq.append(f)
    return uniq, missing


def build_parser():
    ap = argparse.ArgumentParser(
        prog="shelfradar-merge",
        description="Merge many Excel/CSV files into one .xlsx, locally. "
                    "No install needed in the browser: " + WEB_URL)
    ap.add_argument("inputs", nargs="+", help="files and/or folders (.xlsx .xlsm .csv .tsv .txt)")
    ap.add_argument("-o", "--output", default="merged.xlsx", help="output workbook (default: merged.xlsx)")
    ap.add_argument("--mode", choices=["stack", "sheets"], default="stack",
                    help="stack = one sheet, columns matched by header (default); sheets = one tab per input")
    ap.add_argument("-r", "--recursive", action="store_true", help="also read files in sub-folders")
    ap.add_argument("--no-source", action="store_true", help="do not add the Source column")
    ap.add_argument("--dedupe", action="store_true", help="remove exact duplicate rows")
    ap.add_argument("--keep-blank", action="store_true", help="keep completely empty rows")
    ap.add_argument("--encoding", help="CSV text encoding (default: try utf-8, then cp1252)")
    ap.add_argument("--raw-text", action="store_true", help="keep CSV numbers as text")
    ap.add_argument("-f", "--force", action="store_true", help="overwrite the output file if it exists")
    ap.add_argument("-q", "--quiet", action="store_true")
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    out = Path(a.output).expanduser()
    if out.suffix.lower() != ".xlsx":
        print("error: output must end with .xlsx", file=sys.stderr)
        return 2
    files, missing = collect_inputs(a.inputs, a.recursive, exclude=out)
    for m in missing:
        print("warning: not found: %s" % m, file=sys.stderr)
    if out.exists() and not a.force:
        print("error: %s already exists (use --force to overwrite)" % out, file=sys.stderr)
        return 2
    tables, failed = [], 0
    for f in files:
        try:
            parts = read_tables(f, a.encoding, typed=not a.raw_text)
        except MergeError as ex:
            failed += 1
            print("skip %s: %s" % (f.name, ex), file=sys.stderr)
            continue
        multi = len(parts) > 1
        for sheet, rows in parts:
            label = "%s / %s" % (f.name, sheet) if multi else f.name
            tables.append((label, rows))
    if not tables:
        print("error: no readable spreadsheet files", file=sys.stderr)
        return 1
    kw = dict(add_source=not a.no_source, dedupe=a.dedupe, skip_blank=not a.keep_blank)
    if a.mode == "stack":
        aoa, st = merge_stack(tables, **kw)
        write_book([("Merged", aoa)], out)
    else:
        sheets, st = merge_sheets(tables, **kw)
        write_book([(re.sub(r"\.[^.]+$", "", lbl.split(" / ")[0]) +
                     ("-" + lbl.split(" / ", 1)[1] if " / " in lbl else ""), aoa) for lbl, aoa in sheets], out)
    if not a.quiet:
        print("Merged %d table(s) from %d file(s) -> %d rows in %s%s%s. Nothing was uploaded." % (
            st["tables"], len(files) - failed, st["rows"], out,
            " (%d duplicate rows removed)" % st["duplicates"] if st["duplicates"] else "",
            ", %d file(s) skipped" % failed if failed else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
