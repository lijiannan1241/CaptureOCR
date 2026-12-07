---
layout: zh
lang: zh-Hans
title: "延迟截图抓右键菜单、下拉框和悬停提示"
description: "按下热键的那一刻菜单就关了，这是截图最经典的失败。延迟截图把快门推迟 1~10 秒，让你先把界面摆好；顺带讲清什么时候该包含鼠标指针。"
date: 2026-12-07
author: nannan2008
tags: [延迟截图, 右键菜单, 悬停提示, 截图]
permalink: /zh/blog/delayed-capture-context-menus/
alt_url: /blog/delayed-capture-context-menus
canonical_url: https://captureocr.pages.dev/zh/blog/delayed-capture-context-menus/
image: /assets/img/blog/delayed-capture-context-menus.png
---

# 延迟截图抓右键菜单、下拉框和悬停提示

要截一张「右键菜单展开着」的图，你会遇到一个物理问题：按下截图热键，鼠标一动，菜单就关了。于是截到的永远是菜单消失之后的界面。

延迟截图解决的就是这个：把快门推迟几秒，你先把菜单点开、把鼠标停在目标项上，剩下的交给计时器。

## 怎么设

设置 → 通用 → 延迟截图，范围 0 到 10 秒，默认 0（关闭，立即截图）。同一个页面里还有两个相关开关：「包含鼠标指针」和「开机启动（登录后留在托盘）」。

设成 3 秒是最通用的值。按热键 → 界面变暗进入待拍状态 → 你点开菜单 → 快门响。整个过程不需要掐时间。

<figure style="margin:28px 0">
  <img src="/assets/img/blog/delayed-capture-context-menus.png" alt="CaptureOCR 设置窗口的通用页：语言、主题、延迟截图、包含鼠标指针、开机启动" width="1035" height="290" loading="lazy" style="max-width:100%;height:auto;border-radius:8px">
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">延迟截图在「设置 → 通用」里，范围 0~10 秒；0 表示关闭。下面是「包含鼠标指针」，截菜单时通常要打开。</figcaption>
</figure>

## 三个典型场景，三个延迟值

| 场景 | 建议延迟 | 原因 |
|---|---|---|
| 右键菜单、开始菜单 | 3 秒 | 点开菜单后手要离开鼠标，3 秒够用 |
| 悬停提示（tooltip） | 5 秒 | 提示本身要等 1~2 秒才出现，留足余量 |
| 下拉框、日期选择器 | 3 秒 | 展开后往往还要滚动到目标项 |
| 需要先切窗口再截 | 5~8 秒 | 切窗口 + 等待界面渲染 |
| 全屏截图、无交互 | 0 秒 | 没有要抢的时机，别给自己添等待 |

## 延迟期间不要做的事

- **别切窗口。** 截的是延迟结束那一刻的屏幕，不是按热键那一刻。切走了就截到别的界面。
- **别移动鼠标（除非要指针位置）。** 打开「包含鼠标指针」后，指针会一起进图，停在目标项上才有意义。
- **别用延迟当定时任务。** 它只推迟几秒，不解决「等页面加载完」这种分钟级等待。

<figure class="post-video" style="margin:28px 0">
  <video controls preload="metadata" playsinline width="1280" height="720" poster="/assets/videos/blog/delayed-capture-context-menus-poster.jpg" style="max-width:100%;height:auto;border-radius:8px;display:block">
    <source src="/assets/videos/blog/delayed-capture-context-menus.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
  <figcaption style="font-size:14px;line-height:1.6;color:#6b7280;text-align:center;margin-top:8px">演示（产品实录）：从主窗口发起捕获，界面变暗进入待拍状态，框选后进入识别。</figcaption>
</figure>

## 指针要不要进图

这是一个小决定，但影响配图的可读性。

| 图的目的 | 包含指针 | 理由 |
|---|---|---|
| 教别人「点这里」 | 要 | 指针是操作的一部分 |
| 展示菜单项列表 | 不要 | 指针会挡住第一项 |
| 展示整屏布局 | 不要 | 指针是噪声 |
| 录制操作步骤的第一步 | 要 | 读者需要知道从哪开始 |

## 抓完之后的常规动作

延迟截图抓到的往往是一个「稍纵即逝」的界面，所以抓完应该立刻识别、立刻标注，别等到写文档时才发现少截了一项。识别结果进历史库，之后按文字就能搜回来——这一点在[历史记录那篇](/zh/blog/screenshot-history-full-text-search/)里有详细说明。

相关阅读：[截图做文档配图：标注与一键美化](/zh/blog/beautify-screenshot-for-docs/)、[125% 缩放与多显示器下的坐标问题](/zh/blog/multi-monitor-dpi-ocr/)。见[定价页](/zh/pricing/)。

---

**在自己的屏幕上试一次。** 文中这套流程在 CaptureOCR 里是原生功能：框选区域、离线 PP-OCRv6 识别、导出 Markdown 或 CSV。[Microsoft Store 上 ¥85 买断](https://apps.microsoft.com/detail/9pbp8vbg4rj1)，无订阅。

