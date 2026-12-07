---
layout: tech
lang: en
title: "Engineering — How CaptureOCR Is Built"
description: "Five engineering deep dives into CaptureOCR: the local-first architecture, PP-OCRv6 on ONNX Runtime, multi-region capture and DPI, row-signature scroll stitching, and the export / session format."
author: nannan2008
tags: ["engineering", "architecture", "onnx", "windows"]
permalink: /tech/
canonical_url: https://captureocr.pages.dev/tech/
alt_url: /zh/tech/
image: /assets/og-cover.png
nav_section: tech
---

# Engineering deep dives

Most OCR tool pages describe what a button does. This series describes what happens behind it: the process layout, the numbers that decided each design, and the places where the approach breaks. It is written for developers evaluating the technique, and for anyone who wants to know whether a local OCR pipeline can be trusted with their screenshots.

Five parts, roughly 20 minutes each, all of them about the same Windows application.

---

## The series

### 1. [Architecture: building a local-first Windows OCR app](/tech/architecture-local-first-ocr-app/)

The shape of the thing: a PySide6 shell, a single OCR worker thread, a two-tier model strategy, tiled recognition for tall images, and what each of those choices costs in latency and memory. Includes the measured numbers rather than the intended ones.

### 2. [Integrating PP-OCRv6 with ONNX Runtime](/tech/pp-ocrv6-onnx-runtime-integration/)

Where the time actually goes. Session options, the detection setting that moved latency more than any model tuning (`limit_type=max`), how the tiny and small models are loaded and evicted, and the pitfalls that cost the most hours.

### 3. [Multi-region capture and DPI handling](/tech/multi-region-capture-dpi-windows/)

Why coordinates drift on a 125% display: logical versus physical pixels, the selection-to-capture pipeline, selections that span two monitors with different scaling, stable region identity, and a window-frame offset bug worth knowing about before you ship.

### 4. [Scrolling capture: row-signature stitching](/tech/scrolling-capture-row-signature-stitching/)

Why `cv2.matchTemplate` is the wrong tool when neither frame contains the other. A 1D row signature, mean-absolute-error shift search, why 32 column buckets is the number that stops periodic text from aliasing, sticky-header tolerance, and the caps that keep a 999-frame capture from eating memory.

### 5. [Export system: Markdown, CSV and the `.snipx` package](/tech/export-system-markdown-csv-session-package/)

Output that survives the next tool. The session data model, what each export format preserves and loses, the round-trip package, and why a table comes back as lines with coordinates instead of a reconstructed grid.

---

## What is deliberately not here

- **No table reconstruction.** Cell merging and column inference need layout analysis; the current pipeline is line-level and predictable. Part 5 explains the trade-off.
- **No cloud path.** There is no server component to describe. Recognition runs on the device, and the only network call is the one-time download of the larger model.
- **No benchmark leaderboard.** The performance figures are from this application's own measurements on specific hardware, not a comparative study of OCR engines.

---

## Where to go next

- The [blog](/blog/) covers the user-facing side: workflows, comparisons, and the limits you hit in daily use.
- The [pricing page](/pricing/) has the licence terms, and the [Microsoft Store listing](https://apps.microsoft.com/detail/9pbp8vbg4rj1?hl=en-US&gl=US) has the current price for your region.
- Bugs and questions belong in the [issue tracker](https://github.com/lijiannan1241/CaptureOCR/issues).
