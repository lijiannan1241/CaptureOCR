---
layout: zh
lang: zh-Hans
title: "截图文件命名模板：别再手工改 Snip_2026…png"
description: "默认文件名是时间戳，三天后没人知道哪张是哪张。讲清七个占位符各自输出什么、模板怎么校验、重名怎么处理，以及三套按场景可用的模板。"
date: 2026-12-07
author: nannan2008
tags: [命名模板, 文件归档, 设置, 工作流]
permalink: /zh/blog/capture-filename-template/
alt_url: /blog/capture-filename-template
canonical_url: https://captureocr.pages.dev/zh/blog/capture-filename-template/
image: /assets/img/blog/capture-filename-template.png
---

# 截图文件命名模板：别再手工改 Snip_2026…png

截图默认叫 `Snip_20261020_143557.png`。当天还能靠时间顺序认出哪张是哪张，三天后文件名就只剩时间信息——而时间恰恰是你最不需要的检索维度。

命名模板解决的是这个问题：让文件名带上**你会用来找它的那个维度**。

## 七个占位符，各自输出什么

| 占位符 | 输出 | 例子 |
|---|---|---|
| `{yyyy}` | 四位年份 | 2026 |
| `{MM}` | 两位月份 | 12 |
| `{dd}` | 两位日期 | 07 |
| `{HH}` | 两位小时（24 小时制） | 14 |
| `{mm}` | 两位分钟 | 35 |
| `{ss}` | 两位秒 | 57 |
| `{index}` | 区域编号 | 3 |

默认模板是 `Snip_{yyyy}{MM}{dd}_{HH}{mm}{ss}`。代码里还接受 `{app}`（当前前台应用名）与 `{mode}`（识别模式），这两个不在设置页的提示文字里，但模板校验会放行。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/capture-filename-template.png" alt="CaptureOCR 设置窗口的输出页：保存文件夹、文件名模板、可用占位符提示、PNG 压缩级别、保存后复制图片到剪贴板" width="1060" height="325" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">输出页：保存目录、命名模板、PNG 压缩级别（默认 6）与「保存后复制到剪贴板」。模板下方会列出可用占位符。</figcaption>
</figure>

## 模板是会被校验的

不是随便填。保存时模板要过四道检查，任何一道不过就拒绝保存并提示原因：

- 不能为空，长度不超过 200 字符。
- 不能包含路径分隔符（`/` 或 `\`）——目录用「保存文件夹」设，不要塞进文件名。
- 不能出现未定义的占位符，比如 `{yy}`、`{date}`，会直接报错。
- 渲染后的文件名会做 Windows 合法性清理：非法字符换成下划线、去掉结尾的点、避开 `CON`、`NUL` 这类保留名，最长 180 字符。

## 重名怎么处理

同一秒内截两张图，模板渲染出同一个名字。这时不会覆盖，也不会报错，而是在后面加序号：`name.png` → `name_1.png` → `name_2.png`，最多试 1000 次。所以 `{ss}` 精度不够时也不会丢文件，只是名字变长了一点。

## 三套按场景的模板

| 场景 | 模板 | 得到的文件名 |
|---|---|---|
| 写文档、按天归档 | `Doc_{yyyy}{MM}{dd}_{index}` | `Doc_20261207_1.png` |
| 按应用分（配合保存目录） | `{app}_{yyyy}{MM}{dd}_{HH}{mm}` | `Code_20261207_1435.png` |
| 流程截图、要按步骤看 | `Step_{index}_{yyyy}{MM}{dd}` | `Step_3_20261207.png` |
| 只要时间顺序 | `Snip_{yyyy}{MM}{dd}_{HH}{mm}{ss}` | `Snip_20261207_143557.png`（默认） |

第一套最实用：日期在前保证按文件名排序就是时间顺序，`{index}` 在同一批里递增，天然对应操作步骤。

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/capture-filename-template-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/capture-filename-template.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：导出到另存为对话框，默认文件名来自命名模板，直接回车即按模板落盘。</figcaption>
</figure>

## 顺手改掉的两个默认值

- **PNG 压缩级别。** 默认 6，是速度与体积的折中。纯文字截图用 9 能再小一点，代价是保存时多几十毫秒；要极快落盘就降到 3。
- **保存后复制到剪贴板。** 默认关闭。如果你的流程是「截完直接粘进 IM」，打开它，省掉一次 Ctrl+V 之前的 Ctrl+C。

## 为什么文件名值得认真设一次

因为它是唯一一个**不需要打开文件就能用的检索维度**。截图工具的历史检索能按内容找，但那只覆盖识别过的图；文件夹里的 PNG，搜索引擎只认文件名。

设一次模板，后面几百张图都受益。这是投入产出比最高的一次设置。

相关阅读：[截图历史记录全文检索](/zh/blog/screenshot-history-full-text-search/)、[用会话包交接截图](/zh/blog/session-package-snipx-handoff/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

