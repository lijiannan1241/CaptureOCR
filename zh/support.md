---
layout: zh
lang: zh-Hans
title: "帮助与支持"
description: "CaptureOCR 帮助中心：常见问题、OCR 识别不准／快捷键／CSV 导出的排查步骤，以及如何提交问题。应用完全离线运行。"
permalink: /zh/support/
alt_url: /support/
canonical_url: https://captureocr.pages.dev/zh/support/
---

# 帮助与支持

CaptureOCR 完全在你的设备上运行，截图和识别文字都不会上传。这页汇总了最常见的问题和排查步骤。如果这里没有答案，请到 [GitHub Issues](https://github.com/lijiannan1241/CaptureOCR/issues) 提问，并按下方[报告问题](#报告问题)一节提供信息。

**商店购买与退款**由 Microsoft 处理。订单、付款或退款问题请走 [Microsoft 商店支持](https://support.microsoft.com/)，不要在 GitHub 上提。

## 常见问题快速跳转

第一次来？直接跳到你要找的答案：

| 问题 | 跳转 |
| --- | --- |
| 需要联网吗？ | [离线使用](#captureocr-需要联网吗) |
| 支持哪些语言？ | [语言](#支持哪些语言) |
| 能导出什么？ | [导出格式](#能导出什么格式) |
| 长图或多个区域？ | [长图与批量](#能截长图或一次选多个区域吗) |
| Windows 版本与价格？ | [系统与授权](#支持哪些-windows-版本) |
| 截图存在哪里？ | [数据存储](#我的截图存在哪里) |

**遇到具体问题？**

- [识别字符出错](#识别字符出错)
- [快捷键没反应](#快捷键没反应)
- [Excel 打开 CSV 乱码](#excel-打开-csv-乱码或丢失前导零)
- [高分屏识别效果差](#高分屏或多显示器下识别效果差)
- [长截图截到一半停止](#长截图截到一半停止)
- [把截图交给同事](#要把截图交给同事)

## 快速入口

| 我想… | 前往 |
| --- | --- |
| 浏览全部文章 | [博客](/zh/blog/) |
| 阅读技术深度文章 | [技术栏目](/tech/) |
| 查看价格与授权 | [定价](/zh/pricing/) |
| 了解数据处理方式 | [隐私政策](/privacy/) |
| 提问或报告缺陷 | [GitHub Issues](https://github.com/lijiannan1241/CaptureOCR/issues) |

## 常见问题

### CaptureOCR 需要联网吗？
不需要。识别使用内置的 PP-OCRv6 模型，在本地完成，断网也能用。只有下载可选的大模型时才需要联网，且该请求不包含任何图像数据。

### 支持哪些语言？
简体中文、繁体中文、英文，以及同一张截图里的中英混排。混排内容建议使用精确模式。

### 能导出什么格式？
Markdown 表格、CSV 和纯文本。CSV 有 12 列，包含区域坐标、行号、置信度、识别模式和模型哈希，详见 [CSV 每一列的含义](/blog/export-screenshot-ocr-to-csv-coordinates)。

### 能截长图或一次选多个区域吗？
可以。滚动截图在本地拼接长内容；多区域截图可一次框选多个位置并批量识别。见[无云滚动截图](/blog/scrolling-screenshot-windows-no-cloud-ocr)与[一次会话批量 OCR](/blog/batch-ocr-multiple-regions-single-session-windows)。

### 支持哪些 Windows 版本？
Windows 10 和 11，64 位。

### 是订阅制吗？
不是。通过 Microsoft Store 一次性购买，$11.99，无订阅。

### 我的截图存在哪里？
只存在你保存的位置。应用不会上传或留存图像与识别文字，完整说明见[隐私政策](/privacy/)。

## 按症状排查

### 识别字符出错

常见于编号、ID 和中英混排字符串。

- 编号、金额、日期、标识符用**精确模式**。
- 把编号和周边文字分成**不同区域**框选，避免按钮文字或标点粘到值上。
- 优先核对置信度低于 0.90 的行，见[置信度门槛](/blog/export-screenshot-to-csv-coordinates-confidence)。
- `0 / O`、`1 / l / I`、`8 / B`、`rn / m` 这几组，搜索前先对照原图。
- 代码与日志截图见[哪些字符最容易识别错](/blog/screenshot-code-to-text)。

### 快捷键没反应

默认是 `Ctrl+Shift+X`，可能被 IDE、截图工具或键盘驱动占用。

1. 在设置里改成未被占用的组合键。
2. 检查其他软件是否注册了相同的全局快捷键。
3. 若只在某个应用里失效，确认 CaptureOCR 与该应用的权限级别一致（是否以管理员身份运行）。

### Excel 打开 CSV 乱码或丢失前导零

不要双击打开。用**数据 → 从文本/CSV**，确认 UTF-8 编码，并在加载前把 `text`、`session_id` 和看起来像数字的编号列设为**文本**。完整流程见[在 Excel 中打开 OCR 结果](/blog/export-ocr-results-to-excel-csv-confidence)。

### 高分屏或多显示器下识别效果差

Windows 报告的是逻辑像素，截图用的是物理像素。请直接在应用内框选区域，不要使用其他工具给出的坐标，并保持各显示器缩放一致。见[多显示器与 DPI](/zh/blog/multi-monitor-dpi-ocr/)。

### 长截图截到一半停止

滚动截图设有帧数和画布上限以控制内存。超长页面可分两次截取，每次导出为独立会话。见[不上传的长截图](/blog/scrolling-screenshot-windows-no-cloud-ocr)。

### 要把截图交给同事

保存会话包（`.snipx`），里面包含区域图像和导出结果，对方看到的就是你识别的内容。见[用会话包交接](/zh/blog/session-package-snipx-handoff/)。

## 报告问题

请到 [GitHub Issues](https://github.com/lijiannan1241/CaptureOCR/issues) 提交，并附上：

1. **Windows 版本**与显示缩放（例如 Windows 11 23H2，125%）。
2. **CaptureOCR 版本** —— 在设置／关于中查看。
3. **使用的模式** —— 快速还是精确。
4. **预期结果与实际结果**，若是识别错误请给出准确文字。
5. **可复现的最小截图**。请先移除个人信息 —— 公开 issue 所有人可见。
6. 若涉及识别质量，请附上 CSV 中的 `model_hash`。

如果截图包含机密信息，请用文字描述版式，不要上传图片。

## 联系方式

- 缺陷与问题：[GitHub Issues](https://github.com/lijiannan1241/CaptureOCR/issues)
- 源码与更新记录：[github.com/lijiannan1241/CaptureOCR](https://github.com/lijiannan1241/CaptureOCR)
- 隐私相关问题：见[隐私政策](/privacy/)
