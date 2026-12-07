---
layout: default
title: "Screenshot Code to Text on Windows: Which Characters Break OCR"
description: "A prose screenshot survives two wrong characters. Code does not. Here is which character families always break, three things that actually raise accuracy, and how to recover indentation from the coordinates inside a session package."
date: 2026-12-07
author: nannan2008
tags: [screenshot-ocr, code, log, proofreading]
canonical_url: https://captureocr.pages.dev/blog/screenshot-code-to-text
alt_url: /zh/blog/screenshot-code-to-text/
image: /assets/img/blog/screenshot-code-to-text.png
---

# Screenshot Code to Text on Windows: Which Characters Break OCR

Screenshotting an error message, a screen of logs, or a config snippet and turning it back into text you can paste into an editor is the most useful thing a screenshot OCR tool does — and the easiest to get wrong. A prose screenshot survives two bad characters. Code does not.

This article covers three things only: which errors are structural, which are avoidable, and how to get indentation back after it is lost.

## Why code screenshots are harder than prose

- **Symbol density.** Half of an 80-character line can be brackets, dots, underscores and quotes. Each one is its own glyph, and one bad glyph breaks the line.
- **Monospace fonts flatten similar glyphs at small sizes.** `l`, `I` and `1` share the same advance width; at 12px, antialiasing erases the stroke-count difference.
- **Indentation is whitespace.** OCR only sees glyphs. Whitespace produces none, so indentation never enters the result.
- **Line numbers get dragged in.** Frame ten pixels too far left and every line gains a leading number you have to delete by hand.

| Difficulty | Consequence | Avoidable? |
|---|---|---|
| Symbol density | Brackets and quotes shift, syntax errors follow | Yes: enlarge the text before capturing, or use Accurate mode |
| Similar glyphs | l/I/1 and O/0 swap | Mitigate: proofread by character family |
| Lost indentation | Pasted block is flush left | Yes: recover from session-package coordinates |
| Line numbers mixed in | Extra column of digits | Yes: frame away from the gutter |

## Character families that always break

These are not occasional mistakes; they are structural weaknesses of the pipeline. Knowing where they are gives you a proofreading order.

| Family | Typical error | Why |
|---|---|---|
| l / I / 1 | Swap freely | Identical advance width; stroke differences vanish at small sizes |
| O / 0 | Swap | The slash or dot inside 0 is erased by antialiasing |
| rn / m | Merge | Adjacent strokes touch |
| {} [] () | Half a bracket lost | Thin top and bottom strokes break during binarization |
| _ / - | Swap | Both sit on the baseline at similar height |
| Full-width punctuation | Confused with half-width | Common residue of CJK input methods |
| Look-alike CJK | e.g. 己 / 已 / 巳 | High-frequency error inside Chinese comments |

## Three things that measurably help

1. **Enlarge before you capture.** OCR eats pixels. Going from 12px to 16px in the editor, or capturing at 125% scaling, hands the model roughly 30% more pixels per glyph. This beats any mode switch.
2. **Keep the gutter out.** One region for code body only. Line numbers become a leading digit on every exported row, and deleting them costs more than re-framing.
3. **Switch to Accurate mode.** Accurate uses the 30 MB small model: measured character accuracy 99.69% versus 99.24% for Fast, at roughly 258 ms versus 79 ms per region. For a few dozen lines, 0.2 s is worth it.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/screenshot-code-to-text.png" alt="CaptureOCR text card showing recognized lines with highlights and circles drawn on top, editable in place" width="1003" height="552" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Results land in an editable text card. Circle the suspicious line, fix the text in place, and the correction is what gets exported.</figcaption>
</figure>

## Recovering indentation

Markdown and CSV exports carry **region** coordinates only, not per-line coordinates, so indentation is lost in the table. The `.snipx` session package is different: it is a zip whose `session.json` keeps a normalized bounding box per line — `box: [x0, y0, x1, y1]`, 0 to 1 relative to the region image. `x0` is where the line starts.

In other words, indentation is not recognized, but it is recorded. With a monospace font, `x0` times the region width divided by the character advance gives you the leading space count:

```python
import json, zipfile

# A .snipx is a zip: session.json + img/*.png + ocr-batch.md + ocr-batch.csv
with zipfile.ZipFile("handover.snipx") as zf:
    session = json.loads(zf.read("session.json"))

CHAR_W = 8.4  # advance width of your monospace font at capture size

for sel in session["selections"]:
    res = session["results"].get(str(sel["index"])) or session["results"].get(sel["index"])
    if not res or res.get("error"):
        continue
    width = sel["rect_phys"][2]
    for line in res["lines"]:
        x0 = line["box"][0] * width
        indent = max(0, round(x0 / CHAR_W))
        print(" " * indent + line["text"])
```

Two caveats. CJK comments are full-width glyphs and skew the `x0 / CHAR_W` estimate, so handle lines containing Chinese separately. And this recovers leading indentation only; intra-line alignment (a column of `=` signs, for example) still needs a manual pass.

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/screenshot-code-to-text-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/screenshot-code-to-text.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): drag a region, recognize it, edit the result in the text card, then export.</figcaption>
</figure>

## Proofread in this order

1. **Start with the lowest 10% of confidence.** Sort the CSV by `confidence` ascending; the bottom rows are where the errors live.
2. **Fix symbols before identifiers.** A wrong bracket stops the program; a wrong variable name usually only changes behaviour. Solve the first class first.
3. **Restore indentation with a script.** Hand-fixing indentation is the most error-prone step in the whole workflow. Do it once, in code.
4. **Let the compiler or linter finish.** It finds the rest faster than your eyes do.

## What not to use it for

- **Converting a whole source file.** The file is already on disk; reading it is infinitely more accurate than screenshotting it.
- **Text from phone photos of code.** That is document scanning, not screen capture.
- **Preserving syntax highlighting.** Export is plain text; colour is not part of it.
- **Understanding semantics.** It returns characters, not an AST.

Related: [Extract UI strings into an i18n CSV](/blog/ui-strings-to-i18n-csv), [hand off screenshots as a .snipx package](/blog/session-package-snipx-handoff), [Fast vs Accurate mode](/blog/fast-vs-accurate-ocr-mode).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Screenshot Code to Text on Windows: Which Characters Break OCR","description":"A prose screenshot survives two wrong characters. Code does not. Here is which character families always break, three things that actually raise accuracy, and how to recover indentation from the coordinates inside a session package.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/screenshot-code-to-text","mainEntityOfPage":"https://captureocr.pages.dev/blog/screenshot-code-to-text","image":"https://captureocr.pages.dev/assets/img/blog/screenshot-code-to-text.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Screenshot Code to Text on Windows: Which Characters Break OCR","item":"https://captureocr.pages.dev/blog/screenshot-code-to-text"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
