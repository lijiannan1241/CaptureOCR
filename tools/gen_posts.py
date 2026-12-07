"""把 posts_a/b/c 的内容渲染成 Jekyll 页面，并同步三个索引。

产物：
    blog/<slug>.md           英文（layout: default，minima）
    zh/blog/<slug>.md        中文（layout: zh，permalink 带尾斜杠）
    zh/blog/index.md         重写（三个新场景 + 原有五篇）
    blog/index.md            插入三个新场景小节（幂等，带标记）
    llms.txt                 追加新指南清单（幂等，带标记）

幂等：重复运行不产生 diff。
"""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import posts_a  # noqa: E402
import posts_b  # noqa: E402
import posts_c  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "assets" / "img" / "blog"
VID = ROOT / "assets" / "videos" / "blog"
BEACON = (
    "<script defer src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{% raw %}{\"token\": \"af67430422fd46f696313cf220e055ac\"}{% endraw %}'></script>"
)
SITE = "https://captureocr.pages.dev"

POSTS = posts_a.POSTS + posts_b.POSTS + posts_c.POSTS

SCENES = [
    {
        "zh": "开发与技术支持",
        "en": "Developer & support workflows",
        "slugs": [
            "screenshot-code-to-text",
            "screenshot-history-full-text-search",
            "session-package-snipx-handoff",
        ],
    },
    {
        "zh": "文档与内容制作",
        "en": "Docs & content production",
        "slugs": [
            "beautify-screenshot-for-docs",
            "delayed-capture-context-menus",
            "ui-strings-to-i18n-csv",
        ],
    },
    {
        "zh": "环境适配与产出管理",
        "en": "Environment & output management",
        "slugs": [
            "multi-monitor-dpi-ocr",
            "fast-vs-accurate-ocr-mode",
            "capture-filename-template",
        ],
    },
]

OLD_ZH = [
    ("截图转 Markdown 表格：把一张图变成能粘进 Notion 的结构化数据",
     "screenshot-to-markdown-table",
     "截图里的信息要变成能用的数据，中间缺的不是识别率，而是结构。用区域编号、坐标和置信度把截图导出成 Markdown 表格，再粘进 Notion、Obsidian 或 GitHub。"),
    ("一次框选多个区域批量 OCR：把十几次截图压成一次会话",
     "capture-multiple-regions-one-pass",
     "逐个截图、逐个粘贴的循环，消耗的不是时间而是注意力。这篇讲清楚多区域会话怎么组织、编号怎么用、哪些场景值得一次框十个区域。"),
    ("发票和报表的离线 OCR：不上传、导出 CSV、逐项核对",
     "offline-invoice-ocr-csv",
     "财务截图不能传云端，这是硬约束。讲清楚离线 OCR 在这类场景里能做到什么、不能做到什么，以及导出 CSV 后该怎么校验。"),
    ("从报错截图里提取信息：客服和测试该有的工单写法",
     "extract-error-message-screenshot",
     "一张报错截图里通常有四类信息：错误码、错误消息、文件路径、堆栈。把它们结构化地提取出来，工单的可处理性会完全不同。"),
    ("Windows 自带截图工具的 OCR 够用吗？三种情况的答案不一样",
     "windows-snipping-tool-ocr-limits",
     "截图工具和 PowerToys 的文本提取免费、够快，但只给一段纯文本。对照多区域、结构化导出和来源追溯三个需求，看清什么时候该换工具。"),
]


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as fh:
        head = fh.read(26)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"not a png: {path}")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def yaml(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def code_spans(text: str) -> str:
    """HTML 块里的 markdown 不会被 kramdown 处理，所以行内代码要自己转成 <code>。"""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", text)


def render_body(blocks: list, lang: str) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block[0]
        if kind == "p":
            out.append(block[1])
        elif kind == "h2":
            out.append(f"## {block[1]}")
        elif kind == "h3":
            out.append(f"### {block[1]}")
        elif kind == "ul":
            out.append("\n".join(f"- {item}" for item in block[1]))
        elif kind == "ol":
            out.append("\n".join(f"{i}. {item}" for i, item in enumerate(block[1], 1)))
        elif kind == "table":
            rows = block[1]
            head, *rest = rows
            lines = ["| " + " | ".join(head) + " |",
                     "|" + "|".join(["---"] * len(head)) + "|"]
            lines += ["| " + " | ".join(cell for cell in row) + " |" for row in rest]
            out.append("\n".join(lines))
        elif kind == "pre":
            code = block[1]
            fence = block[2] if len(block) > 2 else ""
            out.append(f"```{fence}\n{code}\n```")
        elif kind == "quote":
            out.append(f"> {block[1]}")
        elif kind == "hr":
            out.append("---")
        elif kind == "figure":
            spec = block[1]
            path = IMG / f"{spec['slug']}.png"
            w, h = png_size(path)
            out.append(
                '<figure style="margin:28px 0">\n'
                f'  <img src="/assets/img/blog/{spec["slug"]}.png" '
                f'alt="{spec["alt_" + lang]}" width="{w}" height="{h}" loading="lazy" '
                'style="max-width:100%;height:auto;border-radius:8px">\n'
                f'  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;'
                f'text-align:center;margin-top:8px">{code_spans(spec["cap_" + lang])}</figcaption>\n'
                "</figure>"
            )
        elif kind == "video":
            spec = block[1]
            out.append(
                '<figure class="post-video" style="margin:28px 0">\n'
                f'  <video controls preload="metadata" playsinline width="1280" height="720" '
                f'poster="/assets/videos/blog/{spec["slug"]}-poster.jpg" '
                'style="max-width:100%;height:auto;border-radius:8px;display:block">\n'
                f'    <source src="/assets/videos/blog/{spec["slug"]}.mp4" type="video/mp4">\n'
                "    Your browser does not support the video tag.\n"
                "  </video>\n"
                f'  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;'
                f'text-align:center;margin-top:8px">{code_spans(spec["cap_" + lang])}</figcaption>\n'
                "</figure>"
            )
        else:  # pragma: no cover
            raise SystemExit(f"unknown block type: {kind}")
    return "\n\n".join(out)


def front_matter(post: dict, lang: str) -> str:
    slug = post["slug"]
    if lang == "zh":
        lines = [
            "---",
            "layout: zh",
            "lang: zh-Hans",
            f"title: {yaml(post['title_zh'])}",
            f"description: {yaml(post['desc_zh'])}",
            f"date: {post['date']}",
            "author: nannan2008",
            "tags: [" + ", ".join(post["tags_zh"]) + "]",
            f"permalink: /zh/blog/{slug}/",
            f"alt_url: /blog/{slug}",
            f"canonical_url: {SITE}/zh/blog/{slug}/",
            f"image: /assets/img/blog/{slug}.png",
            "---",
        ]
    else:
        lines = [
            "---",
            "layout: default",
            f"title: {yaml(post['title_en'])}",
            f"description: {yaml(post['desc_en'])}",
            f"date: {post['date']}",
            "author: nannan2008",
            "tags: [" + ", ".join(post["tags_en"]) + "]",
            f"canonical_url: {SITE}/blog/{slug}",
            f"image: /assets/img/blog/{slug}.png",
            "---",
        ]
    return "\n".join(lines)


def ld_json(post: dict) -> str:
    """英文页补一块 BlogPosting + BreadcrumbList：minima 只给 WebPage，信息量不够。"""
    slug = post["slug"]
    url = f"{SITE}/blog/{slug}"
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BlogPosting",
                "headline": post["title_en"],
                "description": post["desc_en"],
                "inLanguage": "en",
                "datePublished": post["date"],
                "dateModified": post["date"],
                "url": url,
                "mainEntityOfPage": url,
                "image": f"{SITE}/assets/img/blog/{slug}.png",
                "author": {"@type": "Person", "name": "nannan2008", "url": f"{SITE}/"},
                "publisher": {
                    "@type": "Organization",
                    "name": "CaptureOCR",
                    "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/og-cover.png"},
                },
                "about": {
                    "@type": "SoftwareApplication",
                    "name": "CaptureOCR",
                    "applicationCategory": "UtilitiesApplication",
                    "operatingSystem": "Windows 10, Windows 11",
                    "offers": {"@type": "Offer", "price": "11.99", "priceCurrency": "USD"},
                },
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
                    {"@type": "ListItem", "position": 3, "name": post["title_en"], "item": url},
                ],
            },
        ],
    }
    payload = json.dumps(graph, ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">\n{payload}\n</script>'


def write_posts() -> list[str]:
    written: list[str] = []
    for post in POSTS:
        for lang, folder in (("en", ROOT / "blog"), ("zh", ROOT / "zh" / "blog")):
            body = render_body(post["body_" + lang], lang)
            title = post["title_" + lang]
            text = f"{front_matter(post, lang)}\n\n# {title}\n\n{body}\n"
            if lang == "en":
                text += f"\n{ld_json(post)}\n\n{BEACON}\n"
            dest = folder / f"{post['slug']}.md"
            if not dest.exists() or dest.read_text(encoding="utf-8") != text:
                dest.write_text(text, encoding="utf-8")
                written.append(str(dest.relative_to(ROOT)))
    return written


def write_zh_index() -> None:
    by_slug = {p["slug"]: p for p in POSTS}
    chunks = [
        "---",
        "layout: zh",
        "lang: zh-Hans",
        'title: "CaptureOCR 中文博客：截图 OCR 的实操与边界"',
        'description: "十四篇中文实操：代码与日志截图转文本、截图历史全文检索、会话包交接、标注与美化、延迟截图、界面文案抽词表、DPI 与多显示器、模型档位、命名模板，以及原有的表格导出与发票识别。"',
        "permalink: /zh/blog/",
        "---",
        "",
        "# CaptureOCR 中文博客",
        "",
        "截图 OCR 的实操笔记：怎么把屏幕上的信息变成能用的数据，以及这类工具做不到什么。",
        "",
    ]
    for scene in SCENES:
        chunks += [f"## {scene['zh']}", ""]
        for slug in scene["slugs"]:
            post = by_slug[slug]
            chunks += [
                f"### [{post['title_zh']}](/zh/blog/{slug}/)",
                post["desc_zh"],
                "",
            ]
    chunks += ["## 基础与对比", ""]
    for title, slug, desc in OLD_ZH:
        chunks += [f"### [{title}](/zh/blog/{slug}/)", desc, ""]
    chunks += [
        "---",
        "",
        "CaptureOCR 是 Windows 10/11 桌面应用：一次捕获多个区域，离线 PP-OCRv6 识别，导出带区域号、坐标与置信度的 Markdown 或 CSV。¥85 一次性买断，无账号、无订阅。价格由 Microsoft Store 按地区、税费与汇率设定，可能随市场调整，下单时以[商店页面](https://apps.microsoft.com/detail/9pbp8vbg4rj1?hl=zh-CN&gl=CN)为准。",
        "",
        "[定价与购买](/zh/pricing/) · [English blog](/blog/)",
        "",
    ]
    dest = ROOT / "zh" / "blog" / "index.md"
    text = "\n".join(chunks)
    if not dest.exists() or dest.read_text(encoding="utf-8") != text:
        dest.write_text(text, encoding="utf-8")


MARK_EN = "<!-- new-guides-2026-12 -->"


def write_en_index() -> None:
    by_slug = {p["slug"]: p for p in POSTS}
    block = [MARK_EN, ""]
    for scene in SCENES:
        block += [f"## {scene['en']}", ""]
        for slug in scene["slugs"]:
            post = by_slug[slug]
            block += [
                f"### [{post['title_en']}](/blog/{slug})",
                post["desc_en"],
                "",
            ]
    block += ["---", ""]
    new_block = "\n".join(block)

    dest = ROOT / "blog" / "index.md"
    text = dest.read_text(encoding="utf-8")
    if MARK_EN in text:
        start = text.index(MARK_EN)
        end = text.index("## Tutorials & Workflows", start)
        text = text[:start] + new_block + "\n" + text[end:]
    else:
        anchor = "## Tutorials & Workflows"
        idx = text.index(anchor)
        text = text[:idx] + new_block + "\n" + text[idx:]
    dest.write_text(text, encoding="utf-8")


MARK_LLMS = "<!-- new-guides-2026-12 -->"


def write_llms() -> None:
    by_slug = {p["slug"]: p for p in POSTS}
    lines = [MARK_LLMS, "", "## New guides (December 2026)", ""]
    for scene in SCENES:
        lines += [f"### {scene['en']}", ""]
        for slug in scene["slugs"]:
            post = by_slug[slug]
            lines.append(f"- {post['title_en']} — {SITE}/blog/{slug}")
        lines.append("")
    lines += ["### 中文（对应篇目）", ""]
    for scene in SCENES:
        for slug in scene["slugs"]:
            post = by_slug[slug]
            lines.append(f"- {post['title_zh']} — {SITE}/zh/blog/{slug}/")
    lines.append("")
    new_block = "\n".join(lines).rstrip() + "\n"

    dest = ROOT / "llms.txt"
    text = dest.read_text(encoding="utf-8")
    if MARK_LLMS in text:
        text = text[: text.index(MARK_LLMS)].rstrip() + "\n\n" + new_block
    else:
        text = text.rstrip() + "\n\n" + new_block
    dest.write_text(text, encoding="utf-8")


def main() -> int:
    written = write_posts()
    write_zh_index()
    write_en_index()
    write_llms()
    print(f"posts: {len(POSTS)} groups, {len(POSTS) * 2} files; rewritten: {len(written)}")
    for item in written:
        print("  " + item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
