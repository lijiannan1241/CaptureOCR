---
layout: default
title: "Fast vs Accurate OCR Mode: Tiny (6.6 MB) vs Small (30 MB)"
description: "The measured gap between the two tiers is 0.45 points of accuracy and 3× the latency. When that 0.45 is worth waiting for, how memory behaves, and why narrow strips used to be 8.9× slower."
date: 2026-12-07
author: nannan2008
tags: [pp-ocrv6, model-size, ocr-modes, performance]
canonical_url: https://captureocr.pages.dev/blog/fast-vs-accurate-ocr-mode
alt_url: /zh/blog/fast-vs-accurate-ocr-mode/
image: /assets/img/blog/fast-vs-accurate-ocr-mode.png
---

# Fast vs Accurate OCR Mode: Tiny (6.6 MB) vs Small (30 MB)

Settings has exactly one dropdown for this: "Default mode: Fast / Accurate". It looks like a preference. It is actually a choice between two models that differ 4.5× in size, 3× in latency, and 0.45 points in accuracy.

What follows is measured numbers and the reasoning behind them, not "whatever you prefer".

## Hard numbers for the two tiers

| Metric | Fast (tiny) | Accurate (small) |
|---|---|---|
| Model size | 6.61 MB, bundled in the installer | 29.79 MB, downloaded on first switch |
| Mean latency per region | ~79 ms | ~258 ms |
| P95 latency | ~144 ms | ~471 ms |
| Character accuracy (synthetic benchmark) | 99.24% | 99.69% |
| Load time | ~1.3 s | ~1.1 s |
| Works offline | Immediately after install | Permanently, after the one download |

0.45 points sounds negligible. Convert it: on a screen of 500 characters, Fast is wrong on about 3.8 characters and Accurate on about 1.6. A difference of two characters — irrelevant in prose, potentially a compile failure in code.

## Memory is more counter-intuitive than file size

The model file is 6.6 MB, but the loaded session costs far more. Measured: `onnxruntime` plus the inference library is about 24 MB on its own; the tiny session adds roughly 48.3 MB and small about 41.8 MB. A smaller file does not mean less memory — ONNX Runtime's graph and arena dominate.

Where the tiers really diverge is **idle unload**. Five seconds after you switch away, the session is released: small recovers 36.8 MB (88%), tiny only 4.1 MB (8%). So for resident memory, tiny is the stable one and small depends on the unload mechanism.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/fast-vs-accurate-ocr-mode.png" alt="CaptureOCR Settings, OCR tab: default mode dropdown, auto-recognize and auto-copy, idle unload, inference threads, max side length, and a model files table with download and import buttons" width="1045" height="715" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">The OCR tab manages both the default tier and the model files: tiny ships in the installer, small and medium can be downloaded or imported from a folder.</figcaption>
</figure>

## When Accurate is worth it

| Input characteristics | Tier | Why |
|---|---|---|
| Small print, thin strokes | Accurate | That 0.45 points concentrates here |
| Code, formulas, symbol-dense lines | Accurate | One wrong character is expensive |
| Rare CJK characters, traditional Chinese | Accurate | The small model is steadier on low-frequency glyphs |
| Long images (multiple tiles) | Accurate | Each tile can err; errors accumulate |
| Bulk scanning for gist | Fast | 79 ms gives near-real-time feel |
| On battery | Fast | 3× latency means 3× CPU time |

## A performance trap that is already fixed

Early builds inherited PaddleOCR's default detection parameter `limit_type=min`, which enlarges the short side of a narrow strip — a 740×92 line of text — to 736 pixels, so a 5920×736 image goes into the model. The result was slower *and* worse: 738.9 ms with 98.59% accuracy.

With `limit_type=max` (shrink only, never enlarge), the same image takes 85.2 ms at 99.86%. **8.9× faster and more accurate at once.** That pattern — both metrics degrading together — is the signature of a preprocessing bug, not a model problem.

## Why long images cannot simply be scaled down

Scale a 500×5550 page down to a 1600-pixel long edge and the width collapses to 144 pixels, blurring every small glyph. The correct approach is vertical tiling: 1600-pixel tiles with a 64-pixel overlap, then assign lines by their core band, deduplicate, and re-order. Tile count is internal; line order in the export stays continuous.

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/fast-vs-accurate-ocr-mode-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/fast-vs-accurate-ocr-mode.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): settings and main window together; changing the tier changes recognition behaviour.</figcaption>
</figure>

## How to switch

1. Settings → OCR → Default mode → Accurate.
2. The first switch downloads roughly 30 MB. Air-gapped machines can use Import from folder to load it offline.
3. Switch back to Fast when you do not need it; after 5 idle seconds the small session unloads and memory returns to tiny levels.
4. If only a few regions need precision, do not change the default — check confidence after recognition and re-recognize the low-scoring regions individually.

Related: [Screenshot code to text](/blog/screenshot-code-to-text), [multi-monitor and 125% scaling](/blog/multi-monitor-dpi-ocr).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Fast vs Accurate OCR Mode: Tiny (6.6 MB) vs Small (30 MB)","description":"The measured gap between the two tiers is 0.45 points of accuracy and 3× the latency. When that 0.45 is worth waiting for, how memory behaves, and why narrow strips used to be 8.9× slower.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/fast-vs-accurate-ocr-mode","mainEntityOfPage":"https://captureocr.pages.dev/blog/fast-vs-accurate-ocr-mode","image":"https://captureocr.pages.dev/assets/img/blog/fast-vs-accurate-ocr-mode.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Fast vs Accurate OCR Mode: Tiny (6.6 MB) vs Small (30 MB)","item":"https://captureocr.pages.dev/blog/fast-vs-accurate-ocr-mode"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
