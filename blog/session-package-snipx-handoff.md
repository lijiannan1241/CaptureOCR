---
layout: default
title: "Hand Off Screenshots as a .snipx Session Package"
description: "Sending a folder of PNGs forces the other person to redo your framing. A session package bundles the originals, the recognized text, per-line boxes and confidence, and the region order into one zip you can reopen."
date: 2026-12-07
author: nannan2008
tags: [snipx, handover, session-package, support]
canonical_url: https://captureocr.pages.dev/blog/session-package-snipx-handoff
alt_url: /zh/blog/session-package-snipx-handoff/
image: /assets/img/blog/session-package-snipx-handoff.png
---

# Hand Off Screenshots as a .snipx Session Package

The usual way to hand off a problem is to screenshot a few times and send the files. The other person receives three PNGs and starts asking: which step is this one? Which line do you mean by "the third line"? Where did that number come from?

The images are not the problem. The problem is that **your judgement is not in them**: which regions you framed, in what order, what each block recognized as, which lines you are unsure about. All of that lives in your head, not in the file.

## What a session package actually contains

A `.snipx` is a zip. Unzip it and there are four things:

| Member | Contents | Who it is for |
|---|---|---|
| `session.json` | Physical rect, screen index and DPR per region; normalized box, confidence and line number per line; OCR mode and timing | Anyone reproducing the session or scripting against it |
| `img/*.png` | The original screenshot of each region, named by region number | Anyone checking against the source |
| `ocr-batch.md` | Markdown table: index, region coordinates, line number, confidence, text | Paste straight into a doc or an issue |
| `ocr-batch.csv` | The same data as CSV (UTF-8 BOM) with more columns | Excel or Python |

The important part is `session.json`. It keeps a normalized box per line — `box: [x0, y0, x1, y1]`, 0 to 1 relative to the region image. That is information a plain screenshot can never carry: **where inside the region this line sits**.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/session-package-snipx-handoff.png" alt="CaptureOCR export menu and Save As dialog, with a filename generated from the naming template" width="932" height="493" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Export goes through the system Save As dialog. The default folder and filename come from the naming template in Settings, so Enter accepts them. The session package shares this dialog with the four export formats.</figcaption>
</figure>

## How it differs from sending PNGs

| Information | PNGs | .snipx |
|---|---|---|
| Original images | Yes | Yes |
| Which block is which, and in what order | Filename convention or a verbal note | Region indices in JSON and in the tables |
| Recognized text | No | Yes, one-to-one with regions |
| Per-line position and confidence | No | Yes |
| Can the receiver keep editing | Must re-frame everything | Yes: import gives an editable session |

## When packaging is worth it

- **Cross-timezone handover.** You log off, a colleague picks it up, and they never have to ask where you framed.
- **Bug reproduction.** With the package attached, the other person returns to the same screen region by coordinate, so the reproduction path matches.
- **Audit trail.** Three months later you need to prove "this is the line I saw". The package has the image, the recognized text and the coordinates.
- **Contractors.** Send the package, not a full-screen capture; the exposed surface is smaller.

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/session-package-snipx-handoff-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/session-package-snipx-handoff.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): the export path from the Export menu to the Save As dialog. The session package takes the same route as Markdown and CSV.</figcaption>
</figure>

## One thing to do before packaging

The package contains the **original images**, and originals contain things you did not notice: window titles, a customer name in the sidebar, a notification toast, other filenames on the taskbar.

If the handover goes outside your team, cover the sensitive area with the mosaic or blur tool first, then export. Two consequences worth knowing: annotation applies to the exported image while OCR still runs on the original, so covering does not change the recognized text — and that means **the covered content is still in `ocr-batch.md`**. For real redaction, re-recognize after covering, or delete that line's text.

## How the receiver uses it

1. Import the package. You get a session identical to the sender's: same regions, same order, same results.
2. Keep editing text in the cards; changes are reflected in the next export.
3. To recompute, use Retry for failed regions or re-recognize the batch. Coordinates stay; only text is recalculated.
4. Export the package again when done, closing the send → work → return loop.

Related: [Full-text search your screenshot history](/blog/screenshot-history-full-text-search), [screenshot code to text](/blog/screenshot-code-to-text).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Hand Off Screenshots as a .snipx Session Package","description":"Sending a folder of PNGs forces the other person to redo your framing. A session package bundles the originals, the recognized text, per-line boxes and confidence, and the region order into one zip you can reopen.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/session-package-snipx-handoff","mainEntityOfPage":"https://captureocr.pages.dev/blog/session-package-snipx-handoff","image":"https://captureocr.pages.dev/assets/img/blog/session-package-snipx-handoff.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Hand Off Screenshots as a .snipx Session Package","item":"https://captureocr.pages.dev/blog/session-package-snipx-handoff"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
