#!/usr/bin/env python3
"""把 tech-articles/ 下的五组技术深度文渲染成站点页面（/tech/ 与 /zh/tech/）。

源文件是投稿底稿（Nov 2026），直接搬到站上会带几处与产品现状不符的内容：
价格（$2.99 / ¥21 → $11.99 / ¥85）、导出格式（JSON 只在 .snipx 内部，不是独立
导出格式）、滚动截图的硬上限（20,000 px 是下限不是上限，伪代码里那两处硬编码
20000 / 999 一并换成 height_cap_for 与 MAX_FRAMES）、结束原因枚举
（源码是 StopReason.FRAME_LIMIT / HEIGHT_LIMIT，重试在 UI 层按原因码判定）。
这里统一修正后再加 front matter 与系列内链，输出幂等。

用法：python tools/gen_tech.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tech-articles"
SITE = "https://captureocr.pages.dev"
DATE = "2026-12-07"

# (源文件序号, slug, 英文标题, 中文标题, 英文描述, 中文描述, 英文标签, 中文标签)
ARTICLES = [
    (
        1,
        "architecture-local-first-ocr-app",
        "CaptureOCR Architecture: Building a Local-First Windows OCR Application",
        "CaptureOCR 架构设计：构建本地优先的 Windows OCR 应用",
        "How a PySide6 + ONNX Runtime desktop OCR app is actually put together: process boundaries, "
        "the two-tier model strategy, DPI-aware multi-monitor capture, tiled OCR for tall images, "
        "and the measured numbers behind each decision.",
        "PySide6 + ONNX Runtime 的桌面 OCR 应用怎么搭：进程边界、两档模型策略、"
        "DPI 感知的多显示器捕获、长图切片识别，以及每个决定背后的实测数字。",
        ["engineering", "architecture", "pyside6", "onnx"],
        ["技术深度", "架构", "PySide6", "ONNX"],
    ),
    (
        2,
        "pp-ocrv6-onnx-runtime-integration",
        "Integrating PP-OCRv6 with ONNX Runtime: A Practical Guide",
        "PP-OCRv6 与 ONNX Runtime 集成实战",
        "Wiring PP-OCRv6 into ONNX Runtime on Windows: session options, the detection setting that "
        "actually moves latency (`limit_type=max`), model loading and eviction, and the pitfalls "
        "that cost the most hours.",
        "在 Windows 上把 PP-OCRv6 接进 ONNX Runtime：会话配置、真正影响延迟的检测参数"
        "（`limit_type=max`）、模型加载与卸载，以及最费时间的几个坑。",
        ["engineering", "onnx", "pp-ocrv6", "performance"],
        ["技术深度", "ONNX", "PP-OCRv6", "性能"],
    ),
    (
        3,
        "multi-region-capture-dpi-windows",
        "Multi-Region Capture & DPI Handling on Windows",
        "Windows 上的多区域捕获与 DPI 处理",
        "Why screenshot coordinates drift on a 125% display: logical versus physical pixels, the "
        "selection-to-capture pipeline, cross-monitor selections, stable region identity, and a "
        "window-frame offset bug worth knowing about.",
        "125% 缩放下截图坐标为什么会错位：逻辑像素与物理像素的分界、从选择到捕获的流水线、"
        "跨显示器选区、稳定区域身份，以及一个值得知道的窗口边框偏移 bug。",
        ["engineering", "dpi", "multi-monitor", "windows"],
        ["技术深度", "DPI", "多显示器", "Windows"],
    ),
    (
        4,
        "scrolling-capture-row-signature-stitching",
        "Scrolling Capture Implementation: Row-Signature Stitching",
        "滚动捕获实现：行签名拼接",
        "Stitching a scrolling screenshot without template matching: 1D row signatures, MAE shift "
        "search, why 32 buckets is the number, sticky-header tolerance, adaptive wheel steps and "
        "the hard caps that keep it from eating memory.",
        "不用模板匹配怎么拼滚动截图：一维行签名、MAE 位移搜索、为什么是 32 个列桶、"
        "吸顶元素容错、自适应滚轮步长，以及防止吃满内存的硬上限。",
        ["engineering", "scrolling-capture", "stitching", "opencv"],
        ["技术深度", "滚动截图", "图像拼接", "OpenCV"],
    ),
    (
        5,
        "export-system-markdown-csv-session-package",
        "Export System Design: Structured Output for OCR Results",
        "导出系统设计：OCR 结果的结构化输出",
        "Designing OCR output that survives the next tool: the session data model, Markdown / CSV / "
        "TXT exports, the `.snipx` round-trip package, and why tables come back as lines instead "
        "of a reconstructed grid.",
        "让 OCR 结果能直接进入下一个工具：会话数据模型、Markdown / CSV / TXT 导出、"
        "`.snipx` 往返包，以及为什么表格回来的是行而不是重建的网格。",
        ["engineering", "export", "csv", "markdown"],
        ["技术深度", "导出", "CSV", "Markdown"],
    ),
]

# ---------------------------------------------------------------- 内容修正 -- #

#: 源稿写的是 11 月 7 日的旧价（还混着一个 $6.99），站上一律 $11.99 / 大陆 ¥85。
PRICE_FIXES = [
    ("$2.99", "$11.99"),
    ("$6.99", "$11.99"),
    ("¥21", "¥85"),
]

#: 应用没有独立 JSON 导出（JSON 只存在于 .snipx 内部），源稿这句会误导。
FORMAT_FIX_EN = (
    "— $11.99 one-time, exports Markdown/CSV/JSON/Session.",
    "— $11.99 one-time, exports Markdown, CSV and TXT, plus a `.snipx` session package.",
)
FORMAT_FIX_ZH = (
    "— ¥85 一次性购买，导出 Markdown/CSV/JSON/会话包。",
    "— ¥85 一次性购买，导出 Markdown / CSV / TXT，另可打包成 `.snipx` 会话包。",
)

#: 源稿的硬上限表把 20,000 px 当成了上限，实际它是 height_cap_for() 的下限。
#: 重试次数源稿写的 4 是对的（ui/scroll_capture.py:46 `MAX_RETRIES = 4`，
#: `_retries` 在每拼成一帧后清零，所以是「单帧连续失败 4 次」），只补上不重试的原因码。
CAPS_OLD_EN = """| Max frames | 999 | Prevent infinite loops |
| Max canvas height | 20,000 px | 999 frames × 4K would OOM |
| Min canvas height | 20,000 px | Actually a minimum for "long enough" detection |
| Retry limit | 4 per frame | After 4 failures, give up with reason |"""

CAPS_NEW_EN = """| Max frames | 999 | Product cap on how many frames one capture may take |
| Canvas height cap | `max(20,000 px, 512 MB ÷ (width × channels))` | 999 frames at 4K width would need a three-million-pixel-tall canvas, so the cap is derived from a 512 MB memory budget; 20,000 px is only the floor |
| Retry limit | 4 per frame | Consecutive failures on one frame, reset once a frame stitches; `height_limit`, `frame_limit` and `frame_too_small` are never retried |"""

CAPS_OLD_ZH = """| 最大帧数 | 999 | 防无限循环 |
| 最大画布高度 | 20,000 px | 999帧×4K 会 OOM |
| 最小画布高度 | 20,000 px | 其实是 "足够长" 的判定门槛 |
| 单帧重试 | 4 次 | 4 次失败后给出原因并放弃 |"""

CAPS_NEW_ZH = """| 最大帧数 | 999 | 产品约定的单次捕获帧数上限 |
| 画布高度上限 | `max(20,000 px, 512 MB ÷ (宽 × 通道))` | 999 帧 × 4K 宽能拼出三百万像素高的画布，所以上限按 512 MB 内存预算反算，20,000 px 只是下限 |
| 单帧重试 | 4 次 | 同一帧连续失败 4 次才放弃，拼成一帧后计数清零；`height_limit`、`frame_limit`、`frame_too_small` 不重试 |"""

#: 源稿的结束原因枚举叫 StitchResult、成员是 MAX_FRAMES / MAX_HEIGHT，
#: 与源码对不上（infra/scroll_capture.py 里是 StopReason.FRAME_LIMIT / HEIGHT_LIMIT），
#: 而且「Hit 20,000px cap」正好和上面那张表的结论相反。
REASON_OLD_EN = """class StitchResult:
    SUCCESS = "success"
    NO_CHANGE = "no_change"        # Wheel didn't move content
    NO_OVERLAP = "no_overlap"      # Scrolled too far / mid-animation
    AMBIGUOUS = "ambiguous"        # Multiple equally good shifts
    MAX_FRAMES = "max_frames"      # Hit 999 frame cap
    MAX_HEIGHT = "max_height"      # Hit 20,000px cap

def handle_failure(reason: str, wheel_notches: int) -> tuple[bool, int]:
    \"\"\"Returns (should_retry, new_notches)\"\"\"
    if reason == StitchResult.NO_CHANGE:
        # Wheel probably didn't reach target — resend same notches
        return True, wheel_notches
    elif reason in (StitchResult.NO_OVERLAP, StitchResult.AMBIGUOUS):
        # Likely mid-animation or scrolled too far — halve and retry
        return True, max(1, wheel_notches // 2)
    return False, 0"""

REASON_NEW_EN = """class StopReason(str, Enum):
    NO_CHANGE = "no_change"        # Wheel didn't move content
    NO_OVERLAP = "no_overlap"      # Scrolled too far / mid-animation
    AMBIGUOUS = "ambiguous"        # Multiple equally good shifts
    FRAME_LIMIT = "frame_limit"    # Hit the 999-frame cap
    HEIGHT_LIMIT = "height_limit"  # Hit the derived canvas-height cap

# Never worth retrying: the capture really is over.
FATAL_REASONS = frozenset({"height_limit", "frame_limit", "frame_too_small"})

# ui/scroll_capture.py — the decision is keyed on the reason code, so it never
# depends on the display language.
MAX_RETRIES = 4

def _can_retry(self, code: str) -> bool:
    return self._retries < MAX_RETRIES and code not in FATAL_REASONS

def _retry(self, code: str) -> bool:
    if not self._can_retry(code):
        return False
    self._retries += 1
    if code == StopReason.NO_CHANGE.value:
        send_wheel(self._notches_used)             # wheel never landed: resend
    elif code in (StopReason.NO_OVERLAP.value, StopReason.AMBIGUOUS.value):
        self._notches_used = max(MIN_NOTCHES, self._notches_used // 2)  # step too big"""

REASON_OLD_ZH = """class StitchResult:
    SUCCESS = "success"
    NO_CHANGE = "no_change"        # 滚轮未移动内容
    NO_OVERLAP = "no_overlap"      # 滚太远 / 动画中
    AMBIGUOUS = "ambiguous"        # 多个等优位移
    MAX_FRAMES = "max_frames"      # 触及 999 帧上限
    MAX_HEIGHT = "max_height"      # 触及 20,000px 上限

def handle_failure(reason: str, wheel_notches: int) -> tuple[bool, int]:
    \"\"\"返回 (是否重试, 新步长)\"\"\"
    if reason == StitchResult.NO_CHANGE:
        # 滚轮可能未到位 —— 重发相同步长
        return True, wheel_notches
    elif reason in (StitchResult.NO_OVERLAP, StitchResult.AMBIGUOUS):
        # 可能动画中或滚太远 —— 减半重试
        return True, max(1, wheel_notches // 2)
    return False, 0"""

REASON_NEW_ZH = """class StopReason(str, Enum):
    NO_CHANGE = "no_change"        # 滚轮未移动内容
    NO_OVERLAP = "no_overlap"      # 滚太远 / 动画中
    AMBIGUOUS = "ambiguous"        # 多个等优位移
    FRAME_LIMIT = "frame_limit"    # 触及 999 帧上限
    HEIGHT_LIMIT = "height_limit"  # 触及按内存预算反算的画布高度上限

# 这些原因重试也不会变好，直接收工
FATAL_REASONS = frozenset({"height_limit", "frame_limit", "frame_too_small"})

# ui/scroll_capture.py —— 判定只看原因码，与界面语言无关
MAX_RETRIES = 4

def _can_retry(self, code: str) -> bool:
    return self._retries < MAX_RETRIES and code not in FATAL_REASONS

def _retry(self, code: str) -> bool:
    if not self._can_retry(code):
        return False
    self._retries += 1
    if code == StopReason.NO_CHANGE.value:
        send_wheel(self._notches_used)             # 滚轮没生效：原步长重发
    elif code in (StopReason.NO_OVERLAP.value, StopReason.AMBIGUOUS.value):
        self._notches_used = max(MIN_NOTCHES, self._notches_used // 2)  # 这步滚太远"""

#: Step 4 的 stitch_frames 伪代码把 20,000 当成了硬编码上限，与上面的表结论相反。
#: 真实逻辑在 VerticalStitcher.add()：先拿「已拼高度 + 本次位移」和
#: height_cap_for(宽, 通道) 比，超了就 HEIGHT_LIMIT；帧数则在追加后按
#: len(self.offsets) 判。这里拆成两处替换，避免碰到行尾空格。
CAP_TAIL_OLD_EN = """        # Hard caps
        if canvas.shape[0] > 20000:  # Max height
            break
        if i > 999:  # Max frames
            break"""

CAP_TAIL_NEW_EN = """        # Frame cap, checked after the frame has been counted (i + 1 = frames so far)
        if i + 1 >= MAX_FRAMES:
            break  # StopReason.FRAME_LIMIT"""

APPEND_OLD_EN = "        # Append non-overlapping portion"

APPEND_NEW_EN = """        # Height cap: derived from the memory budget for this frame width, so a
        # 4K-wide capture stops far earlier than a 600 px one
        if canvas.shape[0] + shift > height_cap_for(curr_frame.shape[1], curr_frame.shape[2]):
            break  # StopReason.HEIGHT_LIMIT

        # Append non-overlapping portion"""

CAP_TAIL_OLD_ZH = """        # 硬上限
        if canvas.shape[0] > 20000:  # 最大高度
            break
        if i > 999:  # 最大帧数
            break"""

CAP_TAIL_NEW_ZH = """        # 帧数上限：i + 1 就是已计入的帧数
        if i + 1 >= MAX_FRAMES:
            break  # StopReason.FRAME_LIMIT"""

APPEND_OLD_ZH = "        # 追加非重叠部分"

APPEND_NEW_ZH = """        # 高度上限：按当前帧宽的内存预算反算，4K 宽能拼的高度远小于 600 px 宽
        if canvas.shape[0] + shift > height_cap_for(curr_frame.shape[1], curr_frame.shape[2]):
            break  # StopReason.HEIGHT_LIMIT

        # 追加非重叠部分"""


def fix_body(text: str, lang: str, slug: str) -> str:
    for old, new in PRICE_FIXES:
        text = text.replace(old, new)

    if slug == "export-system-markdown-csv-session-package":
        pair = FORMAT_FIX_EN if lang == "en" else FORMAT_FIX_ZH
        if pair[0] not in text:
            raise SystemExit(f"导出格式那行没找到：{lang} {slug}")
        text = text.replace(pair[0], pair[1])

    if slug == "scrolling-capture-row-signature-stitching":
        old, new = (CAPS_OLD_EN, CAPS_NEW_EN) if lang == "en" else (CAPS_OLD_ZH, CAPS_NEW_ZH)
        if old not in text:
            raise SystemExit(f"硬上限表没找到：{lang} {slug}")
        text = text.replace(old, new)

        old, new = (REASON_OLD_EN, REASON_NEW_EN) if lang == "en" else (REASON_OLD_ZH, REASON_NEW_ZH)
        if old not in text:
            raise SystemExit(f"结束原因枚举没找到：{lang} {slug}")
        text = text.replace(old, new)

        tail_old, tail_new = (CAP_TAIL_OLD_EN, CAP_TAIL_NEW_EN) if lang == "en" else (CAP_TAIL_OLD_ZH, CAP_TAIL_NEW_ZH)
        if tail_old not in text:
            raise SystemExit(f"硬上限伪代码没找到：{lang} {slug}")
        text = text.replace(tail_old, tail_new)

        app_old, app_new = (APPEND_OLD_EN, APPEND_NEW_EN) if lang == "en" else (APPEND_OLD_ZH, APPEND_NEW_ZH)
        if app_old not in text:
            raise SystemExit(f"追加片段没找到：{lang} {slug}")
        text = text.replace(app_old, app_new)

    return text


def series_nav(current: str, lang: str) -> str:
    """系列内链：放在 Resources 之前，让五篇互相串起来。"""
    head = (
        '<div class="series-nav">\n'
        f'<p>CaptureOCR Engineering Deep Dives · {len(ARTICLES)} parts</p>\n'
        "<ol>\n"
    ) if lang == "en" else (
        '<div class="series-nav">\n'
        f'<p>CaptureOCR 技术深度 · 共 {len(ARTICLES)} 篇</p>\n'
        "<ol>\n"
    )
    rows = []
    for num, slug, title_en, title_zh, *_ in ARTICLES:
        title = title_en if lang == "en" else title_zh
        # HTML 块里的 & 必须转义，否则 kramdown 不会替我们处理
        title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        prefix = "" if lang == "en" else "/zh"
        mark = " ←" if slug == current else ""
        rows.append(f'<li><a href="{prefix}/tech/{slug}/">{title}</a>{mark}</li>\n')
    return head + "".join(rows) + "</ol>\n</div>\n"


def insert_series(text: str, current: str, lang: str) -> str:
    marker = "## Resources" if lang == "en" else "## 资源链接"
    idx = text.find(marker)
    if idx == -1:
        raise SystemExit(f"找不到 {marker}，无法插入系列导航：{current}")
    return text[:idx] + series_nav(current, lang) + "\n---\n\n" + text[idx:]


def yaml_str(value: str) -> str:
    """front matter 里只出现普通文案，用双引号并转义即可。"""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def front_matter(entry: tuple, lang: str) -> str:
    num, slug, title_en, title_zh, desc_en, desc_zh, tags_en, tags_zh = entry
    if lang == "en":
        title, desc, tags = title_en, desc_en, tags_en
        permalink = f"/tech/{slug}/"
        alt = f"/zh/tech/{slug}/"
    else:
        title, desc, tags = title_zh, desc_zh, tags_zh
        permalink = f"/zh/tech/{slug}/"
        alt = f"/tech/{slug}/"

    lines = [
        "---",
        "layout: tech",
        f"lang: {'en' if lang == 'en' else 'zh-Hans'}",
        f"title: {yaml_str(title)}",
        f"description: {yaml_str(desc)}",
        f"date: {DATE}",
        "author: nannan2008",
        "tags: [" + ", ".join(yaml_str(t) for t in tags) + "]",
        f"permalink: {permalink}",
        f"canonical_url: {SITE}{permalink}",
        f"alt_url: {alt}",
        "image: /assets/og-cover.png",
        "nav_section: tech",
        f"crumb_parent: {'Engineering' if lang == 'en' else '技术深度'}",
        f"crumb_parent_url: {'/tech/' if lang == 'en' else '/zh/tech/'}",
        "---",
    ]
    return "\n".join(lines)


def build() -> int:
    written = 0
    for entry in ARTICLES:
        num, slug = entry[0], entry[1]
        for lang, folder in (("en", SRC / "en"), ("zh", SRC / "zh")):
            matches = sorted(folder.glob(f"0{num}-*.md"))
            if not matches:
                raise SystemExit(f"缺源文件：{folder}/0{num}-*.md")
            src = matches[0]

            body = src.read_text(encoding="utf-8").strip()
            if body.startswith("---"):
                raise SystemExit(f"源文件已有 front matter，先确认：{src}")
            body = fix_body(body, lang, slug)
            body = insert_series(body, slug, lang)

            out_dir = ROOT / ("tech" if lang == "en" else "zh/tech")
            out_dir.mkdir(parents=True, exist_ok=True)
            out = out_dir / f"{slug}.md"
            out.write_text(front_matter(entry, lang) + "\n\n" + body + "\n", encoding="utf-8")
            written += 1
            print(f"  {out.relative_to(ROOT)}")

    # 源稿里那个重复的备份文件没有存在价值
    for bak in SRC.rglob("*.bak"):
        bak.unlink()
        print(f"  删除 {bak.relative_to(ROOT)}")

    return written


if __name__ == "__main__":
    total = build()
    print(f"done: {total} pages")
    sys.exit(0)
