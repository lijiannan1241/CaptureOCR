---
layout: default
title: "Support — CaptureOCR"
description: "Get help with CaptureOCR: common questions, troubleshooting guides for OCR accuracy, hotkeys and exports, and how to report a bug. The app runs fully offline."
image: "/assets/og-cover.png"
permalink: /support/
canonical_url: https://captureocr.pages.dev/support/
alt_url: /zh/support/
---

# Support

CaptureOCR runs entirely on your device. This page collects the fastest answers before you need to contact anyone. If something here does not solve your problem, open a [GitHub issue](https://github.com/lijiannan1241/CaptureOCR/issues) with the details listed under [Report a problem](#report-a-problem) below.

**Store purchases and refunds** are handled by Microsoft. For an order, payment or refund question, use the [Microsoft Store support page](https://support.microsoft.com/) rather than GitHub.

## FAQ quick links

New here? Jump straight to the answer:

| Question | Jump to |
| --- | --- |
| Does it work offline? | [Internet connection](#does-captureocr-need-an-internet-connection) |
| Which languages are supported? | [Languages](#which-languages-does-it-recognise) |
| What can I export? | [Export formats](#what-does-it-export) |
| Long pages or many regions? | [Long capture and batch](#can-i-capture-a-long-page-or-several-regions-at-once) |
| Windows version and price? | [Requirements and licence](#which-windows-versions-are-supported) |
| Where are my captures stored? | [Data storage](#where-are-my-captures-stored) |

**Fixing a problem?**

- [OCR reads the wrong characters](#ocr-reads-the-wrong-characters)
- [Hotkey does not fire](#the-hotkey-does-not-fire)
- [Excel opens the CSV with broken text](#excel-opens-the-csv-with-broken-text-or-lost-zeros)
- [Poor recognition on high-DPI displays](#recognition-is-poor-on-a-high-dpi-or-multi-monitor-setup)
- [A long screenshot stops partway](#a-long-screenshot-stops-partway)
- [Hand a capture to a colleague](#i-need-to-hand-a-capture-to-a-colleague)

## Start here

| I want to… | Go to |
| --- | --- |
| Browse all guides | [Blog](/blog/) |
| Read technical deep dives | [Engineering notes](/tech/) |
| Check pricing and licence terms | [Pricing](/pricing/) |
| Read how your data is handled | [Privacy policy](/privacy/) |
| Ask a question or report a bug | [GitHub Issues](https://github.com/lijiannan1241/CaptureOCR/issues) |

## Frequently asked questions

### Does CaptureOCR need an internet connection?
No. Recognition uses a bundled PP-OCRv6 model and runs locally. The app works with the network disabled. Only the optional large-model download needs a connection, and no image data is sent with that request.

### Which languages does it recognise?
Chinese (Simplified and Traditional), English and mixed Chinese–English text in the same capture. For mixed text, use accurate mode.

### What does it export?
Markdown tables, CSV and plain text. The CSV has twelve columns including region coordinates, line index, confidence score, OCR mode and a model hash — see [Every CSV column explained](/blog/export-screenshot-ocr-to-csv-coordinates).

### Can I capture a long page or several regions at once?
Yes. Scrolling capture stitches long content locally; multi-region capture lets you select many boxes in one pass and recognise them together. See [Scrolling capture, no cloud](/blog/scrolling-screenshot-windows-no-cloud-ocr) and [Batch OCR in one session](/blog/batch-ocr-multiple-regions-single-session-windows).

### Which Windows versions are supported?
Windows 10 and 11, x64.

### Is it a subscription?
No. CaptureOCR is a one-time purchase through the Microsoft Store — $11.99 once, no subscription.

### Where are my captures stored?
Only where you save them. The app does not upload or retain your images or recognised text. See the [privacy policy](/privacy/) for the full statement.

## Troubleshooting by symptom

### OCR reads the wrong characters

Codes, IDs and mixed CJK–Latin strings are the usual cases.

- Use **accurate mode** for codes, amounts, dates and identifiers.
- Select the code and the surrounding prose as **separate regions**, so button labels and punctuation do not attach to the value.
- Check rows below 0.90 confidence first — see [Confidence thresholds](/blog/export-screenshot-to-csv-coordinates-confidence).
- For `0 / O`, `1 / l / I`, `8 / B` and `rn / m`, compare against the source image before searching.
- For code and log screenshots, see [which characters break OCR](/blog/screenshot-code-to-text).

### The hotkey does not fire

`Ctrl+Shift+X` is the default. Another app may own it — an IDE, a screenshot utility or a keyboard driver.

1. Change the hotkey in CaptureOCR settings to a free combination.
2. Check that no other tool has the same global shortcut.
3. If you run as administrator in one app only, make sure CaptureOCR has the same privilege level.

### Excel opens the CSV with broken text or lost zeros

Do not double-click the file. Use **Data → From Text/CSV**, confirm UTF-8, and set `text`, `session_id` and the numeric-looking identifier columns to **text** before loading. The full workflow is in [Open OCR results in Excel](/blog/export-ocr-results-to-excel-csv-confidence).

### Recognition is poor on a high-DPI or multi-monitor setup

Windows may report logical pixels while the capture uses physical pixels. Capture the region directly in the app rather than supplying coordinates from another tool, and keep the DPI scaling consistent across monitors. See [Multi-monitor and DPI OCR](/blog/multi-monitor-dpi-ocr).

### A long screenshot stops partway

Scrolling capture has frame and canvas limits to keep memory bounded. Split very long pages into two passes, or export each pass as its own session. See [Long screenshots without uploading anything](/blog/scrolling-screenshot-windows-no-cloud-ocr).

### I need to hand a capture to a colleague

Save the session package (`.snipx`). It bundles the region images and the export so the other person sees exactly what you read. See [Hand off with a session package](/blog/session-package-snipx-handoff).

## Report a problem

Open a [GitHub issue](https://github.com/lijiannan1241/CaptureOCR/issues) and include:

1. **Windows version** and display scaling (for example, Windows 11 23H2 at 125%).
2. **CaptureOCR version** — available in Settings / About.
3. **Mode used** — fast or accurate.
4. **What you expected and what you got**, with the exact text if it is an OCR error.
5. **A minimal screenshot** that reproduces the issue. Please remove personal data first — public issues are visible to everyone.
6. The `model_hash` from the CSV, if the report concerns recognition quality.

If the screenshot contains confidential information, describe the layout in words instead of attaching it.

## Contact

- Bug reports and questions: [GitHub Issues](https://github.com/lijiannan1241/CaptureOCR/issues)
- Source and release notes: [github.com/lijiannan1241/CaptureOCR](https://github.com/lijiannan1241/CaptureOCR)
- Privacy questions: see the [privacy policy](/privacy/)

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
