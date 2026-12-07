---
layout: default
title: "Multi-Monitor and 125% Scaling: Why Screenshot OCR Breaks"
description: "The same UI at 100% and 150% scaling yields coordinates 1.5× apart. Where logical pixels end and physical pixels begin, how to handle per-monitor scaling, and how to convert exported coordinates."
date: 2026-12-07
author: nannan2008
tags: [dpi-scaling, multi-monitor, coordinates, windows]
canonical_url: https://captureocr.pages.dev/blog/multi-monitor-dpi-ocr
alt_url: /zh/blog/multi-monitor-dpi-ocr/
image: /assets/img/blog/multi-monitor-dpi-ocr.png
---

# Multi-Monitor and 125% Scaling: Why Screenshot OCR Breaks

"The coordinates do not match on the same machine" almost always has one cause: **logical pixels are not physical pixels**. Set Windows display scaling to 125% and the UI lays out in logical pixels while the panel emits physical ones — a factor of 1.25 apart.

You never notice until you do something with the coordinates: align with an automation script, look a line up in the original image, or stitch captures from two screens together.

## Two coordinate systems, one boundary

| Coordinate system | Used by | At 125% scaling |
|---|---|---|
| Logical pixels (DIP) | Qt layout, window positions, mouse events | A 100×100 button is still 100×100 |
| Physical pixels | Screen capture, image files, pixel comparison | The same button is 125×125 |

Screen capture walks the physical path: the capture API reads the framebuffer, counted in physical pixels. So at 125% the image is larger than the UI "looks", and the glyphs are crisper — good for OCR, since the same glyphs get 25% more pixels.

The price is that coordinates change meaning. The exported `x, y, w, h` are physical pixels. Treat them as logical and compare against UI elements and you are off by 1.25×.

## Multiple monitors: scaling can differ per screen

A laptop panel at 150% plus an external monitor at 100% is an extremely common setup. In that world "pixel 300 on screen" is meaningless unless you say **which** screen's pixel 300.

That is why each region records a screen index and a scaling factor alongside its rectangle. The `session.json` inside a session package shows it directly:

```json
{
  "index": 1,
  "rect_phys": [120, 240, 800, 90],
  "screen_index": 1,
  "dpr": 1.5,
  "image_path": "img/001.png"
}
```

`rect_phys` is physical pixels; `screen_index` says it came from the second screen (zero-based); `dpr` is that screen's scaling factor. Divide `rect_phys` by `dpr` and you have logical coordinates for that screen.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/multi-monitor-dpi-ocr.png" alt="CaptureOCR text card header showing region number, confidence, timing, character count and a 1355×816 px physical size" width="1083" height="234" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">The <code>1355×816 px</code> in the card header is the physical size, not the logical one. At 125% scaling it is 1.25× the region you see on screen.</figcaption>
</figure>

## Three concrete consequences

1. **Coordinate conversion.** Before feeding exported coordinates to a UI automation tool, divide physical coordinates by `dpr`. Get the direction wrong and the error grows past 1.5×, so clicks miss.
2. **Cross-screen regions.** A region belongs to one screen. Drag across a screen boundary and you capture only the part on the primary screen; the other screen's content does not come along. Split it into two regions.
3. **Image stitching.** When two screens scale differently, the same text occupies different physical pixel counts on each, so a stitched image shows inconsistent text size. That is physics, not a tool defect.

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/multi-monitor-dpi-ocr-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/multi-monitor-dpi-ocr.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): starting a capture from the main window; the region lands in the list with its size and recognition timing.</figcaption>
</figure>

## When this matters

| What you are doing | Care about DPI? | Why |
|---|---|---|
| Just extracting text into a document | No | Text is independent of coordinates |
| Looking a line up in the original image | Yes | Coordinates are physical, and so is the image |
| Feeding coordinates to UI automation | Yes | Scripts usually use logical pixels; divide by dpr |
| Stitching captures from two screens | Yes | Different scaling produces inconsistent text size |
| Pixel-level visual regression | Yes | Baseline and candidate must share a dpr |

## A more robust habit

If your workflow is coordinate-sensitive, pin the primary display to one scaling value (100% or 125%) and read `dpr` from the session package instead of hardcoding it. A script that hardcodes 1.25 breaks wholesale on a 150% machine.

Related: [Delayed capture for menus and tooltips](/blog/delayed-capture-context-menus), [hand off screenshots as a .snipx package](/blog/session-package-snipx-handoff).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Multi-Monitor and 125% Scaling: Why Screenshot OCR Breaks","description":"The same UI at 100% and 150% scaling yields coordinates 1.5× apart. Where logical pixels end and physical pixels begin, how to handle per-monitor scaling, and how to convert exported coordinates.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/multi-monitor-dpi-ocr","mainEntityOfPage":"https://captureocr.pages.dev/blog/multi-monitor-dpi-ocr","image":"https://captureocr.pages.dev/assets/img/blog/multi-monitor-dpi-ocr.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Multi-Monitor and 125% Scaling: Why Screenshot OCR Breaks","item":"https://captureocr.pages.dev/blog/multi-monitor-dpi-ocr"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
