---
layout: default
title: "Delayed Capture: Grab Context Menus, Dropdowns and Tooltips"
description: "The menu closes the instant the hotkey fires — the classic screenshot failure. Delayed capture postpones the shutter by 1 to 10 seconds so you can set the UI up first. Includes when to include the mouse cursor."
date: 2026-12-07
author: nannan2008
tags: [delayed-capture, context-menu, tooltip, screenshot]
canonical_url: https://captureocr.pages.dev/blog/delayed-capture-context-menus
alt_url: /zh/blog/delayed-capture-context-menus/
image: /assets/img/blog/delayed-capture-context-menus.png
---

# Delayed Capture: Grab Context Menus, Dropdowns and Tooltips

Capturing a screenshot with a context menu open runs into a physical problem: the moment you press the capture hotkey and move the mouse, the menu closes. What you get is always the UI after the menu vanished.

Delayed capture fixes precisely this. The shutter waits a few seconds while you open the menu and park the pointer on the target item, then fires on a timer.

## Setting it up

Settings → General → Delayed capture, from 0 to 10 seconds, default 0 (off, capture immediately). The same page has two related switches: Include mouse cursor, and Start on login (stay in the tray after sign-in).

Three seconds is the general-purpose value. Press the hotkey, the screen dims into capture mode, you open the menu, the shutter fires. No timing skill required.

<figure style="margin:28px 0">
  <img src="/assets/img/blog/delayed-capture-context-menus.png" alt="CaptureOCR Settings, General tab: language, theme, delayed capture, include mouse cursor, start on login" width="1035" height="290" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Delayed capture lives in Settings → General, 0 to 10 seconds, where 0 means off. Right below it is Include mouse cursor, which you usually want on for menu captures.</figcaption>
</figure>

## Three scenarios, three delays

| Scenario | Suggested delay | Why |
|---|---|---|
| Context menu, Start menu | 3 s | You need your hand off the mouse after opening it; 3 s is enough |
| Hover tooltip | 5 s | The tooltip itself takes 1–2 s to appear; leave headroom |
| Dropdown, date picker | 3 s | Often you also scroll to the target item after expanding |
| Switch windows, then capture | 5–8 s | Window switch plus render time |
| Full-screen, no interaction | 0 s | Nothing to race; do not add waiting |

## What not to do during the delay

- **Do not switch windows.** What gets captured is the screen when the delay ends, not when you pressed the hotkey.
- **Do not move the mouse** unless you want the cursor in frame. With Include mouse cursor on, the pointer is captured — which only helps if it rests on the target item.
- **Do not use it as a scheduler.** It postpones by seconds, not minutes; it will not wait for a page to finish loading.

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/delayed-capture-context-menus-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/delayed-capture-context-menus.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">Demo (real capture): starting a capture from the main window, the screen dimming into capture mode, then framing and recognizing.</figcaption>
</figure>

## Should the cursor be in the image

A small decision with a real effect on legibility.

| Purpose of the image | Include cursor | Reason |
|---|---|---|
| Teaching "click here" | Yes | The pointer is part of the action |
| Listing menu items | No | The pointer covers the first item |
| Showing full-screen layout | No | The pointer is noise |
| First step of a recorded procedure | Yes | The reader needs a starting point |

## What to do right after

A delayed capture usually catches an interface that will not come back easily, so recognize and annotate immediately rather than discovering a missing element while writing the doc. Recognized text lands in history, where you can find it again by content — covered in [the history article](/blog/screenshot-history-full-text-search).

Related: [Beautify screenshots for docs](/blog/beautify-screenshot-for-docs), [125% scaling and multi-monitor coordinates](/blog/multi-monitor-dpi-ocr).

---

**CaptureOCR does this on your own screen.** The workflow above is what the app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export Markdown or CSV. [Get it from the Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1) — $11.99 once, no subscription.

<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"BlogPosting","headline":"Delayed Capture: Grab Context Menus, Dropdowns and Tooltips","description":"The menu closes the instant the hotkey fires — the classic screenshot failure. Delayed capture postpones the shutter by 1 to 10 seconds so you can set the UI up first. Includes when to include the mouse cursor.","inLanguage":"en","datePublished":"2026-12-07","dateModified":"2026-12-07","url":"https://captureocr.pages.dev/blog/delayed-capture-context-menus","mainEntityOfPage":"https://captureocr.pages.dev/blog/delayed-capture-context-menus","image":"https://captureocr.pages.dev/assets/img/blog/delayed-capture-context-menus.png","author":{"@type":"Person","name":"nannan2008","url":"https://captureocr.pages.dev/"},"publisher":{"@type":"Organization","name":"CaptureOCR","logo":{"@type":"ImageObject","url":"https://captureocr.pages.dev/assets/og-cover.png"}},"about":{"@type":"SoftwareApplication","name":"CaptureOCR","applicationCategory":"UtilitiesApplication","operatingSystem":"Windows 10, Windows 11","offers":{"@type":"Offer","price":"11.99","priceCurrency":"USD"}}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://captureocr.pages.dev/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://captureocr.pages.dev/blog/"},{"@type":"ListItem","position":3,"name":"Delayed Capture: Grab Context Menus, Dropdowns and Tooltips","item":"https://captureocr.pages.dev/blog/delayed-capture-context-menus"}]}]}
</script>

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
