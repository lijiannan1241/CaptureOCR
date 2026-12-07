---
layout: tech
lang: en
title: "Scrolling Capture Implementation: Row-Signature Stitching"
description: "Stitching a scrolling screenshot without template matching: 1D row signatures, MAE shift search, why 32 buckets is the number, sticky-header tolerance, adaptive wheel steps and the hard caps that keep it from eating memory."
date: 2026-12-07
author: nannan2008
tags: ["engineering", "scrolling-capture", "stitching", "opencv"]
permalink: /tech/scrolling-capture-row-signature-stitching/
canonical_url: https://captureocr.pages.dev/tech/scrolling-capture-row-signature-stitching/
alt_url: /zh/tech/scrolling-capture-row-signature-stitching/
image: /assets/og-cover.png
nav_section: tech
crumb_parent: Engineering
crumb_parent_url: /tech/
---

# Scrolling Capture Implementation: Row-Signature Stitching

*How CaptureOCR stitches scrolling screenshots without template matching*

---

## Why Template Matching Fails for Scrolling

`cv2.matchTemplate` expects the template to be a sub-image of the target. When a page scrolls, consecutive frames overlap — but **neither frame contains the other**. You can crop a strip and search, but it gets fragile fast:
- Different content at top/bottom each frame
- Sticky headers break the overlap assumption
- Animation frames have partial content

**Product link**: [CaptureOCR on Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US) — $11.99 one-time, includes best-effort scrolling capture.

---

## Row-Signature Approach

Instead of 2D template matching, compress each frame to a 1D row signature and search for vertical shift.

### Step 1: Frame → Row Signature

```python
import cv2
import numpy as np

def frame_to_signature(frame: np.ndarray, buckets: int = 32) -> np.ndarray:
    """
    Convert frame to (H, buckets) signature.
    - Ignore right 8% (scrollbars)
    - Compress each row to bucket means
    """
    h, w = frame.shape[:2]
    # Ignore scrollbar region
    usable_w = int(w * 0.92)
    roi = frame[:, :usable_w]
    
    # Grayscale
    if len(roi.shape) == 3:
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    else:
        gray = roi
    
    # Compress columns into buckets
    bucket_width = usable_w // buckets
    signature = np.zeros((h, buckets), dtype=np.float32)
    
    for b in range(buckets):
        start = b * bucket_width
        end = (b + 1) * bucket_width if b < buckets - 1 else usable_w
        signature[:, b] = gray[:, start:end].mean(axis=1)
    
    return signature  # Shape: (H, 32)
```

### Step 2: Shift Search with MAE

```python
def find_vertical_shift(prev_sig: np.ndarray, curr_sig: np.ndarray, 
                        max_shift: int = None) -> tuple[int, float]:
    """
    Find vertical shift between two frame signatures using MAE.
    Returns (shift_pixels, best_score)
    """
    h = prev_sig.shape[0]
    if max_shift is None:
        max_shift = h // 2  # Don't search more than half frame
    
    best_shift = 0
    best_score = float('inf')
    scores = []
    
    for s in range(max_shift + 1):
        # Overlap region: prev[s:] vs curr[:h-s]
        if h - s < 10:  # Too little overlap
            break
            
        overlap_prev = prev_sig[s:]
        overlap_curr = curr_sig[:h-s]
        
        # Mean Absolute Error
        mae = np.mean(np.abs(overlap_prev - overlap_curr))
        scores.append(mae)
        
        if mae < best_score:
            best_score = mae
            best_shift = s
    
    # Peak detection: best must be clearly better than median
    median_score = np.median(scores)
    if best_score > median_score * 0.8:  # Not a clear peak
        return 0, float('inf')  # Ambiguous
    
    return best_shift, best_score
```

### Step 3: Sticky Header Handling

A fixed nav bar stays at top while content moves → overlap never matches.

```python
def find_shift_with_sticky_retry(prev_sig: np.ndarray, curr_sig: np.ndarray) -> tuple[int, float]:
    """
    Retry with increasing top-skip percentages for sticky headers.
    Skip ratios: 0% → 8% → 16% → 25%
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
            return shift + skip_rows, score  # Adjust for skipped rows
    
    return 0, float('inf')  # All retries failed
```

### Step 4: Stitch Frames

```python
def stitch_frames(frames: list[np.ndarray]) -> np.ndarray:
    """
    Stitch a sequence of frames into one tall image.
    """
    if not frames:
        return np.array([])
    if len(frames) == 1:
        return frames[0]
    
    # Start with first frame
    canvas = frames[0].copy()
    prev_sig = frame_to_signature(frames[0])
    
    for i, curr_frame in enumerate(frames[1:], 1):
        curr_sig = frame_to_signature(curr_frame)
        
        # Find shift
        shift, score = find_shift_with_sticky_retry(prev_sig, curr_sig)
        
        if score == float('inf'):
            # Fallback: assume single-page scroll step
            shift = estimate_wheel_step(canvas.shape[0])
        
        # Height cap: derived from the memory budget for this frame width, so a
        # 4K-wide capture stops far earlier than a 600 px one
        if canvas.shape[0] + shift > height_cap_for(curr_frame.shape[1], curr_frame.shape[2]):
            break  # StopReason.HEIGHT_LIMIT

        # Append non-overlapping portion
        if shift < curr_frame.shape[0]:
            new_content = curr_frame[shift:]
            canvas = np.vstack([canvas, new_content])
        
        prev_sig = frame_to_signature(canvas[-prev_sig.shape[0]:])  # Update with tail
        
        # Frame cap, checked after the frame has been counted (i + 1 = frames so far)
        if i + 1 >= MAX_FRAMES:
            break  # StopReason.FRAME_LIMIT
    
    return canvas
```

---

## Why 32 Buckets?

| Buckets | 9 Real Frame Pairs Correct |
|---------|----------------------------|
| 12      | 7/9                        |
| 24      | 8/9                        |
| **32**  | **9/9**                    |
| 64      | 9/9                        |

With periodic text (line numbers `007`, `008`...), coarse buckets average away distinguishing columns. The shift search then locks onto multiples of line height, repeating sections. **32 is the cheapest configuration that passes**.

---

## Adaptive Wheel Step

One scroll notch = wildly different pixels in different apps (Qt text vs browser vs chat).

```python
class AdaptiveWheelStep:
    def __init__(self, selection_height: int):
        self.selection_height = selection_height
        self.target_overlap_ratio = 0.45  # Target ~45% overlap
        self.current_notches = 1
        self.last_measured_shift = None
        
    def get_notches(self) -> int:
        return max(1, min(12, self.current_notches))
    
    def update(self, measured_shift: int):
        """Called after successful stitch with actual shift."""
        if self.last_measured_shift is None:
            self.last_measured_shift = measured_shift
            # Next step: target 45% of selection height
            target = int(self.selection_height * self.target_overlap_ratio)
            self.current_notches = max(1, int(target / max(1, measured_shift)))
        else:
            # Gradual adaptation, cap 2x growth per step
            target = int(self.selection_height * self.target_overlap_ratio)
            ideal = max(1, target / max(1, measured_shift))
            self.current_notches = min(self.current_notches * 2, int(ideal))
        self.last_measured_shift = measured_shift
```

---

## Failure Handling (Code-Based, Not String-Based)

```python
class StopReason(str, Enum):
    NO_CHANGE = "no_change"        # Wheel didn't move content
    NO_OVERLAP = "no_overlap"      # Scrolled too far / mid-animation
    AMBIGUOUS = "ambiguous"        # Multiple equally good shifts
    FRAME_LIMIT = "frame_limit"    # Hit the 999-frame cap
    HEIGHT_LIMIT = "height_limit"  # Hit the derived canvas-height cap

# Never worth retrying: the capture really is over.
FATAL_REASONS = frozenset({"height_limit", "frame_limit", "frame_too_small"})

# ui/scroll_capture.py — the decision is keyed on the reason code, so it never
# depends on the display language.
MAX_RETRIES = 4

def _can_retry(self, code: str) -> bool:
    return self._retries < MAX_RETRIES and code not in FATAL_REASONS

def _retry(self, code: str) -> bool:
    if not self._can_retry(code):
        return False
    self._retries += 1
    if code == StopReason.NO_CHANGE.value:
        send_wheel(self._notches_used)             # wheel never landed: resend
    elif code in (StopReason.NO_OVERLAP.value, StopReason.AMBIGUOUS.value):
        self._notches_used = max(MIN_NOTCHES, self._notches_used // 2)  # step too big
```

---

## Hard Caps

| Cap | Value | Reason |
|-----|-------|--------|
| Max frames | 999 | Product cap on how many frames one capture may take |
| Canvas height cap | `max(20,000 px, 512 MB ÷ (width × channels))` | 999 frames at 4K width would need a three-million-pixel-tall canvas, so the cap is derived from a 512 MB memory budget; 20,000 px is only the floor |
| Retry limit | 4 per frame | Consecutive failures on one frame, reset once a frame stitches; `height_limit`, `frame_limit` and `frame_too_small` are never retried |

---

## Limitations (Honest)

Scroll capture is **best-effort v1.0**. It fails on:
- **Virtualized lists** (React Virtual, Flutter ListView) — items not in DOM until scrolled into view
- **Lazy-loaded images** — content appears after scroll stops
- **Custom scroll animations** — non-standard scroll behavior
- **Sticky sidebars** — horizontal sticky elements break vertical-only signature

**Region capture is the reliable fallback**. The app tells you this upfront.

---

## Performance

| Metric | Value |
|--------|-------|
| Signature computation | ~0.5ms/frame |
| Shift search (32 buckets, 1080p) | ~1ms/frame |
| Stitching 50 frames | ~50-100ms total |
| Memory (20k px canvas) | ~50MB |

---

<div class="series-nav">
<p>CaptureOCR Engineering Deep Dives · 5 parts</p>
<ol>
<li><a href="/tech/architecture-local-first-ocr-app/">CaptureOCR Architecture: Building a Local-First Windows OCR Application</a></li>
<li><a href="/tech/pp-ocrv6-onnx-runtime-integration/">Integrating PP-OCRv6 with ONNX Runtime: A Practical Guide</a></li>
<li><a href="/tech/multi-region-capture-dpi-windows/">Multi-Region Capture &amp; DPI Handling on Windows</a></li>
<li><a href="/tech/scrolling-capture-row-signature-stitching/">Scrolling Capture Implementation: Row-Signature Stitching</a> ←</li>
<li><a href="/tech/export-system-markdown-csv-session-package/">Export System Design: Structured Output for OCR Results</a></li>
</ol>
</div>

---

## Resources

- **CaptureOCR**: [Microsoft Store](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US)
- **OpenCV MAE**: [docs.opencv.org](https://docs.opencv.org/4.x/d4/dc6/tutorial_py_template_matching.html)

---

*Disclosure: I'm the developer of CaptureOCR. This is a paid product ($11.99 one-time). The application source code is not public — the repository serves as the product page and issue tracker.*
