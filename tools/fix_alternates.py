#!/usr/bin/env python3
"""Add alt_url to articles that have a counterpart in the other language.

Idempotent: an existing alt_url is left untouched. Pairs whose slugs differ
are listed explicitly; everything else is paired by identical slug.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# English slug -> Chinese slug, for the pairs whose slugs diverged
DIFFERENT = {
    "convert-screenshot-to-markdown-table-windows": "screenshot-to-markdown-table",
    "capture-multiple-screen-regions-hotkey": "capture-multiple-regions-one-pass",
    "offline-ocr-chinese-invoices-windows-11": "offline-invoice-ocr-csv",
    "extract-error-messages-from-screenshot-windows": "extract-error-message-screenshot",
    "pp-ocrv6-vs-windows-snipping-tool-ocr-comparison": "windows-snipping-tool-ocr-limits",
}


def insert_alt(path: Path, alt: str) -> bool:
    text = path.read_text(encoding="utf-8")
    if re.search(r"^alt_url:", text, re.M):
        return False
    m = re.search(r"^canonical_url:.*$", text, re.M)
    if not m:
        print(f"  skip (no canonical_url): {path.name}")
        return False
    text = text[: m.end()] + f"\nalt_url: {alt}" + text[m.end():]
    path.write_text(text, encoding="utf-8")
    return True


def main() -> None:
    en_dir, zh_dir = ROOT / "blog", ROOT / "zh" / "blog"
    en = {p.stem: p for p in en_dir.glob("*.md") if p.stem != "index"}
    zh = {p.stem: p for p in zh_dir.glob("*.md") if p.stem != "index"}

    added = 0
    for slug, zh_slug in DIFFERENT.items():
        if slug in en and zh_slug in zh:
            added += insert_alt(en[slug], f"/zh/blog/{zh_slug}/")
            added += insert_alt(zh[zh_slug], f"/blog/{slug}")

    for slug in sorted(set(en) & set(zh)):
        added += insert_alt(en[slug], f"/zh/blog/{slug}/")
        added += insert_alt(zh[slug], f"/blog/{slug}")

    print(f"alt_url added to {added} files")


if __name__ == "__main__":
    main()
