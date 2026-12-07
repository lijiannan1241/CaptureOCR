---
layout: tech
lang: zh-Hans
title: "导出系统设计：OCR 结果的结构化输出"
description: "让 OCR 结果能直接进入下一个工具：会话数据模型、Markdown / CSV / TXT 导出、`.snipx` 往返包，以及为什么表格回来的是行而不是重建的网格。"
date: 2026-12-07
author: nannan2008
tags: ["技术深度", "导出", "CSV", "Markdown"]
permalink: /zh/tech/export-system-markdown-csv-session-package/
canonical_url: https://captureocr.pages.dev/zh/tech/export-system-markdown-csv-session-package/
alt_url: /tech/export-system-markdown-csv-session-package/
image: /assets/og-cover.png
nav_section: tech
crumb_parent: 技术深度
crumb_parent_url: /zh/tech/
---

# 导出系统设计：OCR 结果的结构化输出

*CaptureOCR 如何将 OCR 行转为 Markdown 表格、CSV 与可复现的会话包*

---

## 设计目标

1. **人类可读**：Markdown 表格直接粘贴进 GitHub、Notion、Jira
2. **机器可解析**：CSV 含坐标、置信度、元数据，便于管道自动化
3. **可复现**：会话包 (`.snipx`) 支持无损往返与协作
4. **可扩展**：Schema 支持未来字段而不破坏消费端

**产品链接**：[微软商店 - CaptureOCR](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US) — ¥85 一次性购买，导出 Markdown / CSV / TXT，另可打包成 `.snipx` 会话包。

---

## 数据模型

```python
from dataclasses import dataclass
from typing import Optional
import uuid

@dataclass
class Selection:
    stable_id: int
    display_index: int
    logical_rect: QRect      # Qt 逻辑坐标
    physical_rect: QRect     # 屏幕物理像素
    screen_index: int
    dpr: float
    image: np.ndarray
    ocr_result: Optional[OcrResult] = None

@dataclass
class OcrLine:
    box: list[float]         # 归一化 [x0, y0, x1, y1] 相对于区域
    text: str
    confidence: float

@dataclass
class OcrResult:
    lines: list[OcrLine]
    model_tier: str          # "fast" 或 "accurate"
    elapsed_ms: int
    model_hash: str          # 模型文件 SHA256

@dataclass
class Session:
    session_id: str          # UUID
    created_at: str          # ISO 8601
    selections: list[Selection]
    app_version: str
    settings_snapshot: dict  # 捕获时的相关设置
```

---

## 导出格式

### 1. Markdown 表格 (人类友好)

```markdown
| # | Region (x,y,w,h) | Line | Confidence | Text |
|---|---|---|---|---|
| 1 | (120, 45, 380, 120) | 1 | 0.998 | Error 0x80070057: The parameter is incorrect |
| 1 | (120, 45, 380, 120) | 2 | 0.995 | at System.IO.File.Open(String path, FileMode mode) |
| 2 | (520, 45, 300, 80) | 1 | 0.987 | User: john.doe@company.com |
```

**生成**：
```python
def export_markdown(session: Session) -> str:
    lines = ["| # | Region (x,y,w,h) | Line | Confidence | Text |",
             "|---|---|---|---|---|"]
    
    for sel in sorted(session.selections, key=lambda s: s.display_index):
        if not sel.ocr_result:
            continue
        region = f"({sel.physical_rect.x()},{sel.physical_rect.y()},{sel.physical_rect.width()},{sel.physical_rect.height()})"
        for line_idx, line in enumerate(sel.ocr_result.lines):
            # 转义管道符和换行，生成合法 Markdown
            text = line.text.replace('|', '\\|').replace('\n', '<br>')
            lines.append(f"| {sel.display_index} | {region} | {line_idx+1} | {line.confidence:.3f} | {text} |")
    
    return "\n".join(lines)
```

**关键转义规则**：
- `|` → `\|` (破坏表格)
- `\n` → `<br>` (单元格内保留换行)
- `\\` → `\\\\` (字面反斜杠)

---

### 2. CSV (管道友好)

```csv
session_id,index,x,y,w,h,line_index,confidence,text,mode,elapsed_ms,model_hash
a1b2c3d4,1,120,45,380,120,1,0.998,"Error 0x80070057: The parameter is incorrect",fast,78,a1b2c3d4e5f6...
a1b2c3d4,1,120,45,380,120,2,0.995,"at System.IO.File.Open(String path, FileMode mode)",fast,78,a1b2c3d4e5f6...
a1b2c3d4,2,520,45,300,80,1,0.987,"User: john.doe@company.com",fast,65,a1b2c3d4e5f6...
```

**特性**：
- **UTF-8 BOM** (`\ufeff`) —— Excel 正确打开中文
- **区域级坐标** —— 物理像素，可追溯到屏幕位置
- **逐行元数据** —— 置信度、耗时、模型哈希，供质量门控
- **稳定 session_id** —— 关联同批捕获

**生成**：
```python
import csv
from io import StringIO

def export_csv(session: Session) -> bytes:
    output = StringIO()
    # UTF-8 BOM 供 Excel
    output.write('\ufeff')
    
    writer = csv.writer(output)
    writer.writerow([
        'session_id', 'index', 'x', 'y', 'w', 'h',
        'line_index', 'confidence', 'text', 'mode', 
        'elapsed_ms', 'model_hash'
    ])
    
    for sel in sorted(session.selections, key=lambda s: s.display_index):
        if not sel.ocr_result:
            continue
        for line_idx, line in enumerate(sel.ocr_result.lines):
            writer.writerow([
                session.session_id,
                sel.display_index,
                sel.physical_rect.x(),
                sel.physical_rect.y(),
                sel.physical_rect.width(),
                sel.physical_rect.height(),
                line_idx + 1,
                f"{line.confidence:.3f}",
                line.text,
                sel.ocr_result.model_tier,
                sel.ocr_result.elapsed_ms,
                sel.ocr_result.model_hash
            ])
    
    return output.getvalue().encode('utf-8-sig')  # utf-8-sig 自动加 BOM
```

---

### 3. 会话包 (`.snipx`) —— 可复现与协作

一个 ZIP 文件，包含：

```
session.snipx (ZIP)
├── session.json          # 完整会话数据 (见下)
├── regions/
│   ├── 001.png           # 原始捕获 (无损 PNG)
│   ├── 002.png
│   └── ...
├── export.md             # Markdown 导出
└── export.csv            # CSV 导出
```

**session.json** (完整往返数据)：
```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2026-10-27T14:30:00Z",
  "app_version": "1.0.0.0",
  "settings_snapshot": {
    "ocr_tier": "fast",
    "auto_ocr": true,
    "hotkey": "Ctrl+Shift+X"
  },
  "selections": [
    {
      "stable_id": 0,
      "display_index": 1,
      "logical_rect": [120, 45, 380, 120],
      "physical_rect": [180, 67, 570, 180],
      "screen_index": 0,
      "dpr": 1.5,
      "ocr_result": {
        "lines": [
          {
            "box": [0.1, 0.2, 0.9, 0.4],
            "text": "Error 0x80070057: The parameter is incorrect",
            "confidence": 0.998
          }
        ],
        "model_tier": "fast",
        "elapsed_ms": 78,
        "model_hash": "a1b2c3d4e5f6..."
      }
    }
  ]
}
```

**为什么 ZIP + JSON + PNG？**
- **无损**：原始像素保留，支持换设置重跑 OCR
- **便携**：单文件，无外部依赖
- **协作**：发 `.snipx` 给同事 → CaptureOCR 打开 → 继续编辑/导出
- **可审计**：`model_hash` 检测模型漂移；`settings_snapshot` 记录意图

**生成**：
```python
import zipfile
import json
from pathlib import Path

def export_snipx(session: Session, output_path: Path):
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # session.json
        zf.writestr('session.json', json.dumps(session.to_dict(), indent=2))
        
        # 区域图片
        for sel in session.selections:
            if sel.image is not None:
                img_bytes = cv2.imencode('.png', sel.image)[1].tobytes()
                filename = f"regions/{sel.display_index:03d}.png"
                zf.writestr(filename, img_bytes)
        
        # Markdown & CSV
        zf.writestr('export.md', export_markdown(session))
        zf.writestr('export.csv', export_csv(session).decode('utf-8-sig'))
```

---

## 导入 `.snipx` (往返复现)

```python
def import_snipx(file_path: Path) -> Session:
    with zipfile.ZipFile(file_path, 'r') as zf:
        # 读 session.json
        session_data = json.loads(zf.read('session.json'))
        session = Session.from_dict(session_data)
        
        # 读区域图片
        for sel in session.selections:
            img_name = f"regions/{sel.display_index:03d}.png"
            if img_name in zf.namelist():
                img_bytes = zf.read(img_name)
                sel.image = cv2.imdecode(np.frombuffer(img_bytes, np.uint8), cv2.IMREAD_COLOR)
    
    return session
```

**导入后**：用户看到所有区域、标注、OCR 结果完全复现。可换设置重新导出（如切到精准模式）。

---

## 格式对比

| 特性 | Markdown | CSV | `.snipx` |
|------|----------|-----|----------|
| 人类可读 | ✅ | ⚠️ | ❌ |
| Excel 友好 | ❌ | ✅ (带 BOM) | ⚠️ (解压 CSV) |
| 坐标 | 仅区域级 | 仅区域级 | 区域 + 逐行框 |
| 逐行置信度 | ✅ | ✅ | ✅ |
| 原始图片 | ❌ | ❌ | ✅ |
| 标注 | ❌ | ❌ | ✅ (在 JSON) |
| 往返复现 | ❌ | ❌ | ✅ |
| 协作 | 复制粘贴 | 文件分享 | 单文件 |
| 管道自动化 | ❌ | ✅ | ⚠️ (需先解压) |

---

## 故意的限制：逐行输出，非表格重建

**现状**：4×6 表格变成带区域坐标的文本行，而非 4×6 网格。

**原因**：单元格合并与列推断需要版面分析 —— 大得多的工程。逐行输出可预测、低成本。

**用户绕法**：Excel 透视 CSV → 手动重建表格。

**未来**：可选版面分析插件 (独立包)。

---

<div class="series-nav">
<p>CaptureOCR 技术深度 · 共 5 篇</p>
<ol>
<li><a href="/zh/tech/architecture-local-first-ocr-app/">CaptureOCR 架构设计：构建本地优先的 Windows OCR 应用</a></li>
<li><a href="/zh/tech/pp-ocrv6-onnx-runtime-integration/">PP-OCRv6 与 ONNX Runtime 集成实战</a></li>
<li><a href="/zh/tech/multi-region-capture-dpi-windows/">Windows 上的多区域捕获与 DPI 处理</a></li>
<li><a href="/zh/tech/scrolling-capture-row-signature-stitching/">滚动捕获实现：行签名拼接</a></li>
<li><a href="/zh/tech/export-system-markdown-csv-session-package/">导出系统设计：OCR 结果的结构化输出</a> ←</li>
</ol>
</div>

---

## 资源链接

- **CaptureOCR**：[微软商店](https://apps.microsoft.com/detail/9pbp8vbg4rj1?cid=DevShareMCLPCS&hl=zh-CN&gl=US)
- **RFC 4180 (CSV)**：[rfc-editor.org](https://www.rfc-editor.org/rfc/rfc4180)
- **Markdown 表格**：[github.github.com/gfm](https://github.github.com/gfm/#tables-extension-)

---

*声明：我是 CaptureOCR 的开发者。这是一款付费产品 (一次性 ¥85)。应用源码暂未公开，仓库仅作为产品页与问题追踪器使用。*
