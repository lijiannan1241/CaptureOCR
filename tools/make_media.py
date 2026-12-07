"""为新增文章生产配图与演示视频。

配图 = 从产品真实截图裁出的一块可读区域（宽度 ≤ 1300，避免在 820px 正文里糊掉）。
视频 = 预告片实拍片段 + 该主题截图，各 3.6 秒，交叉淡入（xfade）合成 6.6 秒，
       去音轨、1280x720，配一张 poster 封面。

用法：
    python tools/make_media.py            # 全量重建
    python tools/make_media.py og-image-batch ...   # 只重建指定 slug

注意：PATH 上的 ffmpeg 是 2018 年构建，没有 xfade / zoompan，所以下面显式去找
WinGet 装的 9.1 full build。
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "assets" / "shots"
TRAILER = ROOT / "assets" / "videos" / "capture_01_1080p.mp4"
OUT_IMG = ROOT / "assets" / "img" / "blog"
OUT_VID = ROOT / "assets" / "videos" / "blog"

# 源截图。全部是产品真机截图（英文界面）。
HERO = SHOTS / "01-hero.png"           # 1566x941  主窗口 + 区域抽屉 + 图像页
REGIONS = SHOTS / "02-regions.png"     # 1586x939  区域列表 + 文本卡片
EXPORT = SHOTS / "03-export.png"       # 1566x944  另存为对话框 + 导出菜单
ANNOT = SHOTS / "04-annotate-beautify.png"  # 1568x945  标注工具栏 + 标注后的文本
HISTORY = ROOT / "pic3.PNG"            # 899x684   历史记录（全文检索）
SET_GENERAL = ROOT / "pic4.PNG"        # 1057x836  设置·通用（延迟截图）
SET_OCR = ROOT / "pic5.PNG"            # 1052x825  设置·OCR（档位与模型文件）
SET_OUTPUT = ROOT / "pic6.PNG"         # 1070x837  设置·输出（命名模板）

# slug -> (源图, "宽:高:x:y" 裁剪框)
FIGURES: dict[str, tuple[Path, str]] = {
    # A 开发与技术支持
    "screenshot-code-to-text": (ANNOT, "1003:552:522:261"),
    "screenshot-history-full-text-search": (HISTORY, "875:145:10:45"),
    "session-package-snipx-handoff": (EXPORT, "932:493:460:261"),
    # B 文档与内容制作
    "beautify-screenshot-for-docs": (ANNOT, "1102:496:436:128"),
    "delayed-capture-context-menus": (SET_GENERAL, "1035:290:0:60"),
    "ui-strings-to-i18n-csv": (REGIONS, "1586:939:0:0"),
    # C 环境适配与产出管理
    "multi-monitor-dpi-ocr": (REGIONS, "1083:234:466:205"),
    "fast-vs-accurate-ocr-mode": (SET_OCR, "1045:715:0:55"),
    "capture-filename-template": (SET_OUTPUT, "1060:325:0:55"),
}

# slug -> (预告片起点秒, 主题截图)。截图那一段用全图，推近时看得见窗口上下文。
CLIPS: dict[str, tuple[float, Path]] = {
    "screenshot-code-to-text": (32.0, ANNOT),
    "screenshot-history-full-text-search": (4.0, HISTORY),
    "session-package-snipx-handoff": (98.0, EXPORT),
    "beautify-screenshot-for-docs": (54.0, ANNOT),
    "delayed-capture-context-menus": (14.0, SET_GENERAL),
    "ui-strings-to-i18n-csv": (78.0, REGIONS),
    "multi-monitor-dpi-ocr": (2.0, REGIONS),
    "fast-vs-accurate-ocr-mode": (120.0, SET_OCR),
    "capture-filename-template": (110.0, SET_OUTPUT),
}


def ffmpeg() -> str:
    base = Path("C:/Users/cdljn/AppData/Local/Microsoft/WinGet/Packages")
    for path in sorted(base.glob("Gyan.FFmpeg*/ffmpeg*/bin/ffmpeg.exe")):
        return str(path)
    return "ffmpeg"


FFMPEG = ffmpeg()
HALF = 3.6          # 每段时长（秒）
XFADE = 0.6         # 交叉淡入时长（秒）


def run(args: list[str]) -> None:
    proc = subprocess.run(args, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed:\n{' '.join(args)}\n{proc.stderr[-2000:]}")


def figure(slug: str, src: Path, box: str) -> Path:
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    dest = OUT_IMG / f"{slug}.png"
    run([FFMPEG, "-y", "-v", "error", "-i", str(src),
         "-vf", f"crop={box},scale='min(1300,iw)':-1:flags=lanczos",
         "-frames:v", "1", str(dest)])
    return dest


def video(slug: str, start: float, still: Path) -> tuple[Path, Path]:
    OUT_VID.mkdir(parents=True, exist_ok=True)
    dest = OUT_VID / f"{slug}.mp4"
    poster = OUT_VID / f"{slug}-poster.jpg"
    frames = int(HALF * 25)
    prep = ("scale=1216:684:force_original_aspect_ratio=decrease,"
            "pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x0b1220,setsar=1")
    zoom = ("zoompan=z='min(1.0+0.0016*on,1.06)':x='iw/2-(iw/zoom/2)':"
            "y='ih/2-(ih/zoom/2)':d={d}:s=1280x720:fps=25")
    graph = (
        # -ss 已经定位到起点，这里只截时长；再 trim(start=…) 会二次偏移，把第一段削短。
        f"[0:v]trim=duration={HALF},setpts=PTS-STARTPTS,{prep},"
        f"{zoom.format(d=frames)}[a];"
        f"[1:v]{prep},{zoom.format(d=frames)},trim=duration={HALF}[b];"
        f"[a][b]xfade=transition=fade:duration={XFADE}:offset={HALF - XFADE},"
        "format=yuv420p[v]"
    )
    run([FFMPEG, "-y", "-v", "error",
         "-ss", str(start), "-t", str(HALF + 1), "-i", str(TRAILER),
         "-loop", "1", "-t", str(HALF), "-i", str(still),
         "-filter_complex", graph, "-map", "[v]", "-an",
         "-c:v", "libx264", "-preset", "slow", "-crf", "30",
         "-movflags", "+faststart", str(dest)])
    # 输出 JPEG 必须显式转 yuvj420p：源是 limited-range yuv420p，mjpeg 编码器不收。
    run([FFMPEG, "-y", "-v", "error", "-ss", str(HALF + 0.4), "-i", str(dest),
         "-frames:v", "1", "-pix_fmt", "yuvj420p", "-q:v", "4", str(poster)])
    return dest, poster


def main(argv: list[str]) -> int:
    if not shutil.which(FFMPEG) and not Path(FFMPEG).exists():
        raise SystemExit("ffmpeg not found")
    only = set(argv)
    for slug, (src, box) in FIGURES.items():
        if only and slug not in only:
            continue
        fig = figure(slug, src, box)
        start, still = CLIPS[slug]
        vid, poster = video(slug, start, still)
        print(f"{slug:38s} fig={fig.stat().st_size // 1024:5d}KB "
              f"vid={vid.stat().st_size // 1024:5d}KB "
              f"poster={poster.stat().st_size // 1024:4d}KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
