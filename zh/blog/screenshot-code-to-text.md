---
layout: zh
lang: zh-Hans
title: "从代码和日志截图里捞文字：哪些字符一定会错，怎么校对"
description: "文章截图错两个字还能读，代码错两个字符就编译不过。这篇讲清等宽字体下哪些字符族必然出错、三件能提高正确率的事，以及怎么用会话包里的坐标把缩进还原回来。"
date: 2026-12-07
author: nannan2008
tags: [截图ocr, 代码, 日志, 校对]
permalink: /zh/blog/screenshot-code-to-text/
alt_url: /blog/screenshot-code-to-text
canonical_url: https://captureocr.pages.dev/zh/blog/screenshot-code-to-text/
image: /assets/img/blog/screenshot-code-to-text.png
---

# 从代码和日志截图里捞文字：哪些字符一定会错，怎么校对

把一段报错、一屏日志、一个配置片段截成图，再把它变回能粘进编辑器的文本——这是截图 OCR 最实用、也最容易翻车的场景。文章截图错两个字还能读，代码错两个字符就编译不过。

这篇只讲三件事：哪些错误是必然的，哪些是可以避免的，以及缩进丢了以后怎么找回来。

## 为什么代码截图比正文截图难

- **符号密度高。** 一行 80 个字符里可能有一半是括号、点号、下划线、引号。每一个都是独立字形，错一个就断。
- **等宽字体在小字号下把相似字形糊平。** `l`、`I`、`1` 在等宽字体里宽度一样，12px 下笔画数差异被抗锯齿吃掉。
- **缩进是空白。** OCR 只认字形，空白不产生字形，所以缩进天然不进结果。
- **行号常被一起框进去。** 框选区稍微往左一点，每行前面就多一列数字，粘进编辑器要逐行删。

| 难点 | 后果 | 能不能避免 |
|---|---|---|
| 符号密集 | 括号、引号错位，语法直接报错 | 能：放大字号后再截，或切精准模式 |
| 字形相似 | l/I/1、O/0 互换 | 只能减轻：校对时按字符族批量查 |
| 缩进丢失 | 代码块粘进去全部顶格 | 能：从会话包的坐标还原（见下文） |
| 行号混入 | 每行多一个数字 | 能：框选时避开行号列 |

## 一定会错的字符族

下面这些不是偶发错误，是这套识别流程的结构性弱点。知道它们在哪，校对就有顺序。

| 字符族 | 常见误识 | 原因 |
|---|---|---|
| l / I / 1 | 三者互换 | 等宽字体下宽度相同，小字号笔画差异消失 |
| O / 0 | 互换 | 0 的斜杠或内部点被抗锯齿抹掉 |
| rn / m | 互认 | 相邻字符笔画粘连 |
| {} [] () | 半边丢失 | 括号顶底笔画细，二值化时断线 |
| _ / - | 互换 | 都贴在基线上，高度接近 |
| 全角 / 半角标点 | 混淆 | 中文输入法环境下的常见残留 |
| 形近汉字 | 如「己 / 已 / 巳」 | 中文注释里的高频错误 |

## 三件真的能提高正确率的事

1. **先放大，再截图。** OCR 吃的是像素。把编辑器字号从 12px 调到 16px，或者在 125% 缩放下截图，送进模型的字形就多出三成像素。这一步的收益比换任何模式都大。
2. **别把行号框进去。** 一个区域只框代码正文。行号列在导出里就是每行开头多出来的数字，删起来比重框一次贵得多。
3. **切精准模式。** 精准模式用 30 MB 的 small 模型，实测字符准确率 99.69%，极速模式 99.24%；代价是单区域延迟从约 79 ms 涨到约 258 ms。几行代码值得多等 0.2 秒。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/screenshot-code-to-text.png" alt="CaptureOCR 的文本卡片显示识别结果，命中的行被高亮和圈注，可以直接在卡片里改字" width="1003" height="552" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">识别结果落在一张可编辑的文本卡片上：先圈出可疑行，再在卡片里直接改字，改完的文字会随导出生效。</figcaption>
</figure>

## 缩进怎么找回来

Markdown 和 CSV 导出里只有**区域**坐标，没有每一行的坐标，所以缩进在表格里是丢的。但会话包 `.snipx` 里不是：它是个 zip，`session.json` 保留了每一行的归一化包围盒 `box: [x0, y0, x1, y1]`（0~1，相对该区域图像），`x0` 就是这行文字相对左边的位置。

换句话说，缩进没有被识别，但它被记录下来了。等宽字体下，把 `x0` 乘以区域宽度、再除以字符宽度，就是这行的空格数：

```python
import json, zipfile
from pathlib import Path

# .snipx 就是 zip：session.json + img/*.png + ocr-batch.md + ocr-batch.csv
with zipfile.ZipFile("handover.snipx") as zf:
    session = json.loads(zf.read("session.json"))

CHAR_W = 8.4  # 等宽字体 14px 下的单字符宽度，按你的截图实测调整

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

两个注意点：中文注释是全角字符，会把 `x0 / CHAR_W` 的估算拉偏，遇到含中文的行要单独处理；另外这段只还原了行首缩进，行内对齐（比如连续的赋值号）仍然要手工调。

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/screenshot-code-to-text-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/screenshot-code-to-text.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：框选一段文字 → 批量识别 → 结果进入文本卡片，可直接编辑后导出。</figcaption>
</figure>

## 校对按这个顺序做

1. **先看置信度最低的 10%。** CSV 里 `confidence` 升序排一下，最低的几行就是最可能出错的地方。
2. **先修符号，再修标识符。** 括号、引号、运算符错了会直接导致语法错误，变量名错了通常只是逻辑错——先解决会让程序跑不起来的那类。
3. **缩进统一用脚本处理。** 手工补缩进是最容易出错的一步，一次跑完。
4. **最后交给编译器或 linter。** 让它替你找剩下的问题，比肉眼扫快得多。

## 不该用它做的事

- **整文件代码转文本。** 文件就在磁盘上，读文件比截图识别准确一万倍。
- **从手机拍的代码照片里提文本。** 这是文档扫描的活，不是截图工具的活。
- **指望保留语法高亮。** 导出是纯文本，颜色不在里面。
- **指望它理解语义。** 它给的是字符，不是 AST。

相关阅读：[把界面文案批量抽成 i18n 词表](/zh/blog/ui-strings-to-i18n-csv/)、[用会话包交接截图](/zh/blog/session-package-snipx-handoff/)、[极速模式还是精准模式](/zh/blog/fast-vs-accurate-ocr-mode/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

