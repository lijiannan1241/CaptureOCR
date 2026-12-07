---
layout: tech
lang: zh-Hans
title: "CaptureOCR 架构设计：构建本地优先的 Windows OCR 应用"
description: "PySide6 + ONNX Runtime 的桌面 OCR 应用怎么搭：进程边界、两档模型策略、DPI 感知的多显示器捕获、长图切片识别，以及每个决定背后的实测数字。"
date: 2026-12-07
author: nannan2008
tags: ["技术深度", "架构", "PySide6", "ONNX"]
permalink: /zh/tech/architecture-local-first-ocr-app/
canonical_url: https://captureocr.pages.dev/zh/tech/architecture-local-first-ocr-app/
alt_url: /tech/architecture-local-first-ocr-app/
image: /assets/og-cover.png
nav_section: tech
crumb_parent: 技术深度
crumb_parent_url: /zh/tech/
---

# CaptureOCR 架构设计：构建本地优先的 Windows OCR 应用

*CaptureOCR 背后的架构决策深度解析*

---

## 概述

CaptureOCR 是一款 Windows 桌面应用，将截图转换为结构化数据（Markdown 表格、CSV），使用本地 OCR 处理。采用 Python、PySide6 和 ONNX Runtime 构建，完全在设备端运行，零云端依赖。

**产品链接**：[微软商店 - CaptureOCR](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US) — ¥85 一次性购买，无订阅。

---

## 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        UI 层 (PySide6)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │ 全屏选择    │  │ 区域抽屉    │  │ 画布/标注工具栏     │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   应用服务层                                 │
│  ┌─────────────────┐  ┌─────────────────────────────────┐  │
│  │ 捕获管理器      │  │ OCR 工作流编排器                │  │
│  │ - mss 抓取      │  │ - 队列管理                      │  │
│  │ - DPI 映射      │  │ - 模型档位切换                  │  │
│  │ - 多显示器      │  │ - 进度报告                      │  │
│  └─────────────────┘  └─────────────────────────────────┘  │
│                             │                               │
│                    ┌────────▼────────┐                      │
│                    │ 导出服务        │                      │
│                    │ - Markdown/CSV  │                      │
│                    │ - 会话包 (.snipx)│                    │
│                    └─────────────────┘                      │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   基础设施层                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ OCR 后端     │  │ 分片引擎     │  │ 滚动捕获         │  │
│  │ (RapidOCR +  │  │              │  │ (行签名拼接)     │  │
│  │  ONNX Runtime)│  │              │  │                  │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 关键设计决策

### 1. 单 OCR Worker 线程

**决策**：所有模型推理在专用后台线程串行执行。

**理由**：
- ONNX Runtime 的 `InferenceSession` 不保证线程安全
- 避免模型加载/卸载时的复杂锁机制
- 桌面工具处理 ~10 个区域时，串行吞吐足够
- 可预测的内存曲线（无并发模型实例）

```python
# 简化的 Worker 模式
class OcrWorker(QThread):
    result_ready = pyqtSignal(OcrResult)
    
    def __init__(self):
        super().__init__()
        self.queue = Queue()
        self.session = None
        self.current_model = None
        
    def run(self):
        while True:
            task = self.queue.get()
            if task is None:
                break
            result = self._process(task)
            self.result_ready.emit(result)
```

### 2. 双档模型策略

| 档位 | 模型 | 大小 | 行为 |
|------|------|------|------|
| 极速 | PP-OCRv6 tiny | 6.6 MB | 随 MSIX 内置，启动时预加载，常驻内存 |
| 精准 | PP-OCRv6 small | 29.8 MB | 首次使用按需下载（SHA-256 校验），闲置 5 秒后卸载 |

**实现**：
```python
class ModelManager:
    def __init__(self):
        self.tiny_session = self._load_tiny()  # 常驻
        self.small_session = None
        self.last_small_use = 0
        
    def get_session(self, tier: str):
        if tier == "fast":
            return self.tiny_session
        if self.small_session is None:
            self.small_session = self._download_and_load_small()
        self.last_small_use = time.time()
        return self.small_session
        
    def maybe_unload_small(self):
        if self.small_session and time.time() - self.last_small_use > 5:
            self.small_session = None
            gc.collect()
```

### 3. DPI 感知的多显示器捕获

Windows 以物理像素捕获；Qt 以逻辑坐标工作。在 125-150% 缩放（以及混合 DPI 多显示器）下，这种不匹配会导致模糊捕获或选择偏移。

**解决方案**：每个显示器维护 `ScreenInfo`，包含逻辑矩形、物理矩形和设备像素比。

```python
@dataclass
class ScreenInfo:
    index: int
    logical_rect: QRect      # Qt 坐标
    physical_rect: QRect     # 屏幕物理像素
    dpr: float               # 设备像素比
    
def logical_to_physical(screen: ScreenInfo, logical_rect: QRect) -> QRect:
    """将 Qt 逻辑矩形转为 mss 所需的物理像素矩形。"""
    x = int((logical_rect.x() - screen.logical_rect.x()) * screen.dpr)
    y = int((logical_rect.y() - screen.logical_rect.y()) * screen.dpr)
    w = int(logical_rect.width() * screen.dpr)
    h = int(logical_rect.height() * screen.dpr)
    return QRect(x, y, w, h)
```

### 4. 长图分片 OCR

将 20,000px 高的截图直接送入 1600px 上限的 OCR 引擎，会把 30px 文字缩放到 ~2px —— 完全不可读。改为垂直分片：

```
分片参数：
- 目标高度：1600px
- 重叠：64px（1080p 下约 2 行）
- 核心带：[0, 1536), [1536, 3072), ...
- 每片向上下各扩展 32px 作为上下文
- 文本行按其框中心 Y 落入的核心带归属
```

这样每行都在原始分辨率下处理，且恰好被认领一次。

### 5. 行签名滚动拼接

模板匹配不适合滚动场景（两帧互不包含）。采用行签名 + 位移搜索：

1. 灰度化，忽略右侧 8%（滚动条区域）
2. 每行压缩为 32 列桶均值 → `(H, 32)` 签名
3. 对每个候选位移 `s`，计算 `prev[s:]` 与 `cur[:H-s]` 的 MAE
4. 仅当最优分低于阈值且显著优于中位数时接受
5. 吸顶栏处理：依次跳过顶部 8%/16%/25% 行重试
6. 自适应滚轮步长：首次测量实际位移，后续以选区高度 ~45% 为目标，增长上限 2×/步

---

## 性能表现

| 指标 | Tiny (极速) | Small (精准) |
|------|-------------|--------------|
| 模型体积 | 6.61 MB | 29.79 MB |
| 加载时间 | ~1.35s | ~1.06s |
| 平均延迟 (23 张测试集) | 78.7 ms | 257.5 ms |
| P95 延迟 | 144 ms | 471 ms |
| 字符准确率 (1-CER) | 99.24% | 99.69% |

*测试集：23 张中英混合截图，1600px 上限，本地 CPU。非公开基准，仅供量级参考。*

---

## 分发方式

- **格式**：MSIX (runFullTrust)，通过微软商店分发
- **体积**：~126 MB（含 tiny 模型、ONNX Runtime、Python 运行时）
- **依赖**：零依赖 —— 完全自包含
- **自动更新**：由商店托管

---

## 经验总结

1. **检测配置比模型选择影响更大**：从 `limit_type="min"`（放大短边）改为 `limit_type="max"`（仅缩放长边），收益超过模型微调。

2. **截图场景关闭方向分类**：`use_cls=False` —— 0°/180° 分类器对已正立的截图无增益，仅增延迟。

3. **DPI Bug 隐蔽**：逻辑/物理坐标不匹配仅在缩放显示器出现。必须在 125%、150%、混合 DPI 多显示器上测试。

4. **可复现的会话序列化**：`.snipx` 会话包（ZIP，含 `session.json` + 原始 PNG + Markdown/CSV）支持无损往返与协作。

---

<div class="series-nav">
<p>CaptureOCR 技术深度 · 共 5 篇</p>
<ol>
<li><a href="/zh/tech/architecture-local-first-ocr-app/">CaptureOCR 架构设计：构建本地优先的 Windows OCR 应用</a> ←</li>
<li><a href="/zh/tech/pp-ocrv6-onnx-runtime-integration/">PP-OCRv6 与 ONNX Runtime 集成实战</a></li>
<li><a href="/zh/tech/multi-region-capture-dpi-windows/">Windows 上的多区域捕获与 DPI 处理</a></li>
<li><a href="/zh/tech/scrolling-capture-row-signature-stitching/">滚动捕获实现：行签名拼接</a></li>
<li><a href="/zh/tech/export-system-markdown-csv-session-package/">导出系统设计：OCR 结果的结构化输出</a></li>
</ol>
</div>

---

## 资源链接

- **GitHub**：[github.com/lijiannan1241/CaptureOCR](https://github.com/lijiannan1241/CaptureOCR) — 产品页与问题追踪
- **微软商店**：[CaptureOCR](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US)
- **源码说明**：应用为闭源付费产品；仓库仅托管产品页与 Issue 跟踪

---

*声明：我是 CaptureOCR 的开发者。这是一款付费产品（一次性 ¥85）。应用源码暂未公开，仓库仅作为产品页与问题追踪器使用。*
