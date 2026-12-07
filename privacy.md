---
layout: default
title: "Privacy Policy — CaptureOCR"
description: "CaptureOCR is an offline Windows OCR tool. Screenshots and recognised text never leave your device. The website sets no cookies and runs no third-party analytics."
image: "/assets/og-cover.png"
permalink: /privacy/
---

# Privacy Policy

**Effective date:** 2026-12-02 · **Applies to:** the CaptureOCR desktop app for Windows 10/11 and this website (captureocr.pages.dev)

## Short version

- The CaptureOCR desktop app runs **entirely on your device**. Screenshots, images and recognised text are never uploaded to us or to any third party.
- There is **no CaptureOCR account**, no sign-in and no server-side storage of your captures.
- This website is static: it sets **no cookies**, runs **no third-party analytics or advertising scripts**, and does not fingerprint visitors.
- Purchases and payments are handled by **Microsoft Store**. We never see or store your payment details.

## 1. Data processed by the desktop app

CaptureOCR captures screen regions, runs OCR locally with a bundled PP-OCRv6 model, and lets you export Markdown, CSV or plain text.

| Data | Where it lives | Sent to us |
| --- | --- | --- |
| Screenshots and captured regions | Your device's memory and, if you choose, the export file you save | No |
| Recognised text and coordinates | The export file you save | No |
| Settings, presets, licence state | Local app data folder on your device | No |
| Crash or usage telemetry | Not collected | — |

Because recognition happens offline, the app works with the network disabled. If you install a larger optional model, that download request goes to the model host and necessarily includes standard HTTP information such as your IP address, user agent and app version; nothing about the images you process is part of that request.

## 2. Website

This site is a set of static files hosted on Cloudflare Pages.

- **No cookies** are set by the site, and there is no consent banner because there is nothing to consent to.
- **No analytics, advertising, A/B testing or session-replay scripts** are embedded.
- **No third-party embeds** other than links you may click (Microsoft Store, GitHub).
- The hosting provider processes standard access logs (IP address, URL, user agent, timestamp) to serve and protect the service. This is infrastructure-level logging, not profiling, and is not linked back to you by us.

## 3. Purchases

CaptureOCR is sold through the Microsoft Store. Your order, payment method and refund requests are handled by Microsoft under the [Microsoft Privacy Statement](https://privacy.microsoft.com/). We receive aggregate sales information (for example, number of purchases) and, if you leave one, the review you post — never your card details or address.

## 4. Support and contact

If you email us or open an issue, we receive what you send: your email address, the message, and any file or screenshot you attach. We use it only to answer you and delete it when the thread is no longer needed. Public issues on GitHub are visible to everyone, so please do not attach confidential screenshots there.

- Support: [GitHub Issues](https://github.com/lijiannan1241/CaptureOCR/issues)
- Repository: [github.com/lijiannan1241/CaptureOCR](https://github.com/lijiannan1241/CaptureOCR)

## 5. Children

CaptureOCR is a productivity tool for general audiences and is not directed at children under 13. We do not knowingly collect personal data from children, because we do not collect personal data through the app at all.

## 6. Your rights

Since we do not store personal data from the app, there is normally nothing to export, correct or erase. For support correspondence, you can ask us to delete the thread at any time. Depending on where you live (for example the EEA, UK, Switzerland or California), you may have statutory rights to access, rectify, erase, restrict or object to processing, and to lodge a complaint with your local supervisory authority.

## 7. Changes

If the app ever gains an online feature that changes any of the above, this page will be updated and the effective date revised before that feature ships. Material changes will also be noted in the release notes.

<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{% raw %}{"token": "af67430422fd46f696313cf220e055ac"}{% endraw %}'></script>
