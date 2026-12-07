---
layout: default
title: "Full-Text Search Your Screenshot History on Windows"
description: "Screenshots get lost because filenames carry no content. How a local screenshot history index works, what it can and cannot find, and why a two-character Chinese query takes the fallback path."
date: 2026-12-07
author: nannan2008
tags: [screenshot-history, full-text-search, sqlite-fts5, workflow]
canonical_url: https://captureocr.pages.dev/blog/screenshot-history-full-text-search
alt_url: /zh/blog/screenshot-history-full-text-search/
image: /assets/img/blog/screenshot-history-full-text-search.png
---

# Full-Text Search Your Screenshot History on Windows

Three months ago you saw an error message in some internal system, took a screenshot, and dropped it into your Pictures folder. Now you are writing the post-mortem and you need the exact wording. You know the file is on disk. Its name is `Snip_20261020_143557.png`.

The root cause is not that you failed to save it. It is that **saving threw away the content**. A screenshot history index exists to fix exactly that: find images by the text inside them.

## What the history index stores

After each recognition the app writes the session into a local SQLite database: the full recognized text, a thumbnail, the OCR mode, a timestamp, and the region count. The last 200 entries are kept; older ones are evicted by time.

| Field | Purpose |
|---|---|
| Recognized text | The searchable payload; goes into the FTS5 index table |
| Thumbnail | Recognize the screenshot in the list without opening the original |
| Mode and timestamp | Distinguish Fast from Accurate, sort newest first |
| Region count | Tells you whether it was one line or a whole page |

Everything stays on the local disk. History is a Pro feature; the free tier does not write to it.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/screenshot-history-full-text-search.png" alt="CaptureOCR history window with a full-text search field on top and one record showing timestamp, mode, region count and recognized text" width="875" height="145" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">The history window is one search field and one list: type any fragment of recognized text and the list filters down to the matching sessions.</figcaption>
</figure>

## How the search actually works

Underneath is a SQLite FTS5 virtual table, preferring the `trigram` tokenizer. The reason is specific: Chinese has no spaces, so `unicode61` treats a whole sentence as one token. Only `trigram` lets a Chinese substring like 超时 or 重试 match.

- `trigram` available: any substring of 3+ characters matches, identically for Chinese, English and mixed text.
- `trigram` unavailable: falls back to `unicode61`, which tokenizes by word; Chinese hit rate drops.
- Neither available: falls back to `LIKE '%query%'` full scan, still fast at 200 rows.

That explains the "two Chinese characters do not match" complaint: `trigram` requires a query of at least 3 characters. 超时 is 2, so the query takes the `LIKE` branch. The result is still correct, it just skips the index. At a few hundred rows you cannot feel the difference.

## What it finds, what it does not

| Query | Found? | Why |
|---|---|---|
| Any fragment of the error text | Yes | This is the design goal |
| Chinese substring, 3+ characters | Yes | trigram tokenizer, no dictionary needed |
| Chinese substring, 2 characters | Yes | LIKE fallback path |
| Visual content of the screenshot | No | Text is indexed, pixels are not |
| Screenshots never recognized | No | Recognition is the precondition for indexing |
| Deleted history | No | Deletion removes the index row too |

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/screenshot-history-full-text-search-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/screenshot-history-full-text-search.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): a full session from region drag to text card. Only recognized sessions enter the history index.</figcaption>
</figure>

## Four buttons that turn history into a workflow

- **Copy text**: the full text of that session goes to the clipboard, ready for a ticket.
- **Copy image**: get the original screenshot back for an attachment or a comparison.
- **Open in new session**: restore the entry as an editable session — re-frame, re-recognize, re-export. A screenshot from three months ago is still workable today.
- **Delete selected / Clear all**: remove sensitive material and the index rows with it.

"Open in new session" is the one people miss. Its point is that history is not a read-only archive; it is a work site you can walk back into.

## Three habits that make history useful

1. **Recognize immediately after capturing.** A screenshot that was never recognized is not in the index. Leave auto-recognize on and you never have to remember.
2. **One error per region.** One region, one record, precise search results. Frame the whole screen as a single region and you will match the whole screen.
3. **Clear it out periodically.** The 200-entry cap evicts old rows on its own, but sensitive records do not need to wait for eviction.

Related: [Screenshot code to text](/blog/screenshot-code-to-text), [hand off screenshots as a .snipx package](/blog/session-package-snipx-handoff).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Full-Text Search Your Screenshot History on Windows","description":"Screenshots get lost because filenames carry no content. How a local screenshot history index works, what it can and cannot find, and why a two-character Chinese query takes the fallback path.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/screenshot-history-full-text-search","mainEntityOfPage":"https://captureocr.pages.dev/blog/screenshot-history-full-text-search","image":"https://captureocr.pages.dev/assets/img/blog/screenshot-history-full-text-search.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Full-Text Search Your Screenshot History on Windows","item":"https://captureocr.pages.dev/blog/screenshot-history-full-text-search"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
