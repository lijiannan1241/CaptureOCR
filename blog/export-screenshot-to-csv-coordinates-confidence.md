---
layout: default
title: "Confidence Scores in OCR CSV: Set Thresholds and Review Smart"
description: "How to turn the confidence column into a quality gate: choose a threshold by field type, build a review queue, re-capture instead of correcting, and keep an audit trail."
date: 2026-10-28
author: nannan2008
tags: [ocr-confidence, quality-gate, csv-export, review-workflow, windows]
canonical_url: https://captureocr.pages.dev/blog/export-screenshot-to-csv-coordinates-confidence
image: /assets/img/blog/export-screenshot-to-csv-coordinates-confidence.png
---

# Confidence Scores in OCR CSV: Set Thresholds and Review Smart

Every row in a CaptureOCR CSV carries a number between 0.0000 and 1.0000. It is easy to ignore, and easy to over-trust. Used properly, it is a triage tool: it tells you which lines deserve human attention before the data goes anywhere else. This guide is about setting thresholds and running the review, not about the CSV format itself.

## What the number is — and is not

Confidence is the engine's estimate that the recognized line is correct. It is not a percentage chance that the whole row is usable, and it is not comparable across different model tiers. A 0.93 in fast mode is not the same evidence as 0.93 in accurate mode. The CSV includes a `mode` column and a `model_hash` column for exactly this reason.

Treat confidence as a ranking signal. Sort ascending and the rows most likely to be wrong come first.

## Choose a threshold by field type

| Field | Suggested floor | Why |
|---|---|---|
| Free-form prose | 0.88 | a wrong word is annoying, not costly |
| Product names, addresses | 0.92 | fuzzy matching can still recover them |
| Error codes, SKUs, invoice numbers | 0.97 | one character changes the meaning |
| Dates and amounts | 0.97 | feeds arithmetic or compliance |
| Stack traces | 0.94 | frames can be checked against source |

A single global threshold of 0.90 is a reasonable start, but it is too loose for identifiers and too strict for prose. If you export several region types in one session, add a column that names the region and apply a different floor to each.

## Build the review queue

1. Import the CSV into Excel or a spreadsheet of your choice.
2. Add a computed column: `needs_review = confidence < floor_for_this_region`.
3. Filter to true and sort by confidence ascending.
4. Open the source image for each flagged row, compare, and mark accepted or corrected.
5. Export the reviewed file separately so the raw capture stays untouched.

Keep the raw export. If a corrected value is later disputed, the original confidence and the model hash show what the engine produced before a human touched it.

## Correct or re-capture?

A low score is a symptom, not a diagnosis. Decide by looking at the image:

| What you see | Action |
|---|---|
| Text is clear, engine misread a character | correct the cell |
| Text is blurred, rotated or partially cut off | re-capture that region |
| Region includes unrelated chrome | redraw the region |
| Line wraps across two rows | re-capture with a wider box |
| Sticky header or overlapping text | re-capture with scrolling settings adjusted |

Re-capturing one region costs seconds. Correcting twenty lines of blurred text costs minutes and leaves no record of what the pixels actually said.

## Characters that deserve an extra look

| Printed | Misread as | Consequence |
|---|---|---|
| 0 | O | invalid hex code |
| 1 / l / I | each other | wrong module name |
| 8 | B | wrong build number |
| rn | m | wrong word in a message |
| , and . | swapped | wrong decimal amount |

These are exactly the cases where the engine tends to drop below the threshold, so a confidence filter catches most of them without reading every row.

## Measure whether your threshold works

Take a batch of fifty rows and read all of them once, ignoring confidence. Count how many were actually wrong. Then count how many of those were below your threshold. If the threshold caught nine out of ten, it is doing its job. If it flags half the batch, raise the floor only for the region types that are genuinely reliable; do not loosen it globally.

Record the result with the `model_hash`. When you switch models or update the app, repeat the check. A model change can move the whole distribution and make a previously good threshold meaningless.

## An audit trail that survives questions

A reviewed export should be able to answer three questions: what did the image say, what did the engine read, and who changed it. Keep four columns in the final file:

- original `text` and `confidence` from the capture
- corrected `text`
- reviewer initials and date
- `model_hash` and `mode`

CaptureOCR supplies the first and last groups; the review step adds the middle two. That is enough to satisfy most internal QA processes without a separate system.

## Get the workflow

1. Install CaptureOCR from the Microsoft Store — $11.99 one-time.
2. Run accurate mode for codes, amounts and dates.
3. Export CSV, sort by confidence ascending, review only the flagged rows.
4. Keep the raw export next to the reviewed one.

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
