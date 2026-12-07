---
layout: default
title: "Filename Templates for Screenshots: Stop Renaming by Hand"
description: "The default filename is a timestamp, and three days later nobody knows which is which. What each of the seven placeholders produces, how templates are validated, how collisions are handled, and three templates worth copying."
date: 2026-12-07
author: nannan2008
tags: [filename-template, file-organization, settings, workflow]
canonical_url: https://captureocr.pages.dev/blog/capture-filename-template
alt_url: /zh/blog/capture-filename-template/
image: /assets/img/blog/capture-filename-template.png
---

# Filename Templates for Screenshots: Stop Renaming by Hand

Screenshots default to `Snip_20261020_143557.png`. On the day itself you can still tell them apart by order. Three days later the filename carries nothing but time — and time is the one dimension you never search by.

A filename template fixes that: it puts **the dimension you would actually search on** into the name.

## Seven placeholders and what they emit

| Placeholder | Output | Example |
|---|---|---|
| `{yyyy}` | Four-digit year | 2026 |
| `{MM}` | Two-digit month | 12 |
| `{dd}` | Two-digit day | 07 |
| `{HH}` | Two-digit hour (24h) | 14 |
| `{mm}` | Two-digit minute | 35 |
| `{ss}` | Two-digit second | 57 |
| `{index}` | Region number | 3 |

The default template is `Snip_{yyyy}{MM}{dd}_{HH}{mm}{ss}`. The validator also accepts `{app}` (foreground application name) and `{mode}` (recognition mode). Those two are not listed in the settings hint, but template validation lets them through.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/capture-filename-template.png" alt="CaptureOCR Settings, Output tab: save folder, filename template, available placeholders, PNG compression level, copy image to clipboard after saving" width="1060" height="325" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">The Output tab: save folder, filename template, PNG compression level (default 6), and copy-to-clipboard after saving. Available placeholders are listed under the template.</figcaption>
</figure>

## Templates are validated

You cannot type anything. Saving runs four checks, and a failure rejects the template with a reason:

- Not empty, and no longer than 200 characters.
- No path separators (`/` or `\`) — the directory belongs in the save folder setting, not the filename.
- No undefined placeholders. `{yy}` or `{date}` fail outright.
- The rendered name is sanitized for Windows: illegal characters become underscores, trailing dots are stripped, reserved names like `CON` and `NUL` are avoided, and the result is capped at 180 characters.

## What happens on a collision

Two captures in the same second render the same name. Nothing is overwritten and nothing fails; a counter is appended — `name.png`, `name_1.png`, `name_2.png`, up to 1000 attempts. So `{ss}` precision is never a data-loss risk, only a slightly longer name.

## Three templates by scenario

| Scenario | Template | Result |
|---|---|---|
| Docs, archived by day | `Doc_{yyyy}{MM}{dd}_{index}` | `Doc_20261207_1.png` |
| By application (with per-app folders) | `{app}_{yyyy}{MM}{dd}_{HH}{mm}` | `Code_20261207_1435.png` |
| Procedure screenshots, read by step | `Step_{index}_{yyyy}{MM}{dd}` | `Step_3_20261207.png` |
| Chronological only | `Snip_{yyyy}{MM}{dd}_{HH}{mm}{ss}` | `Snip_20261207_143557.png` (default) |

The first is the most useful: the date prefix means filename sort equals time order, and `{index}` increments within a batch, mapping naturally to steps.

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/capture-filename-template-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/capture-filename-template.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): exporting through Save As, where the default filename comes from the template and Enter accepts it.</figcaption>
</figure>

## Two defaults worth changing too

- **PNG compression level.** Default 6 is the speed/size compromise. Pure text captures can go to 9 for a smaller file at the cost of tens of milliseconds; drop to 3 when saving speed matters most.
- **Copy image to clipboard after saving.** Off by default. If your flow is capture-then-paste-into-chat, turn it on and skip a keystroke.

## Why the filename deserves one careful setup

Because it is the only search dimension that works **without opening the file**. The app's history search covers recognized content, but only for images it recognized; for PNGs in a folder, the search engine sees the filename and nothing else.

Set the template once and the next few hundred captures inherit it. It is the highest-return setting in the whole app.

Related: [Full-text search your screenshot history](/blog/screenshot-history-full-text-search), [hand off screenshots as a .snipx package](/blog/session-package-snipx-handoff).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Filename Templates for Screenshots: Stop Renaming by Hand","description":"The default filename is a timestamp, and three days later nobody knows which is which. What each of the seven placeholders produces, how templates are validated, how collisions are handled, and three templates worth copying.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/capture-filename-template","mainEntityOfPage":"https://captureocr.pages.dev/blog/capture-filename-template","image":"https://captureocr.pages.dev/assets/img/blog/capture-filename-template.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Filename Templates for Screenshots: Stop Renaming by Hand","item":"https://captureocr.pages.dev/blog/capture-filename-template"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
