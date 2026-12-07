---
layout: zh
lang: zh-Hans
title: "125% 缩放、多显示器下截图 OCR 为什么会错位"
description: "同一块界面在 100% 和 150% 缩放下，截图坐标差了 1.5 倍。讲清逻辑像素与物理像素的分界、多屏不同缩放比怎么处理，以及导出的坐标该怎么换算。"
date: 2026-12-07
author: nannan2008
tags: [dpi缩放, 多显示器, 坐标, windows]
permalink: /zh/blog/multi-monitor-dpi-ocr/
alt_url: /blog/multi-monitor-dpi-ocr
canonical_url: https://captureocr.pages.dev/zh/blog/multi-monitor-dpi-ocr/
image: /assets/img/blog/multi-monitor-dpi-ocr.png
---

# 125% 缩放、多显示器下截图 OCR 为什么会错位

「同一台机器，截图坐标对不上」几乎总是一个原因：**逻辑像素和物理像素不是一回事**。Windows 的显示缩放设成 125%，界面按逻辑像素排布，屏幕按物理像素发光，两者差 1.25 倍。

这个差别平时感觉不到，一旦你要用坐标做点什么——和自动化脚本对齐、按坐标回看原图、把多块屏幕的截图拼在一起——就会立刻显形。

## 两个坐标系，一条分界线

| 坐标系 | 谁在用 | 125% 缩放下的表现 |
|---|---|---|
| 逻辑像素（DIP） | Qt 界面、窗口位置、鼠标事件 | 100×100 的按钮仍然是 100×100 |
| 物理像素 | 屏幕抓取、图像文件、像素级比较 | 同一个按钮是 125×125 |

截图工具走的是物理像素这条路：抓屏 API 拿到的是显卡帧缓冲，按物理像素计数。所以 125% 缩放下截出来的图比界面「看起来」更大，文字也更清晰——这对 OCR 是好事，同样的字形多了 25% 的像素。

代价是坐标的含义变了。导出的 `x, y, w, h` 是物理像素，把它当成逻辑像素去和界面元素比对，就会差 1.25 倍。

## 多显示器：每块屏幕的缩放比可以不同

笔记本内屏 150%、外接显示器 100%，是极常见的组合。这时候「屏幕上第 300 个像素」这句话没有意义，必须说清楚是**哪块屏幕的第 300 个像素**。

所以每个区域除了坐标，还记录了屏幕序号与缩放比。会话包的 `session.json` 里能直接看到：

```json
{
  "index": 1,
  "rect_phys": [120, 240, 800, 90],
  "screen_index": 1,
  "dpr": 1.5,
  "image_path": "img/001.png"
}
```

`rect_phys` 是物理像素；`screen_index` 说明它来自第二块屏幕（从 0 开始数）；`dpr` 是这块屏幕的缩放比。把 `rect_phys` 除以 `dpr`，才得到这块屏幕的逻辑坐标。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/multi-monitor-dpi-ocr.png" alt="CaptureOCR 文本卡片顶部显示区域编号、置信度、耗时、字符数与 1355×816 px 的物理像素尺寸" width="1083" height="234" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">文本卡片顶部那行 <code>1355×816 px</code> 是物理像素尺寸，不是逻辑像素。125% 缩放下，它比界面上看到的区域大 1.25 倍。</figcaption>
</figure>

## 三个具体的影响

1. **坐标换算。** 用导出的坐标去点 UI 自动化工具里的元素，要先把物理坐标除以 `dpr`。方向搞反，误差会放大成 1.5 倍以上，点不中。
2. **跨屏区域。** 一个区域只属于一块屏幕。拖框时跨过了屏幕边界，框到的是主屏那一部分，另一块屏的内容不会进来。跨屏要分成两个区域。
3. **图像拼接。** 两块屏幕缩放比不同时，同一段文字在两块屏上的物理像素数不一样，拼图会出现字大小不一致。这是物理现实，不是工具缺陷。

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/multi-monitor-dpi-ocr-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/multi-monitor-dpi-ocr.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：从主窗口发起捕获，区域进入列表后显示尺寸与识别耗时。</figcaption>
</figure>

## 什么时候该关心这件事

| 你要做的事 | 要不要管 DPI | 原因 |
|---|---|---|
| 只是把文字抠出来粘进文档 | 不用 | 文字本身与坐标无关 |
| 按坐标回原图核对某一行 | 要 | 坐标是物理像素，原图也是 |
| 把坐标喂给 UI 自动化脚本 | 要 | 脚本多用逻辑像素，必须除以 dpr |
| 多屏截图拼成一张长图 | 要 | 缩放比不同会导致字号不一致 |
| 做像素级视觉回归 | 要 | 基准图和被测图必须同一 dpr |

## 一个更稳的做法

如果工作流对坐标敏感，把主屏缩放固定在一个值（100% 或 125%），并且在脚本里读会话包的 `dpr` 而不是写死。写死 1.25 的脚本，换一台 150% 的机器就会全线错位。

相关阅读：[延迟截图抓菜单和悬停提示](/zh/blog/delayed-capture-context-menus/)、[用会话包交接截图](/zh/blog/session-package-snipx-handoff/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

