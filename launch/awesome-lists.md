# awesome-list submissions

Checked with `gh api` on 2026-12-14. One entry per PR. Submit **after** the repo is public.

## 1. sancarn/awesome-excel — section "External Tools"  (best fit)

- Repo: https://github.com/sancarn/awesome-excel (27★, last push 2026-12-03)
- Rules read: `CONTRIBUTION.md`, `CURATION.md`. Key points:
  - "External tools that meaningfully improve working with Excel files or moving data into and out of Excel" belong here.
  - Reviewers ask "What makes it exceptional, and why would an Excel user choose it?" Explain the advantage over native features / existing entries, not a feature list.
  - Formula-learning courses go elsewhere (not us).
  - Paid content needs the `o_paid` badge. The tools are free; the page shows optional paid add-ons, so disclose it in the PR text. (Adding the badge is the maintainer's call; offer it.)
- Existing precedent in that section: `ExcelTool.io` ("Free online tools … Most tools run in the browser"). Our difference must be stated: **nothing is uploaded at all**, plus an MIT CLI.

**Line to add** (append to the end of "## External Tools", matching the `- [Name](url) - Description.` style):

```markdown
- [ShelfRadar Merge Excel & PDF to Excel](https://getshelfradar.com/merge-excel/) - Free browser tools that merge many xlsx/xls/csv files into one workbook (columns matched by header, optional source column and de-dupe) and rebuild tables from text PDFs. Files are processed locally in the page and never uploaded; the merge logic is also an [MIT Python CLI](https://github.com/IvoryRSYC/shelfradar-tools).
```

**PR title**: `Add ShelfRadar Merge Excel / PDF to Excel to External Tools`

**PR body**:
```
Why an Excel user would choose it: merging many exports into one sheet and
pulling tables out of PDFs are common chores, and most online tools for this
upload the file to a server. These tools run entirely in the browser
(SheetJS + PDF.js served from the same origin), so bank statements and order
exports never leave the machine; the page keeps working offline once loaded.

Compared with Power Query's folder import, it needs no setup and handles
mismatched headers across files (columns matched by name, a Source column
records where each row came from). The PDF converter groups text by position
and drops repeated page headers/footers; it does not OCR scans and says so.

Disclosure: I made it. The tools are free with no sign-up; the pages also
mention optional paid services. Happy to add the o_paid badge if you prefer.
```

## 2. NajiElKotob/Awesome-Excel — section "Misc" (secondary)

- Repo: https://github.com/NajiElKotob/Awesome-Excel (98★, last push 2026-11-03). No CONTRIBUTING file; list uses `* [Name](url) - text` style.
- Lower fit (mostly learning links). Submit only if #1 is merged or after a week with no response.

```markdown
* [Merge Excel & CSV files in the browser](https://getshelfradar.com/merge-excel/) - Free; combines many workbooks/CSVs into one, files never uploaded. CLI version: [shelfradar-tools](https://github.com/IvoryRSYC/shelfradar-tools)
```

## Not submitting (checked, rejected)

- julionc/awesome-shopify (1.3k★): `contributing.md` says entries must be "specifically for Shopify's Development Resources". A merchant-side spreadsheet tool does not fit → would be closed.
- d2s/awesome-spreadsheet: last push 2020 (inactive).
