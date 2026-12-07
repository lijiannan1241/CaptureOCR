# CaptureOCR Technical Articles — 5-Part Series

*Developer-focused technical deep-dives for promotion and traffic generation*

---

## Series Overview

| # | Title | English | Chinese | Focus |
|---|-------|---------|---------|-------|
| 1 | **Architecture Overview** | [01-architecture-overview.md](en/01-architecture-overview.md) | [01-architecture-overview.md](zh/01-architecture-overview.md) | High-level architecture, key design decisions, performance |
| 2 | **PP-OCRv6 + ONNX Runtime Integration** | [02-ocr-engine-integration.md](en/02-ocr-engine-integration.md) | [02-ocr-engine-integration.md](zh/02-ocr-engine-integration.md) | Model pipeline, ONNX config, detection config, loading strategies |
| 3 | **Multi-Region Capture & DPI Handling** | [03-multi-region-dpi.md](en/03-multi-region-dpi.md) | [03-multi-region-dpi.md](zh/03-multi-region-dpi.md) | Screen mapping, physical capture, stable IDs, cross-monitor |
| 4 | **Scrolling Capture: Row-Signature Stitching** | [04-scrolling-capture.md](en/04-scrolling-capture.md) | [04-scrolling-capture.md](zh/04-scrolling-capture.md) | Row signatures, MAE shift search, sticky headers, adaptive wheel |
| 5 | **Export System: Markdown/CSV/Session Package** | [05-export-system.md](en/05-export-system.md) | [05-export-system.md](zh/05-export-system.md) | Data model, 3 export formats, .snipx round-trip, format comparison |

---

## Product Link

All articles include the Microsoft Store link with tracking:

```
https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US
```

**Price**: $2.99 / ¥21 one-time purchase, no subscription.

---

## Target Platforms

- **Technical blogs**: Dev.to, Medium, Hashnode, personal blog
- **Developer communities**: Reddit r/programming, r/python, r/rust, r/cpp, Hacker News
- **Chinese platforms**: 掘金, 知乎, 博客园, CSDN, 少数派
- **Newsletters**: Python Weekly, Rust Weekly, TLDR, ByteByteGo
- **Video scripts**: YouTube, Bilibili technical deep-dives

---

## SEO/GEO Keywords (per article)

| Article | Primary Keywords | Long-tail |
|---------|------------------|-----------|
| 1 | Windows OCR architecture, local-first desktop app, PySide6 ONNX Runtime | "How to build offline OCR Windows", "PySide6 multi-monitor DPI" |
| 2 | PP-OCRv6 ONNX Runtime, PaddleOCR Windows deployment, RapidOCR integration | "ONNX Runtime CPU optimization", "limit_type=max vs min" |
| 3 | Windows DPI awareness, mss capture high DPI, multi-monitor screenshot Python | "devicePixelRatio PySide6", "mss physical pixels logical coordinates" |
| 4 | Scrolling screenshot stitching, row signature MAE, template matching alternative | "scroll capture OpenCV", "sticky header scroll stitching" |
| 5 | OCR export Markdown CSV, structured OCR output, session serialization | "OCR to Markdown table Python", "reproducible OCR session package" |

---

## Disclosure Statement (included in each article)

> *Disclosure: I'm the developer of CaptureOCR. This is a paid product ($2.99 one-time / ¥21一次性购买). The application source code is not public — the repository serves as the product page and issue tracker.*

---

## Repository

- **GitHub**: [github.com/lijiannan1241/CaptureOCR](https://github.com/lijiannan1241/CaptureOCR) — Product page & issue tracker
- **Microsoft Store**: [CaptureOCR](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US)

---

## File Structure

```
tech-articles/
├── README.md                    # This file
├── en/
│   ├── 01-architecture-overview.md
│   ├── 02-ocr-engine-integration.md
│   ├── 03-multi-region-dpi.md
│   ├── 04-scrolling-capture.md
│   └── 05-export-system.md
└── zh/
    ├── 01-architecture-overview.md
    ├── 02-ocr-engine-integration.md
    ├── 03-multi-region-dpi.md
    ├── 04-scrolling-capture.md
    └── 05-export-system.md
```

---

## Publication Checklist

- [ ] Proofread English articles
- [ ] Proofread Chinese articles
- [ ] Verify all Microsoft Store links use `cid=DevShareMCLPCS`
- [ ] Add canonical URLs if cross-posting
- [ ] Submit to target platforms
- [ ] Track referral traffic in analytics
- [ ] Monitor AI citation (Perplexity, ChatGPT, Google AI Overviews)