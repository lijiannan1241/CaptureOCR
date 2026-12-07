---
layout: tech
lang: zh-Hans
title: "Windows 上的多区域捕获与 DPI 处理"
description: "125% 缩放下截图坐标为什么会错位：逻辑像素与物理像素的分界、从选择到捕获的流水线、跨显示器选区、稳定区域身份，以及一个值得知道的窗口边框偏移 bug。"
date: 2026-12-07
author: nannan2008
tags: ["技术深度", "DPI", "多显示器", "Windows"]
permalink: /zh/tech/multi-region-capture-dpi-windows/
canonical_url: https://captureocr.pages.dev/zh/tech/multi-region-capture-dpi-windows/
alt_url: /tech/multi-region-capture-dpi-windows/
image: /assets/og-cover.png
nav_section: tech
crumb_parent: 技术深度
crumb_parent_url: /zh/tech/
---

# Windows 上的多区域捕获与 DPI 处理

*CaptureOCR 如何在缩放与混合 DPI 显示器上实现像素级精准捕获*

---

## 核心问题

Windows 以**物理像素**捕获；Qt 以**逻辑坐标**工作。在 150% 显示器上，100 逻辑像素 = 150 物理像素。在混合 DPI 多显示器场景下（如 100% 笔记本 + 150% 外接显示器），每个显示器有自己的缩放因子。

若忽略此差异：
- 捕获模糊（逻辑矩形全局缩放）
- 选择偏移（未考虑窗口边框）
- 重排序后结果挂错缩略图

**产品链接**：[微软商店 - CaptureOCR](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US) — ¥85 一次性购买，从第一天起就支持 DPI 感知。

---

## 屏幕信息建模

```python
from dataclasses import dataclass
from PySide6.QtCore import QRect

@dataclass
class ScreenInfo:
    index: int                    # Qt 屏幕索引
    logical_rect: QRect           # Qt 逻辑坐标矩形
    physical_rect: QRect          # 物理像素矩形 (供 mss 使用)
    dpr: float                    # 设备像素比 (1.0, 1.25, 1.5, 2.0...)
    
    @property
    def name(self) -> str:
        return f"Screen {self.index} ({self.dpr*100:.0f}%)"
```

**启动时构建屏幕列表**：

```python
def build_screen_infos(app: QApplication) -> list[ScreenInfo]:
    screens = []
    for i, screen in enumerate(app.screens()):
        logical = screen.geometry()
        dpr = screen.devicePixelRatio()
        physical = QRect(
            int(logical.x() * dpr),
            int(logical.y() * dpr),
            int(logical.width() * dpr),
            int(logical.height() * dpr)
        )
        screens.append(ScreenInfo(i, logical, physical, dpr))
    return screens
```

---

## 选择 → 捕获流水线

### 1. 用户在逻辑坐标拖拽选择

全屏覆盖层完全在 Qt 逻辑空间工作。用户看到的是逻辑像素矩形。

### 2. 判断选择跨越哪个显示器

```python
def get_screens_for_rect(screens: list[ScreenInfo], logical_rect: QRect) -> list[ScreenInfo]:
    """返回与逻辑矩形相交的屏幕。"""
    intersected = []
    for screen in screens:
        if screen.logical_rect.intersects(logical_rect):
            intersected.append(screen)
    return intersected
```

### 3. **逐显示器** 转为物理矩形

```python
def logical_to_physical_per_screen(screen: ScreenInfo, logical_rect: QRect) -> QRect:
    """将逻辑矩形转为**此显示器**的物理像素。"""
    # 相对于此屏幕逻辑原点的偏移
    rel_x = logical_rect.x() - screen.logical_rect.x()
    rel_y = logical_rect.y() - screen.logical_rect.y()
    
    # 按**此屏幕**的 DPR 缩放
    phys_x = int(rel_x * screen.dpr)
    phys_y = int(rel_y * screen.dpr)
    phys_w = int(logical_rect.width() * screen.dpr)
    phys_h = int(logical_rect.height() * screen.dpr)
    
    # 绝对物理坐标 (供 mss)
    abs_x = screen.physical_rect.x() + phys_x
    abs_y = screen.physical_rect.y() + phys_y
    
    return QRect(abs_x, abs_y, phys_w, phys_h)
```

### 4. 用 mss 按物理坐标捕获

```python
import mss

def capture_physical_rect(physical_rect: QRect) -> np.ndarray:
    """用 mss 抓取精确的物理像素区域。"""
    with mss.mss() as sct:
        monitor = {
            "left": physical_rect.x(),
            "top": physical_rect.y(),
            "width": physical_rect.width(),
            "height": physical_rect.height(),
        }
        img = sct.grab(monitor)
        # mss 返回 BGRA，转为 BGR 供 OpenCV
        return np.array(img)[:, :, :3]
```

---

## 跨显示器选择处理

一个选择可能跨越两个不同 DPR 的显示器。

```python
def capture_selection(selection_logical: QRect, screens: list[ScreenInfo]) -> list[CaptureResult]:
    """
    跨显示器的选择必须拆分，按各显示器原生 DPR 逐个捕获。
    """
    results = []
    intersected = get_screens_for_rect(screens, selection_logical)
    
    for screen in intersected:
        # 选择与该屏幕的交集 (逻辑坐标)
        intersection = selection_logical.intersected(screen.logical_rect)
        if intersection.isEmpty():
            continue
            
        # 转为**此屏幕**的物理坐标
        physical = logical_to_physical_per_screen(screen, intersection)
        
        # 捕获
        img = capture_physical_rect(physical)
        
        results.append(CaptureResult(
            image=img,
            screen_index=screen.index,
            logical_rect=intersection,
            physical_rect=physical,
            dpr=screen.dpr
        ))
    
    return results
```

**结果**：每个显示器区域按原生分辨率捕获。无全局缩放伪影。

---

## 稳定身份 vs 显示顺序

用户期望区域按显示顺序编号 ① ② ③（从上到下、从左到右）。但若删除 ② 并将 ⑤ 上移，底层身份必须保持稳定。

```python
@dataclass
class Selection:
    stable_id: int           # 永不变 (UUID 或递增计数器)
    display_index: int       # 抽屉中当前位置 (1-based)
    logical_rect: QRect      # 逻辑坐标
    screen_index: int        # 所属显示器
    dpr: float               # 捕获时的 DPR
    physical_rect: QRect     # 捕获的物理像素
    image: np.ndarray        # 捕获的像素
    ocr_result: OcrResult | None = None
```

**重排序逻辑**：

```python
class SelectionDrawer:
    def __init__(self):
        self.selections: list[Selection] = []
        self.next_stable_id = 0
        
    def add(self, logical_rect: QRect, screen_index: int, dpr: float, physical_rect: QRect, image: np.ndarray) -> Selection:
        sel = Selection(
            stable_id=self.next_stable_id,
            display_index=len(self.selections) + 1,
            logical_rect=logical_rect,
            screen_index=screen_index,
            dpr=dpr,
            physical_rect=physical_rect,
            image=image
        )
        self.next_stable_id += 1
        self.selections.append(sel)
        return sel
        
    def remove(self, stable_id: int):
        self.selections = [s for s in self.selections if s.stable_id != stable_id]
        self._renumber_display_indices()
        
    def move(self, stable_id: int, new_display_index: int):
        sel = next(s for s in self.selections if s.stable_id == stable_id)
        old_idx = sel.display_index
        # 移动其他项
        for s in self.selections:
            if s.display_index == new_display_index:
                s.display_index = old_idx
        sel.display_index = new_display_index
        self.selections.sort(key=lambda s: s.display_index)
        
    def _renumber_display_indices(self):
        for i, sel in enumerate(sorted(self.selections, key=lambda s: s.display_index)):
            sel.display_index = i + 1
```

**导出使用显示顺序** —— 这符合人类在表格中的预期。

---

## 窗口边框偏移 Bug

Windows 下，Qt 获取的逻辑矩形若不小心会包含窗口边框。

```python
def get_client_logical_rect(window: QWidget) -> QRect:
    """获取客户区 (内容区) 的逻辑坐标。"""
    # mapToGlobal(0,0) 给出内容区左上角 (不含边框)
    top_left = window.mapToGlobal(QPoint(0, 0))
    bottom_right = window.mapToGlobal(QPoint(window.width(), window.height()))
    return QRect(top_left, bottom_right)
```

**始终捕获客户区**，而非窗口边框。

---

## 测试矩阵

| 场景 | 预期行为 |
|------|----------|
| 100% 单显示器 | 逻辑=物理 1:1 |
| 150% 单显示器 | 逻辑 ×1.5 = 物理 |
| 100% + 150% 双显示器 | 各显示器按原生 DPR |
| 200% + 100% 双显示器 | 高 DPI 锐利，低 DPI 正常 |
| 跨显示器选择 | 按显示器拆分，各按原生 DPR |
| 窗口拖跨显示器 | 移动时重新计算 screen_index |

---

## 性能

- **mss 抓取**：~2-5ms/次 (视分辨率)
- **DPI 转换**：可忽略 (<0.1ms)
- **内存**：每次捕获 = W×H×3 字节 (BGR)

---

## 关键要点

1. **永不假设 1:1 逻辑:物理** —— 每屏查询 `devicePixelRatio()`
2. **逐显示器按原生 DPR 捕获** —— 别全局缩放
3. **稳定 ID + 显示索引** —— 身份与表现分离
4. **在真实缩放硬件测试** —— 125%、150%、200%、混合 DPI
5. **mss + Qt 坐标映射** —— 这对组合才可靠

---

<div class="series-nav">
<p>CaptureOCR 技术深度 · 共 5 篇</p>
<ol>
<li><a href="/zh/tech/architecture-local-first-ocr-app/">CaptureOCR 架构设计：构建本地优先的 Windows OCR 应用</a></li>
<li><a href="/zh/tech/pp-ocrv6-onnx-runtime-integration/">PP-OCRv6 与 ONNX Runtime 集成实战</a></li>
<li><a href="/zh/tech/multi-region-capture-dpi-windows/">Windows 上的多区域捕获与 DPI 处理</a> ←</li>
<li><a href="/zh/tech/scrolling-capture-row-signature-stitching/">滚动捕获实现：行签名拼接</a></li>
<li><a href="/zh/tech/export-system-markdown-csv-session-package/">导出系统设计：OCR 结果的结构化输出</a></li>
</ol>
</div>

---

## 资源链接

- **mss 文档**：[python-mss.readthedocs.io](https://python-mss.readthedocs.io/)
- **Qt 高 DPI**：[doc.qt.io/qt-6/highdpi.html](https://doc.qt.io/qt-6/highdpi.html)
- **CaptureOCR**：[微软商店](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US)

---

*声明：我是 CaptureOCR 的开发者。这是一款付费产品 (一次性 ¥85)。应用源码暂未公开，仓库仅作为产品页与问题追踪器使用。*
