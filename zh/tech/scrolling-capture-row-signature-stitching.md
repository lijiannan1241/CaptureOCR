---
layout: tech
lang: zh-Hans
title: "滚动捕获实现：行签名拼接"
description: "不用模板匹配怎么拼滚动截图：一维行签名、MAE 位移搜索、为什么是 32 个列桶、吸顶元素容错、自适应滚轮步长，以及防止吃满内存的硬上限。"
date: 2026-12-07
author: nannan2008
tags: ["技术深度", "滚动截图", "图像拼接", "OpenCV"]
permalink: /zh/tech/scrolling-capture-row-signature-stitching/
canonical_url: https://captureocr.pages.dev/zh/tech/scrolling-capture-row-signature-stitching/
alt_url: /tech/scrolling-capture-row-signature-stitching/
image: /assets/og-cover.png
nav_section: tech
crumb_parent: 技术深度
crumb_parent_url: /zh/tech/
---

# 滚动捕获实现：行签名拼接

*CaptureOCR 如何在不使用模板匹配的情况下拼接滚动截图*

---

## 为什么模板匹配不适合滚动

`cv2.matchTemplate` 要求模板是目标的子图。滚动时，连续帧有重叠 —— 但**两帧互不包含**。你可以裁剪条带搜索，但极易失效：
- 每帧顶部/底部内容不同
- 吸顶栏破坏重叠假设
- 动画帧内容不完整

**产品链接**：[微软商店 - CaptureOCR](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US) — ¥85 一次性购买，含尽力而为的滚动捕获。

---

## 行签名法

不用 2D 模板匹配，而是将每帧压缩为 1D 行签名，搜索垂直位移。

### 步骤 1：帧 → 行签名

```python
import cv2
import numpy as np

def frame_to_signature(frame: np.ndarray, buckets: int = 32) -> np.ndarray:
    """
    将帧转为 (H, buckets) 签名。
    - 忽略右侧 8%（滚动条）
    - 每行压缩为桶均值
    """
    h, w = frame.shape[:2]
    # 忽略滚动条区域
    usable_w = int(w * 0.92)
    roi = frame[:, :usable_w]
    
    # 灰度化
    if len(roi.shape) == 3:
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    else:
        gray = roi
    
    # 列压缩为桶
    bucket_width = usable_w // buckets
    signature = np.zeros((h, buckets), dtype=np.float32)
    
    for b in range(buckets):
        start = b * bucket_width
        end = (b + 1) * bucket_width if b < buckets - 1 else usable_w
        signature[:, b] = gray[:, start:end].mean(axis=1)
    
    return signature  # Shape: (H, 32)
```

### 步骤 2：MAE 位移搜索

```python
def find_vertical_shift(prev_sig: np.ndarray, curr_sig: np.ndarray, 
                        max_shift: int = None) -> tuple[int, float]:
    """
    用 MAE 寻找两帧签名的垂直位移。
    返回 (位移像素, 最优分数)
    """
    h = prev_sig.shape[0]
    if max_shift is None:
        max_shift = h // 2  # 不搜索超过半帧
    
    best_shift = 0
    best_score = float('inf')
    scores = []
    
    for s in range(max_shift + 1):
        # 重叠区：prev[s:] vs curr[:h-s]
        if h - s < 10:  # 重叠太少
            break
            
        overlap_prev = prev_sig[s:]
        overlap_curr = curr_sig[:h-s]
        
        # 平均绝对误差
        mae = np.mean(np.abs(overlap_prev - overlap_curr))
        scores.append(mae)
        
        if mae < best_score:
            best_score = mae
            best_shift = s
    
    # 峰值检测：最优必须显著优于中位数
    median_score = np.median(scores)
    if best_score > median_score * 0.8:  # 非清晰峰值
        return 0, float('inf')  # 模糊
    
    return best_shift, best_score
```

### 步骤 3：吸顶栏处理

固定导航栏停在顶部而内容滚动 → 重叠永不匹配。

```python
def find_shift_with_sticky_retry(prev_sig: np.ndarray, curr_sig: np.ndarray) -> tuple[int, float]:
    """
    以递增的顶部跳过比例重试，应对吸顶栏。
    跳过比例：0% → 8% → 16% → 25%
    """
    skip_ratios = [0.0, 0.08, 0.16, 0.25]
    
    for skip_ratio in skip_ratios:
        skip_rows = int(prev_sig.shape[0] * skip_ratio)
        if skip_rows >= prev_sig.shape[0] // 2:
            break
            
        shifted_prev = prev_sig[skip_rows:]
        shifted_curr = curr_sig[skip_rows:]
        
        shift, score = find_vertical_shift(shifted_prev, shifted_curr)
        if score != float('inf'):
            return shift + skip_rows, score  # 补回跳过的行
    
    return 0, float('inf')  # 所有重试失败
```

### 步骤 4：拼接帧

```python
def stitch_frames(frames: list[np.ndarray]) -> np.ndarray:
    """
    将帧序列拼接为一张长图。
    """
    if not frames:
        return np.array([])
    if len(frames) == 1:
        return frames[0]
    
    # 从第一帧开始
    canvas = frames[0].copy()
    prev_sig = frame_to_signature(frames[0])
    
    for i, curr_frame in enumerate(frames[1:], 1):
        curr_sig = frame_to_signature(curr_frame)
        
        # 寻找位移
        shift, score = find_shift_with_sticky_retry(prev_sig, curr_sig)
        
        if score == float('inf'):
            # 兜底：假设单页滚动步长
            shift = estimate_wheel_step(canvas.shape[0])
        
        # 高度上限：按当前帧宽的内存预算反算，4K 宽能拼的高度远小于 600 px 宽
        if canvas.shape[0] + shift > height_cap_for(curr_frame.shape[1], curr_frame.shape[2]):
            break  # StopReason.HEIGHT_LIMIT

        # 追加非重叠部分
        if shift < curr_frame.shape[0]:
            new_content = curr_frame[shift:]
            canvas = np.vstack([canvas, new_content])
        
        prev_sig = frame_to_signature(canvas[-prev_sig.shape[0]:])  # 用尾部更新
        
        # 帧数上限：i + 1 就是已计入的帧数
        if i + 1 >= MAX_FRAMES:
            break  # StopReason.FRAME_LIMIT
    
    return canvas
```

---

## 为什么是 32 桶？

| 桶数 | 9 组真实帧对正确率 |
|------|-------------------|
| 12   | 7/9               |
| 24   | 8/9               |
| **32** | **9/9**           |
| 64   | 9/9               |

周期性文本（行号 `007`、`008`...）下，粗桶平均掉了区分列的信息。位移搜索会锁定到行高倍数，导致整段重复。**32 是通过测试的最廉价配置**。

---

## 自适应滚轮步长

一格滚轮 = 不同应用中截然不同的像素距离 (Qt 文本 vs 浏览器 vs 聊天)。

```python
class AdaptiveWheelStep:
    def __init__(self, selection_height: int):
        self.selection_height = selection_height
        self.target_overlap_ratio = 0.45  # 目标 ~45% 重叠
        self.current_notches = 1
        self.last_measured_shift = None
        
    def get_notches(self) -> int:
        return max(1, min(12, self.current_notches))
    
    def update(self, measured_shift: int):
        """成功拼接并实测位移后调用。"""
        if self.last_measured_shift is None:
            self.last_measured_shift = measured_shift
            # 下一步：目标选区高度 45%
            target = int(self.selection_height * self.target_overlap_ratio)
            self.current_notches = max(1, int(target / max(1, measured_shift)))
        else:
            # 渐进适应，单步增长上限 2×
            target = int(self.selection_height * self.target_overlap_ratio)
            ideal = max(1, target / max(1, measured_shift))
            self.current_notches = min(self.current_notches * 2, int(ideal))
        self.last_measured_shift = measured_shift
```

---

## 基于错误码的失败处理 (非字符串匹配)

```python
class StopReason(str, Enum):
    NO_CHANGE = "no_change"        # 滚轮未移动内容
    NO_OVERLAP = "no_overlap"      # 滚太远 / 动画中
    AMBIGUOUS = "ambiguous"        # 多个等优位移
    FRAME_LIMIT = "frame_limit"    # 触及 999 帧上限
    HEIGHT_LIMIT = "height_limit"  # 触及按内存预算反算的画布高度上限

# 这些原因重试也不会变好，直接收工
FATAL_REASONS = frozenset({"height_limit", "frame_limit", "frame_too_small"})

# ui/scroll_capture.py —— 判定只看原因码，与界面语言无关
MAX_RETRIES = 4

def _can_retry(self, code: str) -> bool:
    return self._retries < MAX_RETRIES and code not in FATAL_REASONS

def _retry(self, code: str) -> bool:
    if not self._can_retry(code):
        return False
    self._retries += 1
    if code == StopReason.NO_CHANGE.value:
        send_wheel(self._notches_used)             # 滚轮没生效：原步长重发
    elif code in (StopReason.NO_OVERLAP.value, StopReason.AMBIGUOUS.value):
        self._notches_used = max(MIN_NOTCHES, self._notches_used // 2)  # 这步滚太远
```

---

## 硬上限

| 上限 | 值 | 理由 |
|------|-----|------|
| 最大帧数 | 999 | 产品约定的单次捕获帧数上限 |
| 画布高度上限 | `max(20,000 px, 512 MB ÷ (宽 × 通道))` | 999 帧 × 4K 宽能拼出三百万像素高的画布，所以上限按 512 MB 内存预算反算，20,000 px 只是下限 |
| 单帧重试 | 4 次 | 同一帧连续失败 4 次才放弃，拼成一帧后计数清零；`height_limit`、`frame_limit`、`frame_too_small` 不重试 |

---

## 诚实的局限性

滚动捕获是 **尽力而为 v1.0**。以下场景会失败：
- **虚拟化列表** (React Virtual, Flutter ListView) —— 项目滚动进视口前不在 DOM
- **懒加载图片** —— 滚动停止后内容才出现
- **自定义滚动动画** —— 非标准滚动行为
- **吸顶侧边栏** —— 水平吸顶元素破坏纯垂直签名

**区域捕获是可靠后备**。应用会明确告知用户这一点。

---

## 性能

| 指标 | 数值 |
|------|------|
| 签名计算 | ~0.5ms/帧 |
| 位移搜索 (32桶, 1080p) | ~1ms/帧 |
| 拼接 50 帧 | ~50-100ms 总计 |
| 内存 (20k px 画布) | ~50MB |

---

<div class="series-nav">
<p>CaptureOCR 技术深度 · 共 5 篇</p>
<ol>
<li><a href="/zh/tech/architecture-local-first-ocr-app/">CaptureOCR 架构设计：构建本地优先的 Windows OCR 应用</a></li>
<li><a href="/zh/tech/pp-ocrv6-onnx-runtime-integration/">PP-OCRv6 与 ONNX Runtime 集成实战</a></li>
<li><a href="/zh/tech/multi-region-capture-dpi-windows/">Windows 上的多区域捕获与 DPI 处理</a></li>
<li><a href="/zh/tech/scrolling-capture-row-signature-stitching/">滚动捕获实现：行签名拼接</a> ←</li>
<li><a href="/zh/tech/export-system-markdown-csv-session-package/">导出系统设计：OCR 结果的结构化输出</a></li>
</ol>
</div>

---

## 资源链接

- **CaptureOCR**：[微软商店](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US)
- **OpenCV MAE**：[docs.opencv.org](https://docs.opencv.org/4.x/d4/dc6/tutorial_py_template_matching.html)

---

*声明：我是 CaptureOCR 的开发者。这是一款付费产品 (一次性 ¥85)。应用源码暂未公开，仓库仅作为产品页与问题追踪器使用。*
