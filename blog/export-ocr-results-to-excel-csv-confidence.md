---
layout: default
title: "Open OCR Results in Excel: CSV Import, Confidence Filters and Cleanup"
description: "A practical Excel workflow for CaptureOCR CSV exports: import with the right encoding, map the twelve columns, filter low-confidence rows, keep leading zeros, and build a review queue."
date: 2026-11-24
author: nannan2008
tags: [excel, csv-import, ocr-confidence, data-cleanup, windows]
canonical_url: https://captureocr.pages.dev/blog/export-ocr-results-to-excel-csv-confidence
image: /assets/img/blog/export-ocr-results-to-excel-csv-confidence.png
---

# Open OCR Results in Excel: CSV Import, Confidence Filters and Cleanup

A CSV export is only useful if it opens correctly. CaptureOCR writes a twelve-column file with UTF-8 BOM, but Excel still does things to it if you double-click the file: dates get reformatted, leading zeros disappear, and a comma inside a recognized sentence can split a row. This guide is the import workflow we use when the destination is a spreadsheet rather than a script.

## The twelve columns you will get

```
session_id,index,x,y,w,h,line_index,confidence,text,mode,elapsed_ms,model_hash
```

| Column | Meaning |
|---|---|
| session_id | one capture session; shared by all its regions |
| index | region number, starting at 1 |
| x, y, w, h | region box in physical pixels |
| line_index | line inside the region, 0-based |
| confidence | 0.0000 to 1.0000, four decimals |
| text | recognized line |
| mode | `fast` or `accurate` |
| elapsed_ms | recognition time for that region |
| model_hash | hash of the model files, for reproducibility |

One row is one line of text, not one region. Ten regions with three lines each produce thirty rows — useful for filtering, surprising the first time you see it.

## Import, do not double-click

1. In Excel choose **Data → From Text/CSV**.
2. Select the export. Excel detects UTF-8 with BOM and shows a preview; leave the delimiter as comma.
3. Click **Transform Data** instead of Load if the file will be reused. Power Query remembers the steps.
4. In Power Query, set `session_id`, `index`, `line_index`, `x`, `y`, `w`, `h` and `elapsed_ms` to whole number; `confidence` to decimal; everything else to text.

Setting `text` and `session_id` to text matters. An invoice number like `0012345` becomes `12345` if Excel guesses numeric, and a UUID that looks like a date can be rewritten outright.

The UTF-8 BOM is there so Chinese and Japanese text renders without a mojibake step. If you re-save the file from a text editor, make sure it stays UTF-8 with BOM.

## Build a confidence review queue

Confidence is a triage signal, not a grade. A practical set of rules:

| Confidence | Action |
|---|---|
| 0.99–1.00 | accept |
| 0.95–0.98 | accept, spot-check critical fields |
| 0.90–0.94 | review if the field feeds a number or an ID |
| 0.80–0.89 | always review |
| below 0.80 | re-capture rather than correct |

In Power Query, add a custom column:

```
= if [confidence] < 0.9 then "REVIEW" else "OK"
```

Filter to `REVIEW`, then work only those rows against the original image. The `x, y, w, h` columns tell you where each line sat on screen, so you can find it quickly instead of rescanning the whole capture.

For a spreadsheet-only version, use conditional formatting on the `confidence` column: red below 0.80, amber 0.80–0.94, green above. Sort ascending and the doubtful rows rise to the top.

## Cleanup steps that save time later

- **Trim whitespace.** Recognized lines can carry a trailing space. Apply `Text.Trim` to `text`.
- **Split key-value lines.** If your regions contain `Vendor: Acme Corp`, add a column with `Text.BeforeDelimiter([text], ":")` and another with the part after.
- **Keep the source image name.** Add it as a column before export if you are tracking multiple files in one session.
- **Do not sort by `text`.** Sort by `session_id`, then `index`, then `line_index` to preserve reading order.
- **Freeze the header row.** Twelve columns scroll out of view quickly.

## A small example

After importing a two-region capture you get six rows. Five are above 0.99. One line — `Date: 2024-03-l5` — scores 0.87: the engine read a lowercase l where the image shows a 1. You filter to `REVIEW`, correct that cell, and mark the row accepted. The `model_hash` column records which model produced the rest, so if you later change models you can tell which rows came from which version.

## When Excel is the wrong destination

Use the CSV directly in Python or Power Automate when you need to join rows across sessions, deduplicate by `session_id`, or push results into a database. Excel is good at reviewing dozens of rows; it is poor at reconciling thousands. CaptureOCR gives you the same file either way.

## Get the workflow

1. Install CaptureOCR from the Microsoft Store — $11.99 one-time.
2. Capture regions, run batch OCR, export CSV.
3. Import with Data → From Text/CSV and set column types before Load.
4. Filter `confidence < 0.9` and review only what matters.

---

<a href="https://apps.microsoft.com/detail/9pbp8vbg4rj1?hl=zh-CN&gl=CN" target="_blank" rel="noopener" aria-label="Get CaptureOCR from the Microsoft Store">
  <img src="/assets/ms-store-badge-en.png" alt="Get CaptureOCR from Microsoft Store" width="200" style="height:auto; border:0;">
</a>

---

**Related reads:**
- [How to Convert Screenshot to Markdown Table on Windows](/blog/convert-screenshot-to-markdown-table-windows)
- [Batch OCR Multiple Regions Single Session Windows](/blog/batch-ocr-multiple-regions-single-session-windows)
- [PP-OCRv6 vs Windows Snipping Tool OCR Comparison](/blog/pp-ocrv6-vs-windows-snipping-tool-ocr-comparison)

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
