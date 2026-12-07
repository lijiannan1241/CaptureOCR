#!/usr/bin/env python3
"""Render 1200x630 Open Graph cards for articles that have no illustration.

Each card is plain HTML rendered by headless Edge, so the output uses the same
system fonts as the site and needs no image library. Existing files are
overwritten, which keeps the script safe to re-run.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "blog"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

TEMPLATE = """<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><style>
  *{{margin:0;padding:0;box-sizing:border-box}}
  body{{width:1200px;height:630px;background:#fafafa;color:#101726;
        font-family:"Segoe UI","Microsoft YaHei",system-ui,sans-serif;
        position:relative;overflow:hidden}}
  .bar{{position:absolute;top:0;left:0;right:0;height:8px;background:#2563eb}}
  .wrap{{height:100%;padding:64px 76px 56px;display:flex;flex-direction:column}}
  .brand{{display:flex;align-items:center;gap:14px}}
  .mark{{width:46px;height:46px;border-radius:11px;background:#2563eb;color:#fff;
         display:flex;align-items:center;justify-content:center;
         font-size:23px;font-weight:600;letter-spacing:-.5px}}
  .name{{font-size:25px;font-weight:600;letter-spacing:-.4px}}
  h1{{font-size:{size}px;line-height:1.2;font-weight:600;letter-spacing:-1.1px;
      margin:auto 0;max-width:1010px}}
  .foot{{margin-top:auto;display:flex;align-items:center;gap:14px;
         font-size:20px;color:#4a5568}}
  .pill{{background:#2563eb;color:#fff;padding:7px 18px;border-radius:99px;
         font-size:17px;font-weight:500}}
  .dot{{width:5px;height:5px;border-radius:50%;background:#c3c9d4}}
</style></head><body>
  <div class="bar"></div>
  <div class="wrap">
    <div class="brand"><div class="mark">C</div><div class="name">CaptureOCR</div></div>
    <h1 id="t">{title}</h1>
    <div class="foot">
      <span class="pill">{pill}</span>
      <span class="dot"></span>
      <span>captureocr.pages.dev</span>
    </div>
  </div>
<script>
  const h=document.getElementById('t');let s={size};
  while(h.scrollHeight>300&&s>34){{s-=2;h.style.fontSize=s+'px'}}
</script>
</body></html>"""


def read_meta(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.search(r'^title:\s*"?(.*?)"?\s*$', text, re.M)
    title = m.group(1) if m else path.stem
    return title, text


def render(html: str, out: Path, workdir: Path, tag: str) -> bool:
    src = workdir / f"{tag}.html"
    src.write_text(html, encoding="utf-8")
    if out.exists():
        out.unlink()
    for attempt in range(3):
        profile = workdir / f"profile_{tag}_{attempt}"
        cmd = [
            EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--no-first-run", "--no-default-browser-check",
            f"--user-data-dir={profile}",
            "--window-size=1200,630",
            "--virtual-time-budget=1500",
            f"--screenshot={out}",
            src.as_uri(),
        ]
        subprocess.run(cmd, capture_output=True, timeout=60)
        # Edge returns from the launcher before the renderer writes the file
        for _ in range(48):
            if out.exists() and out.stat().st_size > 8000:
                return True
            time.sleep(0.25)
    return False

def main() -> None:
    targets: list[tuple[Path, str, str]] = []
    for p in sorted((ROOT / "blog").glob("*.md")):
        if p.stem == "index":
            continue
        title, text = read_meta(p)
        if not re.search(r"^image:", text, re.M):
            targets.append((p, title, "Guide"))
    for p in sorted((ROOT / "zh" / "blog").glob("*.md")):
        if p.stem == "index":
            continue
        title, text = read_meta(p)
        if not re.search(r"^image:", text, re.M):
            targets.append((p, title, "指南"))

    print(f"{len(targets)} cards to render")
    ok = 0
    workdir = Path(r"D:\tmp\ogwork")
    workdir.mkdir(parents=True, exist_ok=True)
    force = "--force" in sys.argv
    for path, title, pill in targets:
        out = OUT / f"{path.stem}.png"
        if not force and out.exists() and out.stat().st_size > 8000:
            ok += 1
            continue
        lang = "zh-Hans" if "zh" in path.parts else "en"
        size = 56 if len(title) < 62 else 48
        html = TEMPLATE.format(
            lang=lang, title=title.replace("&", "&amp;").replace("<", "&lt;"),
            pill=pill, size=size,
        )
        if render(html, out, workdir, path.stem):
            ok += 1
            print(f"  ok   {out.name}")
        else:
            print(f"  FAIL {out.name}")
    print(f"{ok}/{len(targets)} rendered")
    if ok != len(targets):
        sys.exit(1)


if __name__ == "__main__":
    main()
