---
layout: zh
lang: zh-Hans
title: "截图历史记录全文检索：三个月前的报错还能搜回来"
description: "截图存下来却再也找不到，是因为文件名里没有内容。讲清截图历史库怎么建、能搜到什么、搜不到什么，以及为什么中文两字查询会走降级路径。"
date: 2026-12-07
author: nannan2008
tags: [截图历史, 全文检索, sqlite-fts5, 工作流]
permalink: /zh/blog/screenshot-history-full-text-search/
alt_url: /blog/screenshot-history-full-text-search
canonical_url: https://captureocr.pages.dev/zh/blog/screenshot-history-full-text-search/
image: /assets/img/blog/screenshot-history-full-text-search.png
---

# 截图历史记录全文检索：三个月前的报错还能搜回来

三个月前你在某个系统里看到过一条报错，当时截了图，随手存进了图片文件夹。现在要写复盘，需要那条报错的原话。你知道它在硬盘上，但文件名是 `Snip_20261020_143557.png`。

这类问题的根因不是没保存，而是**保存时丢掉了内容**。截图历史库要解决的就是这一件事：让图片按里面的文字被找到。

## 历史库里存了什么

每次识别完成后，应用把这次会话写进本地 SQLite：识别出的全文、一张缩略图、识别模式、时间戳、区域数量。默认保留最近 200 条，超出按时间淘汰。

| 字段 | 用途 |
|---|---|
| 识别全文 | 检索的主体；进入 FTS5 索引表 |
| 缩略图 | 列表里认出是哪张截图，不用打开原图 |
| 模式与时间 | 区分「极速 / 精准」，按时间倒排 |
| 区域数量 | 判断这次是一句话还是一整页 |

全部数据在本地磁盘，不上传。历史库是 Pro 功能，免费版不写入。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/screenshot-history-full-text-search.png" alt="CaptureOCR 的历史记录窗口：顶部是全文检索输入框，下面一条记录显示时间、模式、区域数量与识别文本" width="875" height="145" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">历史窗口只有一个输入框加一个结果列表：输入识别文本里的任意片段即可过滤，条目下方是那次识别的原文。</figcaption>
</figure>

## 检索是怎么实现的

底层是 SQLite 的 FTS5 虚拟表，分词器优先用 `trigram`。选它的原因很具体：中文没有空格，`unicode61` 会把一整句当成一个词，只有 `trigram` 才能让「超时」「重试」这类中文子串被命中。

- `trigram` 可用时：任意 ≥3 个字符的子串都能匹配，中文、英文、混排一致。
- `trigram` 不可用：退回 `unicode61`，按词切分，中文长句命中率下降。
- 两者都不可用：退回 `LIKE '%query%'` 全表扫描，200 条数据量下依然很快。

这就是「两个汉字搜不到」的原因：`trigram` 要求查询串至少 3 个字符，`超时` 只有 2 个，走的是 `LIKE` 分支。结果对，只是没走索引。数据量在几百条这个量级，感觉不出差别。

## 能搜到什么，搜不到什么

| 查询 | 能不能搜到 | 说明 |
|---|---|---|
| 报错原文里的任意片段 | 能 | 这是设计目标 |
| 中文子串（≥3 字） | 能 | trigram 分词，不需要分词词典 |
| 中文子串（2 字） | 能 | 走 LIKE 降级路径 |
| 截图里的图像内容 | 不能 | 只索引文字，不索引画面 |
| 没识别过的截图 | 不能 | 识别是入库的前提 |
| 已删除的历史 | 不能 | 删除即从索引移除 |

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/screenshot-history-full-text-search-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/screenshot-history-full-text-search.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：一次完整会话，从框选到识别结果进入文本卡片，识别过的内容才会进历史库。</figcaption>
</figure>

## 四个按钮，把历史变成工作流

- **复制文本**：把这条记录的全文放进剪贴板，直接粘进工单。
- **复制图片**：拿回原始截图，用于附图或对比。
- **在新会话中打开**：把这条记录还原成一个可编辑的会话，重新框选、重新识别、重新导出。三个月前的截图，今天还能继续加工。
- **删除所选 / 清空**：敏感内容用完就删，索引同步移除。

「在新会话中打开」是最容易被忽略的一个。它的意义是：历史不是只读档案，而是可以重新进入的工作现场。

## 让历史库真正有用的三个习惯

1. **截图后立刻识别。** 只截图不识别，等于没入库。自动识别开关打开，这一步就不用记。
2. **一条报错一个区域。** 一个区域对应一条记录，检索结果才精准；整屏框成一块，搜到的是整屏。
3. **定期清空。** 200 条上限会自己淘汰旧数据，但含敏感信息的记录不必等它淘汰。

相关阅读：[从代码和日志截图里捞文字](/zh/blog/screenshot-code-to-text/)、[用会话包交接截图](/zh/blog/session-package-snipx-handoff/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

