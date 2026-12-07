---
layout: zh
lang: zh-Hans
title: "截图做文档配图：标注加一键美化，识别结果不受影响"
description: "文档和教程里的截图要看得清、有重点、别太丑。讲清标注与美化各自改什么、九个参数怎么调，以及为什么美化之后 OCR 仍然跑在原图上。"
date: 2026-12-07
author: nannan2008
tags: [截图标注, 美化, 文档, 教程]
permalink: /zh/blog/beautify-screenshot-for-docs/
alt_url: /blog/beautify-screenshot-for-docs
canonical_url: https://captureocr.pages.dev/zh/blog/beautify-screenshot-for-docs/
image: /assets/img/blog/beautify-screenshot-for-docs.png
---

# 截图做文档配图：标注加一键美化，识别结果不受影响

文档、教程、周报里的截图有三个要求：看得清、有重点、别太丑。这三件事分别对应标注、圈选和美化，而它们经常被混在一起做——先美化，再截图，最后发现文字糊了。

这篇讲清楚三者的边界：标注改的是**内容**（画上去的东西），美化改的是**画布**（边距、圆角、阴影、背景），识别读的是**原图**。顺序搞对，三件事互不干扰。

## 标注：九个工具，够用就行

| 工具 | 用途 | 注意 |
|---|---|---|
| 箭头 | 指向某个按钮或某一行 | 指向目标而不是空白处 |
| 矩形 / 椭圆 | 框住一块区域 | 线宽 2~3px 最稳，太细在缩放后消失 |
| 文字 | 在图上补一句话 | 字号跟图宽匹配，别小于正文 |
| 高亮 | 半透明底色压住一行 | 压住不等于遮住，底下的字仍要能读 |
| 马赛克 / 模糊 | 遮盖敏感信息 | 只作用于导出图，见下文脱敏提醒 |
| 序号 | 标注操作步骤 | 步骤类教程必备，比箭头清楚 |

工具栏上还有颜色、线宽、字号三个全局参数。教程配图的经验值：红色用于「错误/注意」，蓝色用于「操作位置」，黄色用于「高亮文本」。三种颜色以内，读者才分得清。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/beautify-screenshot-for-docs.png" alt="CaptureOCR 图像页的标注工具栏：光标、画笔、矩形、椭圆、文字、高亮、马赛克、模糊、序号，右侧是颜色、线宽与字号" width="1102" height="496" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">标注工具栏：左边是九个工具，右边是颜色、线宽、字号。所有标注都可撤销，不会破坏原图。</figcaption>
</figure>

## 美化：九个参数，四个要动

一键美化做的是把截图放进一张新画布：渐变背景 + 内边距 + 圆角 + 投影。默认值已经适合大部分文档场景，真正值得调的是这四个。

| 参数 | 默认 | 什么时候改 |
|---|---|---|
| 渐变两端颜色 | #5B7CFA → #8E5BFA | 文档有主题色时改成同色系，避免配图比正文抢眼 |
| 渐变角度 | 135° | 基本不用动；竖版长图可试 90° |
| 内边距 | 48 px | 图很小（比如一个按钮）时降到 24，否则留白比内容还多 |
| 圆角 | 16 px | 贴近系统截图风格可降到 8；做卡片式排版可加到 24 |
| 投影模糊 / 偏移 / 不透明度 | 28 px / dy 10 / 0.35 | 白底文档里投影几乎看不见，可以关掉 |
| 固定比例 | 不启用 | 要发社交平台时锁 16:9 或 4:3，避免被裁 |

## 为什么美化之后还能识别

这是最容易误解的一点。美化不是把文字重新渲染一遍，而是在原图外面加画布；内容区域的像素**一个都没改**。代码里有专门的像素比对：美化前后把内容区裁出来逐像素比较，不一致就报错。

同时，识别用的始终是原图，不是美化后的图。所以：

- 先标注再识别，识别结果和没标注时一样；
- 先美化再识别，结果也一样；
- 导出的 PNG 是美化后的，导出的 Markdown / CSV 是原图的识别结果。

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/beautify-screenshot-for-docs-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/beautify-screenshot-for-docs.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：在图像页上加标注、切换工具与颜色，标注与识别结果互不影响。</figcaption>
</figure>

## 一个必须说清的脱敏陷阱

马赛克和模糊是标注工具，作用在**导出的图片**上。识别跑在原图上，所以盖住的内容依然会出现在文本结果里。

这意味着：如果目的是脱敏，盖完之后要么重新识别，要么手工删掉对应的文本行，否则你发出的 Markdown 里仍然有那段内容。工具不会替你做这个判断。

## 一套稳定的出图顺序

1. 框选区域（一块内容一个区域，不要整屏一块）。
2. 识别，确认文字没有明显错误。
3. 在图像页加标注：先框位置，再补箭头，最后加序号。
4. 一键美化，按需调内边距与圆角。
5. 导出 PNG 进文档；需要文字版时再导出 Markdown。

相关阅读：[延迟截图抓菜单和悬停提示](/zh/blog/delayed-capture-context-menus/)、[把界面文案批量抽成 i18n 词表](/zh/blog/ui-strings-to-i18n-csv/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

