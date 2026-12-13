# Show HN draft

Rules checked against https://news.ycombinator.com/showhn.html (fetched 2026-12-14):

| Rule (quoted / paraphrased) | This draft |
|---|---|
| "something you've made that other people can play with" | Browser tools work on the first click, no signup. OK |
| Off topic: "sign-up pages, newsletters, lists, landing pages" | Link goes straight to a working tool, not the pricing page. OK |
| "The project should be non-trivial. Don't post quickly-generated one-offs" | **Lead with PDF to Excel** (table rebuild from text positions, repeated-header removal, CJK cmaps, password PDFs), not the merge CLI alone. Merge CLI is a secondary mention. |
| "Explain how and why" | First comment explains the why (pasting exports by hand) and how (PDF.js text items -> x-position clustering). |
| "must be something you've worked on personally and which you're around to discuss" | Post only when you can answer comments for ~3 h. If asked how it was built, say honestly that AI assistance was used. |
| "Please don't ask friends to upvote or comment" | Do not share the HN link in DMs/Instagram asking for votes. |
| Title begins with "Show HN" | Yes |

Title limit on HN is 80 characters. Title below: 74.

---

**Title**

```
Show HN: PDF to Excel that runs entirely in the browser (no upload)
```

**URL**

```
https://getshelfradar.com/pdf-to-excel/
```

**Text** (leave the text box empty when a URL is given; post this as the first comment instead)

```
I run a tiny shop-monitoring side project, and the most common chore I kept
seeing was people pasting PDF statements and supplier price lists into Excel
by hand, or uploading them to converter sites they didn't fully trust.

This page does the conversion locally. PDF.js (served from the same origin)
returns text items with x/y positions; I group items into lines by y, then
cluster x-starts across the whole page to guess column boundaries, and write
the result with SheetJS. A few things I had to handle:

- Repeated letterheads / "Page 2 of 5" lines: rows in the top 4 / bottom 3
  lines of a page that repeat on >=60% of pages are dropped after the first
  copy. Rows with digits are never treated as repeats, so table data isn't lost.
- Amounts like 1,234.50, (12.00) and ₩12,000 become real numbers (optional).
- Korean/Japanese/Chinese PDFs: CMaps are bundled, so CJK text comes out as text.
- Scanned PDFs are NOT supported (no OCR). Pages with no text layer are listed
  in the status line so nothing disappears silently.

You can load the page, switch off Wi-Fi and it still works.

Two sibling tools use the same approach: merging many xlsx/csv files into one
(columns matched by header), and a low-stock/price-change checker for
inventory exports. The merge logic is also an MIT-licensed Python CLI:
https://github.com/IvoryRSYC/shelfradar-tools

Known weak spot: wrapped cells and merged headers can land in a neighbouring
column. I'd love sample PDFs (non-sensitive) where the column guess is wrong.
```

---

Posting notes
- Post from the personal HN account that will answer comments. Weekday, US morning (ET) is the usual practice [관행, not a rule].
- Before posting: confirm https://getshelfradar.com/pdf-to-excel/ returns 200 and the sample button works.
- Do not edit the title to add superlatives ("best", "fastest").
