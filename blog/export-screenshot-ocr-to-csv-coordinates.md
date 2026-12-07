---
layout: default
title: "Work With Bounding-Box Coordinates From Screenshot OCR"
description: "How to use the x, y, w and h values in a CaptureOCR CSV: physical versus logical pixels, cropping a region back out of the image, annotating datasets and checking layout drift."
date: 2026-11-17
author: nannan2008
tags: [bounding-box, coordinates, ocr-data, annotation, windows]
canonical_url: https://captureocr.pages.dev/blog/export-screenshot-ocr-to-csv-coordinates
image: /assets/img/blog/export-screenshot-ocr-to-csv-coordinates.png
---

# Work With Bounding-Box Coordinates From Screenshot OCR

Most guides treat OCR as a way to get text. This one is about the other half of the result: where each line was on the screen. CaptureOCR writes `x, y, w, h` for every region and a line number for every row. Those four numbers are enough to crop the original image, check a layout, or build a small annotation dataset without opening a drawing tool.

## What the four numbers mean

| Value | Meaning |
|---|---|
| x | left edge of the selected region, physical pixels |
| y | top edge of the selected region, physical pixels |
| w | width of the region, physical pixels |
| h | height of the region, physical pixels |

They describe the region you selected, not the bounding box of each individual line. `line_index` tells you which row inside that region produced the text. This is a deliberate choice: region boxes are stable and easy to verify, while per-character boxes change with font and anti-aliasing.

All values are in physical pixels. On a 125% scaled display, a window that reports 800 logical units wide occupies 1000 physical pixels. If you compare coordinates with a value from Windows Settings or a browser's developer tools, convert first or the numbers will not line up.

## Crop a region back out of the original image

The session package contains the original PNG alongside the CSV. With the box values you can recover exactly what was read:

```python
from PIL import Image
import csv

with open("capture.csv", encoding="utf-8-sig") as f:
    row = next(csv.DictReader(f))

box = (int(row["x"]), int(row["y"]),
       int(row["x"]) + int(row["w"]),
       int(row["y"]) + int(row["h"]))
Image.open("screen.png").crop(box).save("region_1.png")
```

Use the source image stored with the region, not a fresh full-screen screenshot. Coordinates are only valid for the image they were captured from; the next screenshot may have a different window position.

## Use coordinates for visual QA

When a row looks wrong, the box tells you where to look. A practical review loop:

1. Sort rows by `index`, then `line_index`.
2. For a doubtful row, open the matching region image and draw the box.
3. Compare the text with the pixels inside it.
4. Correct the cell, or re-capture that region only.

This is much faster than re-reading a full-page screenshot, and it gives you a defensible record: the number, the text and the pixels all refer to the same area.

## Build an annotation dataset

If you are collecting samples for a recognition or layout model, the export is already half a label file:

| CSV column | Dataset field |
|---|---|
| image file | `image_path` |
| x, y, w, h | `bbox` |
| text | `transcript` |
| confidence | `quality_hint` |
| mode | `engine_tier` |

Rows below 0.90 confidence are useful as hard examples rather than discard material. Keep `model_hash` in the dataset so you can see which engine version produced each label.

## Check for layout drift

Capture the same dialog or report every week and compare the boxes. If `x` or `y` moves while the text stays the same, the UI has shifted — a button was added, a font changed, a DPI setting was altered. A simple spreadsheet formula on the difference between this week's and last week's `x` is enough to catch it.

This also catches a subtler problem: if `w` grows while the text is unchanged, you may be selecting extra chrome such as a scrollbar. Tighten the region and re-export.

## Coordinate pitfalls

- **Multi-monitor setups.** Negative coordinates are possible when the primary monitor is not the leftmost. Do not clamp them to zero.
- **Sticky headers in scrolling capture.** They appear at several vertical positions. A row attributed to the wrong section is a layout problem, not an OCR problem.
- **Window movement during capture.** The box is recorded at selection time. If the window moves before recognition, crop from the captured image rather than a new screenshot.
- **Scaling changes.** A region captured at 100% and another at 150% are not comparable in physical pixels even if the window looks the same size.

## A concrete workflow

A support team captures an error dialog in three regions: code, message, stack trace. The CSV shows code at `(200,150,400,120)` and the stack at `(200,300,500,400)`. A frame reads as `0x00007FF` with 0.86 confidence. The reviewer opens region three, draws the box, sees the character is a zero, corrects it and keeps the row. The corrected CSV becomes both the ticket attachment and an annotation sample. Nothing was retyped from scratch.

## Get the coordinates

1. Install CaptureOCR from the Microsoft Store — $11.99 one-time.
2. Capture regions with `Ctrl+Shift+X`; export CSV.
3. Keep the original PNGs — the coordinates are only meaningful together with the image.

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
