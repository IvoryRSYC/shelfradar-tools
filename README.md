# shelfradar-tools

> **No install? Run 100% offline in your browser -> https://getshelfradar.com/merge-excel/ & https://getshelfradar.com/pdf-to-excel/**
> Same merge logic, runs in the page, your files are never uploaded.

```bash
pip install git+https://github.com/IvoryRSYC/shelfradar-tools
```

Merge many Excel and CSV exports into one `.xlsx` from the command line. Everything runs on your machine. No account, no API key, no network calls.

Built for people who get the same exports every day — Shopify orders, marketplace reports, supplier price lists — and are tired of copy-pasting them into one sheet.

## Usage

```bash
# Stack every file into one sheet. Columns are matched by header name.
shelfradar-merge orders-*.csv -o merged.xlsx

# A whole folder (and sub-folders), without exact duplicate rows
shelfradar-merge ./exports --recursive --dedupe

# Keep each file / sheet as its own tab instead
shelfradar-merge jan.xlsx feb.xlsx --mode sheets -o by-month.xlsx

# Without installing the command
python -m shelfradar_tools.merge_excel ./exports
```

Try it on the bundled samples:

```bash
shelfradar-merge examples/ -o merged.xlsx
# Merged 2 table(s) from 2 file(s) -> 4 rows in merged.xlsx. Nothing was uploaded.
```

## What it does

| | |
|---|---|
| Inputs | `.xlsx` `.xlsm` `.csv` `.tsv` `.txt`, files or folders. Every sheet in a workbook is included. |
| Header matching | `SKU`, `sku` and ` Sku ` land in the same column. A column only some files have is kept; other rows stay blank. |
| Source column | Each row records the file (and sheet) it came from. Turn off with `--no-source`. |
| CSV handling | Delimiter auto-detected (`,` `;` tab `|`). UTF-8 or Windows-1252. Codes with leading zeros (`00123`) stay text. |
| Output | Bold header, frozen first row, filter, sensible column widths. |
| Safety | Never overwrites an existing file unless you pass `--force`; the output file is never read back as an input. |

### Options

```
-o, --output FILE     output workbook (default: merged.xlsx)
--mode stack|sheets   one combined sheet (default) or one tab per input
-r, --recursive       include sub-folders
--no-source           do not add the Source column
--dedupe              remove exact duplicate rows
--keep-blank          keep completely empty rows
--encoding ENC        force a CSV encoding
--raw-text            keep CSV numbers as text
-f, --force           overwrite the output file
```

### Limits

- Formulas are read as their last calculated value; cell styling is not copied.
- Legacy `.xls` is not read by the CLI (save as `.xlsx`, or use the [browser version](https://getshelfradar.com/merge-excel/), which reads `.xls` and `.ods`).
- Very large files are limited by your RAM (openpyxl loads rows into memory).

## Browser tools (same author, no install)

- [Merge Excel & CSV](https://getshelfradar.com/merge-excel/) — this tool, in the browser
- [PDF to Excel](https://getshelfradar.com/pdf-to-excel/) — rebuilds tables from text PDFs (statements, invoices)
- [Low-stock & price change checker](https://getshelfradar.com/stock-alert/) — flags sold-out / low rows red and compares two exports

All three run entirely in the page (SheetJS, PDF.js), and can be embedded on your own site with one `<iframe>` line.

## Development

```bash
git clone https://github.com/IvoryRSYC/shelfradar-tools && cd shelfradar-tools
pip install -e .
python -m unittest discover -s tests -v
```

Issues and pull requests are welcome.

## License

[MIT](LICENSE)
