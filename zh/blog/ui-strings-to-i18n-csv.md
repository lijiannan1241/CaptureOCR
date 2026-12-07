---
layout: zh
lang: zh-Hans
title: "把界面文案批量抽成 i18n 词表：一个标签一个区域"
description: "本地化词表常常只能从截图里来：老系统、竞品、设计稿。讲清怎么一个标签框一个区域、编号怎么变成词表顺序、CSV 里哪些列真正有用。"
date: 2026-12-07
author: nannan2008
tags: [国际化, 本地化, csv, 界面文案]
permalink: /zh/blog/ui-strings-to-i18n-csv/
alt_url: /blog/ui-strings-to-i18n-csv
canonical_url: https://captureocr.pages.dev/zh/blog/ui-strings-to-i18n-csv/
image: /assets/img/blog/ui-strings-to-i18n-csv.png
---

# 把界面文案批量抽成 i18n 词表：一个标签一个区域

做本地化时，词表的来源经常不体面：一个没有源码的老系统、一个只有截图的设计稿、一个要对照的竞品界面。你能拿到的只有屏幕上的字。

这时候真正需要的不是「识别率」，而是**顺序**：界面上从上到下、从左到右的标签顺序，必须能原样落到词表里，否则翻译完还得重新对齐一遍。

## 一个标签一个区域

这是整件事唯一需要纪律的地方。把整屏框成一个大区域，识别出来的是一段连续的文本，行与行的归属丢了；一个标签框一个区域，每个区域就是词表里的一行。

- 按钮文字、菜单项、字段标签、表头——各框一个。
- 一句完整的话（比如提示语）也框一个，不要和旁边的标签合并。
- 留白不用框；框选区之间不要重叠。
- 同一屏里的顺序按你框选的顺序来，所以**从上到下、从左到右地框**。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/ui-strings-to-i18n-csv.png" alt="CaptureOCR 主窗口：左侧区域列表显示编号 1 的区域缩略图与尺寸、耗时、字符数，右侧是识别出的文本卡片" width="1300" height="770" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">左侧每个区域带编号，编号就是导出时的顺序；右侧是这次识别的文本卡片，可直接改字。</figcaption>
</figure>

## 编号如何变成词表顺序

导出的 CSV 里有两列和顺序有关：`index` 是区域编号（从 1 开始，按抽屉里的位置重排），`line_index` 是区域内部的行号。做词表时用 `index`，一个区域一行；只有当某个区域里有多行（比如一段提示语）时，才需要 `line_index` 把行拼回去。

| CSV 列 | 词表里对应什么 | 说明 |
|---|---|---|
| `index` | 行号 / 词条顺序 | 区域编号，删除或移动区域后会重排成连续值 |
| `text` | 源语言文本 | 识别结果，可在卡片里先改字 |
| `confidence` | 质量标记 | 低于 0.9 的行优先人工核对 |
| `x`, `y`, `w`, `h` | 界面位置 | 想知道这个词在界面哪个位置时有用 |
| `session_id` | 批次标识 | 同一屏的所有词条共享一个会话 ID |

## 在 Excel 里补三列，词表就能用了

1. **key 列**：给每个词条起一个稳定标识（`login.submit`、`settings.theme`）。这一列必须手工或按规则生成，工具不知道你的命名约定。
2. **译文列**：交给翻译，或者在 CAT 工具里处理。
3. **长度告警列**：用一个简单公式比较译文长度和原文长度，超过 1.6 倍标红——界面文案最常见的返工原因是译文放不下。

```excel
=IF(LEN(C2)>LEN(B2)*1.6,"太长","OK")
```

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/ui-strings-to-i18n-csv-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/ui-strings-to-i18n-csv.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：在主窗口里框选、识别、查看区域列表与文本卡片，区域编号即导出顺序。</figcaption>
</figure>

## 它做不到的三件事

- **不判断控件类型。** 它不知道哪一行是按钮、哪一行是标题。控件类型要你在词表里补一列。
- **不还原界面结构。** 它给的是平铺的文本行，不是控件树。层级关系要人工标注。
- **不处理占位符。** 界面上的 `%s`、`{0}`、Vue 风格的双花括号占位符会被当成普通字符识别，且容易错。含占位符的文案建议手工录入。

## 顺手能做的两件事

第一，用「复制全部」把整批文本一次拿走，粘进一个 txt 做初筛；第二，把这次会话导出成 `.snipx` 存进项目仓库——半年后有人问「这个词当初在界面哪里」，包里有原图和坐标，不用重截。

相关阅读：[用会话包交接截图](/zh/blog/session-package-snipx-handoff/)、[从代码和日志截图里捞文字](/zh/blog/screenshot-code-to-text/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

