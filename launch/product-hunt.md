# Product Hunt draft

Rules checked against https://help.producthunt.com/en/articles/479557-how-to-post-a-product (fetched 2026-12-14):
- Needs a **personal** account (company accounts can't post). New accounts need posting access first.
- No hunter needed; posting your own product is recommended.
- Save as a draft if not ready instead of scheduling.
- [관행, verify in the submit form] Tagline max 60 chars; keep description ≤260 chars so it fits either limit. Don't ask for upvotes anywhere (community guideline) — ask for feedback instead.

---

**Name** (≤40)
```
ShelfRadar Free Spreadsheet Tools
```

**Tagline** (49 chars)
```
Merge Excel & convert PDF to Excel, never uploaded
```

**Links**
- Website: `https://getshelfradar.com/merge-excel/?utm_source=producthunt&utm_medium=launch&utm_campaign=ph`
- Additional: `https://getshelfradar.com/pdf-to-excel/`, `https://getshelfradar.com/stock-alert/`, `https://github.com/IvoryRSYC/shelfradar-tools`

**Topics**: Productivity · Spreadsheets · Privacy · E-Commerce

**Pricing**: Free (paid add-ons exist: mark "Free options")

**Description** (242 chars)
```
Three browser tools for shop operators: merge many xlsx/csv files into one, turn text PDFs (statements, invoices) into Excel, and flag low-stock and price changes. Files are processed in your browser and never uploaded. No sign-up.
```

**Maker's first comment**
```
Hi PH, I built these after watching small store owners spend their mornings
copy-pasting the same exports into one sheet, or uploading bank PDFs to
converter sites they weren't sure about.

What's different: the work happens inside the page (SheetJS + PDF.js served
from our own domain). Load it, turn off Wi-Fi, and it still runs.

- Merge Excel: columns matched by header name, optional Source column and
  de-dupe. Also available as an MIT Python CLI on GitHub.
- PDF to Excel: rebuilds columns from text positions. Text PDFs only, no OCR
  yet, and it tells you which pages had no text.
- Low-stock checker: sold-out rows red, low rows amber, price changes vs.
  an older export.

Bloggers can embed any of them with one iframe line (button at the bottom
of each tool).

The thing I most want feedback on: PDFs where the column detection gets it
wrong. What export do you merge by hand every week?
```

**Gallery** (make before launch; 1270×760 recommended [관행])
1. Merge tool with two sample files dropped + preview table
2. PDF to Excel: sample invoice -> preview
3. Low-stock checker KPIs (red/amber)
4. "Wi-Fi off, still works" screenshot

Checks: no fabricated user counts or testimonials · one CTA (try the tool) · no upvote request.
