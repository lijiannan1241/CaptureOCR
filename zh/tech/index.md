---
layout: tech
lang: zh-Hans
title: "技术深度：CaptureOCR 是怎么做出来的"
description: "五篇工程深度文：本地优先架构、PP-OCRv6 与 ONNX Runtime 集成、多区域捕获与 DPI、行签名滚动拼接、导出与会话包格式。"
author: nannan2008
tags: ["技术深度", "架构", "ONNX", "Windows"]
permalink: /zh/tech/
canonical_url: https://captureocr.pages.dev/zh/tech/
alt_url: /tech/
image: /assets/og-cover.png
nav_section: tech
---

# 技术深度

产品页讲按钮做什么，这一组讲按钮后面发生了什么：进程怎么分、每个设计背后的实测数字、以及这套做法在哪里会失效。写给两类人——评估这项技术能不能用的开发者，以及想搞清楚「本地 OCR 到底能不能托付截图」的人。

五篇，每篇大约 20 分钟，讲的是同一个 Windows 应用。

---

## 系列篇目

### 1. [架构：一个本地优先的 Windows OCR 应用怎么搭](/zh/tech/architecture-local-first-ocr-app/)

PySide6 外壳、单个 OCR 工作线程、两档模型策略、长图切片识别，以及每个选择在延迟和内存上的代价。给的是实测数字，不是设计目标。

### 2. [PP-OCRv6 与 ONNX Runtime 集成](/zh/tech/pp-ocrv6-onnx-runtime-integration/)

时间到底花在哪。会话配置、比调模型更有效的那个检测参数（`limit_type=max`）、tiny 与 small 两档模型怎么加载和卸载，以及最费时间的几个坑。

### 3. [多区域捕获与 DPI 处理](/zh/tech/multi-region-capture-dpi-windows/)

125% 缩放下坐标为什么会飘：逻辑像素与物理像素的分界、从选择到捕获的流水线、跨两块不同缩放比的显示器选区、稳定区域身份，以及一个上线前就该知道的窗口边框偏移 bug。

### 4. [滚动捕获：行签名拼接](/zh/tech/scrolling-capture-row-signature-stitching/)

两帧互不包含时，`cv2.matchTemplate` 就是错的工具。一维行签名、平均绝对差位移搜索、为什么 32 个列桶能止住周期性文字的行距混叠、吸顶元素容错，以及防止 999 帧吃满内存的上限。

### 5. [导出系统：Markdown、CSV 与 `.snipx` 会话包](/zh/tech/export-system-markdown-csv-session-package/)

让输出能进入下一个工具。会话数据模型、每种格式保留了什么丢掉了什么、可往返的会话包，以及为什么表格回来的是带坐标的行，而不是重建的网格。

---

## 刻意没写的部分

- **不做表格重建。** 合并单元格与列推断需要版面分析，现在的流水线是逐行、可预期的。第 5 篇解释了这个取舍。
- **没有云端链路。** 没有服务端可讲。识别在设备上跑，唯一的网络请求是一次性下载更大的那个模型。
- **没有跑分排行。** 性能数字来自这个应用在特定硬件上的自测，不是各家 OCR 引擎的横向评测。

---

## 接下来看什么

- [博客](/zh/blog/) 讲用户侧：工作流、对比、以及日常用起来会撞到的边界。
- [定价页](/zh/pricing/) 有授权条款，[微软商店页面](https://apps.microsoft.com/detail/9pbp8vbg4rj1?hl=zh-CN&gl=CN) 有你所在地区的实时价格。
- 问题和 bug 请提到 [issue 区](https://github.com/lijiannan1241/CaptureOCR/issues)。
