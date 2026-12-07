#!/usr/bin/env python3
"""Backfill og:image front matter and a Store CTA paragraph.

Both steps are idempotent: an existing image field or an existing
apps.microsoft link means the file is left alone.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = "https://apps.microsoft.com/detail/9pbp8vbg4rj1"

CTA_EN = f"""**CaptureOCR does this on your own screen.** The workflow above is what the
app does natively on Windows 10/11: capture regions, run PP-OCRv6 offline, export
Markdown or CSV. [Get it from the Microsoft Store]({STORE}) — $11.99 once, no subscription.
"""

CTA_ZH = f"""**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线
PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断]({STORE})，无订阅。
"""


def add_image(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    if re.search(r"^image:", text, re.M):
        return False
    img = f"/assets/img/blog/{path.stem}.png"
    if not (ROOT / img.lstrip("/")).exists():
        print(f"  skip image (missing png): {path.name}")
        return False
    m = re.search(r"^alt_url:.*$", text, re.M) or re.search(r"^canonical_url:.*$", text, re.M)
    if not m:
        print(f"  skip image (no anchor): {path.name}")
        return False
    text = text[: m.end()] + f"\nimage: {img}" + text[m.end():]
    path.write_text(text, encoding="utf-8")
    return True


def add_cta(path: Path, cta: str) -> bool:
    text = path.read_text(encoding="utf-8")
    if "apps.microsoft.com" in text:
        return False
    # keep the trailing JSON-LD / analytics scripts last
    m = re.search(r"^<script", text, re.M)
    cut = m.start() if m else len(text)
    head, tail = text[:cut].rstrip(), text[cut:]
    new = f"{head}\n\n---\n\n{cta}\n{tail}"
    path.write_text(new, encoding="utf-8")
    return True


def main() -> None:
    images = cta = 0
    for pattern, cta_text in (("blog/*.md", CTA_EN), ("zh/blog/*.md", CTA_ZH)):
        for path in sorted(ROOT.glob(pattern)):
            if path.stem == "index":
                continue
            images += add_image(path)
            cta += add_cta(path, cta_text)
    print(f"image added to {images} files, CTA added to {cta} files")


if __name__ == "__main__":
    main()
