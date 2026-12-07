---
layout: zh
lang: zh-Hans
title: "极速模式还是精准模式：6.6 MB 与 30 MB 模型怎么选"
description: "两个档位的实测差距是 0.45 个百分点准确率和 3 倍延迟。讲清什么时候这 0.45 值得等、内存怎么算、以及为什么窄长截图会慢 8.9 倍。"
date: 2026-12-07
author: nannan2008
tags: [pp-ocrv6, 模型档位, 识别模式, 性能]
permalink: /zh/blog/fast-vs-accurate-ocr-mode/
alt_url: /blog/fast-vs-accurate-ocr-mode
canonical_url: https://captureocr.pages.dev/zh/blog/fast-vs-accurate-ocr-mode/
image: /assets/img/blog/fast-vs-accurate-ocr-mode.png
---

# 极速模式还是精准模式：6.6 MB 与 30 MB 模型怎么选

设置里只有一个下拉框：「默认模式：极速 / 精准」。看起来是个偏好设置，实际上是在两个模型之间做选择——它们的大小差 4.5 倍，延迟差 3 倍，准确率差 0.45 个百分点。

这篇给的是实测数字和判断依据，不是「看你喜好」。

## 两个档位的硬指标

| 指标 | 极速（tiny） | 精准（small） |
|---|---|---|
| 模型体积 | 6.61 MB，随安装包提供 | 29.79 MB，首次切换时下载 |
| 平均单区域延迟 | 约 79 ms | 约 258 ms |
| P95 延迟 | 约 144 ms | 约 471 ms |
| 字符准确率（合成回测） | 99.24% | 99.69% |
| 加载时间 | 约 1.3 s | 约 1.1 s |
| 离线可用 | 装完即可用 | 首次下载后永久离线 |

0.45 个百分点听起来可以忽略。换算一下：一屏 500 个字符，极速模式平均错 3.8 个，精准模式错 1.6 个。差 2 个字符——对一段散文无所谓，对一行代码可能就是编译失败。

## 内存这件事比体积更反直觉

模型文件 6.6 MB，但加载后的会话占用远不止。实测：`onnxruntime` 与推理库本身约 24 MB，tiny 的会话增量约 48.3 MB，small 约 41.8 MB。也就是说小模型文件不一定占更少内存，因为 ONNX Runtime 的图和内存池才是大头。

真正拉开差距的是**闲置卸载**：切走 5 秒后释放会话，small 能回收 36.8 MB（88%），tiny 只回收 4.1 MB（8%）。所以常驻内存这件事，tiny 更稳定，small 更依赖卸载机制。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/fast-vs-accurate-ocr-mode.png" alt="CaptureOCR 设置窗口的 OCR 页：默认模式下拉框、自动识别与自动复制、闲置卸载、推理线程、最大边长，下方是三个模型文件与下载、从文件夹导入按钮" width="1045" height="715" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">OCR 页同时管两件事：默认档位（下拉框）与模型文件（tiny 已随包、small 与 medium 可下载或从文件夹导入）。</figcaption>
</figure>

## 什么时候值得切精准

| 输入特征 | 建议档位 | 原因 |
|---|---|---|
| 小字号、细笔画 | 精准 | 0.45 个百分点集中体现在这类图上 |
| 代码、公式、符号密集 | 精准 | 错一个字符代价高 |
| 中文生僻字、繁体 | 精准 | 小模型对低频字形更稳 |
| 长图（切片后多片） | 精准 | 每片都可能出错，误差会累积 |
| 批量扫读、只看大意 | 极速 | 79 ms 换来接近实时的体验 |
| 笔记本电池模式 | 极速 | 3 倍延迟意味着 3 倍 CPU 时间 |

## 一个已经修掉的性能陷阱

早期版本沿用 PaddleOCR 的默认检测参数 `limit_type=min`：它会把窄长截图（比如 740×92 的一行文字）的短边放大到 736 像素，实际送进模型的图变成 5920×736。结果是又慢又糊——延迟 738.9 ms，准确率反而只有 98.59%。

改成 `limit_type=max`（只缩不放）之后，同一张图延迟 85.2 ms、准确率 99.86%。**快 8.9 倍，同时更准**。这类参数错误的特征就是「两个指标同时变差」，遇到就该怀疑预处理而不是模型。

## 长图为什么不能整幅缩放

把一张 500×5550 的长图整幅缩到长边 1600，宽度只剩 144 像素，小字全糊。正确做法是竖向切片：每片 1600 像素、相邻片重叠 64 像素，识别后按「核心带」归属行、去重并重排。切片数是内部行为，导出结果里行序仍然连续。

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/fast-vs-accurate-ocr-mode-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/fast-vs-accurate-ocr-mode.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：设置窗口与主窗口的配合，切档位后识别行为随之改变。</figcaption>
</figure>

## 怎么改

1. 设置 → OCR → 默认模式，选「精准模式」。
2. 首次切换会下载约 30 MB 的 small 模型；内网机器可以用「从文件夹导入」离线装载。
3. 不需要时切回极速模式，闲置 5 秒后 small 会话会被卸载，内存回落到 tiny 水平。
4. 只对个别区域要求高时，不用改默认值——识别完看置信度，对低分区域单独重识别一次即可。

相关阅读：[从代码和日志截图里捞文字](/zh/blog/screenshot-code-to-text/)、[125% 缩放与多显示器下的坐标问题](/zh/blog/multi-monitor-dpi-ocr/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

