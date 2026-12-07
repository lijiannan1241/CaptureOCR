---
layout: default
title: "Beautify Screenshots for Docs Without Losing the Text"
description: "Screenshots in docs need to be legible, focused, and not ugly. What annotation and beautify each change, how to tune the nine parameters, and why OCR still runs on the original after beautifying."
date: 2026-12-07
author: nannan2008
tags: [screenshot-annotation, beautify, documentation, tutorial]
canonical_url: https://captureocr.pages.dev/blog/beautify-screenshot-for-docs
alt_url: /zh/blog/beautify-screenshot-for-docs/
image: /assets/img/blog/beautify-screenshot-for-docs.png
---

# Beautify Screenshots for Docs Without Losing the Text

Screenshots in docs, tutorials and status reports have three requirements: legible, focused, not ugly. Those map to annotation, framing and beautify — and they are usually mixed together in the wrong order: beautify first, capture second, then discover the text went soft.

This article draws the boundaries. Annotation changes the **content** (strokes drawn on top). Beautify changes the **canvas** (padding, radius, shadow, background). Recognition reads the **original**. Get the order right and the three never interfere.

## Annotation: nine tools, no more needed

| Tool | Use | Watch out |
|---|---|---|
| Arrow | Point at a button or a line | Point at the target, not at empty space |
| Rectangle / ellipse | Enclose an area | 2–3 px stroke; thinner disappears when scaled |
| Text | Add a sentence on the image | Match the font size to image width; never smaller than body text |
| Highlight | Translucent wash over a line | Highlight, do not obscure: the text underneath must stay readable |
| Mosaic / blur | Cover sensitive data | Affects the exported image only — see the redaction trap below |
| Step number | Label ordered steps | Essential for step-by-step tutorials; clearer than arrows |

The toolbar also has global colour, thickness and font size. For tutorial images a workable convention is: red for errors and warnings, blue for where to click, yellow for highlighted text. Three colours maximum, or the reader stops distinguishing them.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/beautify-screenshot-for-docs.png" alt="CaptureOCR annotation toolbar on the Image tab: cursor, pen, rectangle, ellipse, text, highlight, mosaic, blur, step number, with colour, thickness and font size controls" width="1102" height="496" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">The annotation toolbar: nine tools on the left, colour, thickness and font size on the right. Every stroke is undoable and never touches the original pixels.</figcaption>
</figure>

## Beautify: nine parameters, four worth touching

One-click beautify places the screenshot on a new canvas: gradient background, padding, rounded corners, drop shadow. The defaults suit most documentation, and four parameters are the ones actually worth changing.

| Parameter | Default | When to change |
|---|---|---|
| Gradient endpoints | #5B7CFA → #8E5BFA | Match your docs' accent colour so the image does not outshout the text |
| Gradient angle | 135° | Rarely worth changing; try 90° for tall portrait images |
| Padding | 48 px | Drop to 24 for tiny crops (a single button), or the margin outweighs the content |
| Corner radius | 16 px | 8 to mimic native screenshots, 24 for card-style layouts |
| Shadow blur / offset / opacity | 28 px / dy 10 / 0.35 | Nearly invisible on white pages — turn it off there |
| Fixed aspect ratio | Off | Lock 16:9 or 4:3 when posting to social platforms to avoid cropping |

## Why recognition still works after beautifying

This is the most misunderstood part. Beautify does not re-render the text; it adds canvas around the original, and the content pixels are untouched. There is a pixel-level assertion for exactly this: the content area is cropped out before and after beautifying and compared pixel by pixel, and the build fails if they differ.

Recognition always reads the original, not the beautified output. So:

- Annotate then recognize: identical results to an unannotated capture.
- Beautify then recognize: also identical.
- The exported PNG is beautified; the exported Markdown or CSV is the original's recognition.

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/beautify-screenshot-for-docs-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/beautify-screenshot-for-docs.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): annotating on the Image tab, switching tools and colours. Annotation and recognition do not interfere.</figcaption>
</figure>

## The redaction trap you must know

Mosaic and blur are annotation tools, applied to the **exported image**. Recognition runs on the original, so whatever you cover still appears in the text output.

Which means: if the goal is redaction, either re-recognize after covering, or delete the corresponding text rows. Otherwise the Markdown you send still contains that content. The tool will not make that judgement for you.

## A repeatable order of operations

1. Frame the region — one block of content per region, never the whole screen as one.
2. Recognize and confirm there are no obvious errors.
3. Annotate on the Image tab: enclosures first, arrows second, step numbers last.
4. Beautify, adjusting padding and radius as needed.
5. Export PNG into the document; export Markdown when you need the text version.

Related: [Delayed capture for menus and tooltips](/blog/delayed-capture-context-menus), [extract UI strings into an i18n CSV](/blog/ui-strings-to-i18n-csv).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Beautify Screenshots for Docs Without Losing the Text","description":"Screenshots in docs need to be legible, focused, and not ugly. What annotation and beautify each change, how to tune the nine parameters, and why OCR still runs on the original after beautifying.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/beautify-screenshot-for-docs","mainEntityOfPage":"https://captureocr.pages.dev/blog/beautify-screenshot-for-docs","image":"https://captureocr.pages.dev/assets/img/blog/beautify-screenshot-for-docs.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Beautify Screenshots for Docs Without Losing the Text","item":"https://captureocr.pages.dev/blog/beautify-screenshot-for-docs"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
