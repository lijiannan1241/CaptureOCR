---
layout: zh
lang: zh-Hans
title: "用 .snipx 会话包交接截图：图、文字、坐标一起给出去"
description: "发一堆 PNG 给对方，等于让对方重新框选一遍。会话包把原图、识别文本、每行坐标与置信度、区域顺序打成一个 zip，打开就能继续干活。"
date: 2026-12-07
author: nannan2008
tags: [snipx, 交接, 会话包, 支持]
permalink: /zh/blog/session-package-snipx-handoff/
alt_url: /blog/session-package-snipx-handoff
canonical_url: https://captureocr.pages.dev/zh/blog/session-package-snipx-handoff/
image: /assets/img/blog/session-package-snipx-handoff.png
---

# 用 .snipx 会话包交接截图：图、文字、坐标一起给出去

把问题现场交给别人，最常见的做法是截几张图发过去。对方收到三张 PNG，然后开始问：这张是哪一步？你说的「第三行」是哪一行？那个数字是哪里来的？

问题不在图，在于**图里没有你的判断**。你框了哪些区域、按什么顺序、每块文字识别成了什么、哪几行你不确定——这些信息都在你脑子里，没在图里。

## 会话包里到底装了什么

`.snipx` 是一个 zip，展开是四样东西：

| 成员 | 内容 | 给谁用 |
|---|---|---|
| `session.json` | 每个区域的物理坐标、屏幕序号、缩放比；每行文字的归一化包围盒、置信度、行号；识别模式与耗时 | 要复现或写脚本的人 |
| `img/*.png` | 每个区域的原始截图，按区域号命名 | 要核对原图的人 |
| `ocr-batch.md` | Markdown 表格：编号、区域坐标、行号、置信度、文本 | 直接贴进文档或 issue |
| `ocr-batch.csv` | 同样的数据，CSV（UTF-8 BOM），列更全 | 要进 Excel 或 Python 的人 |

关键在 `session.json`。它保留了每行文字的归一化坐标 `box: [x0, y0, x1, y1]`（0~1，相对该区域图像）。这是普通截图永远给不了的信息：**这一行在区域里的哪个位置**。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/session-package-snipx-handoff.png" alt="CaptureOCR 的导出菜单与另存为对话框：文件名按命名模板生成，保存类型为 PNG" width="932" height="493" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">导出走系统「另存为」：默认目录与文件名都来自设置里的命名模板，直接回车即落在默认位置。会话包与四种导出格式共用这个对话框。</figcaption>
</figure>

## 它和「发一堆 PNG」的差别

| 信息 | 发 PNG | 发 .snipx |
|---|---|---|
| 原图 | 有 | 有 |
| 哪块是哪块、顺序如何 | 靠文件名或口头说明 | 区域编号写在 JSON 和表格里 |
| 识别文本 | 没有 | 有，且与区域一一对应 |
| 每行位置与置信度 | 没有 | 有 |
| 对方能否直接接着改 | 要重新框选 | 能，导入后就是可编辑会话 |

## 什么时候值得打包

- **跨时区交接。** 你下班，同事接手。对方不需要再问你任何关于「你框了哪里」的问题。
- **缺陷复现。** 附上会话包，对方能按坐标回到同一块界面区域，复现路径一致。
- **审计留档。** 三个月后要证明「当时看到的是这行字」，包里有原图、有识别结果、有坐标。
- **给外包或乙方。** 只给会话包，不给整个屏幕的截图，暴露面更小。

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/session-package-snipx-handoff-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/session-package-snipx-handoff.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：导出流程，从导出菜单到另存为对话框，会话包与 Markdown / CSV 走同一条路径。</figcaption>
</figure>

## 打包之前必须做的一件事

会话包里有**原图**。原图里有你没注意到的信息：窗口标题、侧边栏里的客户名、通知气泡、任务栏上的其他文件名。

如果这次交接涉及外部人员，先在应用里用马赛克或模糊工具把敏感区域盖掉，再导出会话包。注意：标注作用在导出的图片上，OCR 仍然跑在原图上——所以遮盖不会影响文字结果，但也意味着**你盖掉的内容仍然在 `ocr-batch.md` 里**。真要脱敏，遮盖之后重新识别，或者直接删掉那一行的文本。

## 接收方怎么用

1. 导入会话包，得到一个和发送方完全一样的会话：同样的区域、同样的顺序、同样的识别结果。
2. 在文本卡片里继续改字，改动随下一次导出生效。
3. 需要重新识别时点「重试失败项」或整批重识别，坐标不变，只是文字重算。
4. 处理完再把包导出一次，形成「发出 → 处理 → 回传」的闭环。

相关阅读：[用历史记录全文检索找回三个月前的截图](/zh/blog/screenshot-history-full-text-search/)、[从代码和日志截图里捞文字](/zh/blog/screenshot-code-to-text/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

