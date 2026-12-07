"""场景 A：开发与技术支持 —— 三组长尾文章（中英各一）。

只放内容，不碰文件系统；由 tools/gen_posts.py 渲染成 blog/*.md 与 zh/blog/*.md。
块类型见 gen_posts.render_body()。
"""

DATE = "2026-12-07"

POSTS: list[dict] = [
    {
        "slug": "screenshot-code-to-text",
        "date": DATE,
        "tags_en": ["screenshot-ocr", "code", "log", "proofreading"],
        "tags_zh": ["截图ocr", "代码", "日志", "校对"],
        "title_zh": "从代码和日志截图里捞文字：哪些字符一定会错，怎么校对",
        "title_en": "Screenshot Code to Text on Windows: Which Characters Break OCR",
        "desc_zh": "文章截图错两个字还能读，代码错两个字符就编译不过。这篇讲清等宽字体下哪些字符族必然出错、三件能提高正确率的事，以及怎么用会话包里的坐标把缩进还原回来。",
        "desc_en": "A prose screenshot survives two wrong characters. Code does not. Here is which character families always break, three things that actually raise accuracy, and how to recover indentation from the coordinates inside a session package.",
        "body_zh": [
            ("p", "把一段报错、一屏日志、一个配置片段截成图，再把它变回能粘进编辑器的文本——这是截图 OCR 最实用、也最容易翻车的场景。文章截图错两个字还能读，代码错两个字符就编译不过。"),
            ("p", "这篇只讲三件事：哪些错误是必然的，哪些是可以避免的，以及缩进丢了以后怎么找回来。"),
            ("h2", "为什么代码截图比正文截图难"),
            ("ul", [
                "**符号密度高。** 一行 80 个字符里可能有一半是括号、点号、下划线、引号。每一个都是独立字形，错一个就断。",
                "**等宽字体在小字号下把相似字形糊平。** `l`、`I`、`1` 在等宽字体里宽度一样，12px 下笔画数差异被抗锯齿吃掉。",
                "**缩进是空白。** OCR 只认字形，空白不产生字形，所以缩进天然不进结果。",
                "**行号常被一起框进去。** 框选区稍微往左一点，每行前面就多一列数字，粘进编辑器要逐行删。",
            ]),
            ("table", [
                ["难点", "后果", "能不能避免"],
                ["符号密集", "括号、引号错位，语法直接报错", "能：放大字号后再截，或切精准模式"],
                ["字形相似", "l/I/1、O/0 互换", "只能减轻：校对时按字符族批量查"],
                ["缩进丢失", "代码块粘进去全部顶格", "能：从会话包的坐标还原（见下文）"],
                ["行号混入", "每行多一个数字", "能：框选时避开行号列"],
            ]),
            ("h2", "一定会错的字符族"),
            ("p", "下面这些不是偶发错误，是这套识别流程的结构性弱点。知道它们在哪，校对就有顺序。"),
            ("table", [
                ["字符族", "常见误识", "原因"],
                ["l / I / 1", "三者互换", "等宽字体下宽度相同，小字号笔画差异消失"],
                ["O / 0", "互换", "0 的斜杠或内部点被抗锯齿抹掉"],
                ["rn / m", "互认", "相邻字符笔画粘连"],
                ["{} [] ()", "半边丢失", "括号顶底笔画细，二值化时断线"],
                ["_ / -", "互换", "都贴在基线上，高度接近"],
                ["全角 / 半角标点", "混淆", "中文输入法环境下的常见残留"],
                ["形近汉字", "如「己 / 已 / 巳」", "中文注释里的高频错误"],
            ]),
            ("h2", "三件真的能提高正确率的事"),
            ("ol", [
                "**先放大，再截图。** OCR 吃的是像素。把编辑器字号从 12px 调到 16px，或者在 125% 缩放下截图，送进模型的字形就多出三成像素。这一步的收益比换任何模式都大。",
                "**别把行号框进去。** 一个区域只框代码正文。行号列在导出里就是每行开头多出来的数字，删起来比重框一次贵得多。",
                "**切精准模式。** 精准模式用 30 MB 的 small 模型，实测字符准确率 99.69%，极速模式 99.24%；代价是单区域延迟从约 79 ms 涨到约 258 ms。几行代码值得多等 0.2 秒。",
            ]),
            ("figure", {
                "slug": "screenshot-code-to-text",
                "alt_zh": "CaptureOCR 的文本卡片显示识别结果，命中的行被高亮和圈注，可以直接在卡片里改字",
                "alt_en": "CaptureOCR text card showing recognized lines with highlights and circles drawn on top, editable in place",
                "cap_zh": "识别结果落在一张可编辑的文本卡片上：先圈出可疑行，再在卡片里直接改字，改完的文字会随导出生效。",
                "cap_en": "Results land in an editable text card. Circle the suspicious line, fix the text in place, and the correction is what gets exported.",
            }),
            ("h2", "缩进怎么找回来"),
            ("p", "Markdown 和 CSV 导出里只有**区域**坐标，没有每一行的坐标，所以缩进在表格里是丢的。但会话包 `.snipx` 里不是：它是个 zip，`session.json` 保留了每一行的归一化包围盒 `box: [x0, y0, x1, y1]`（0~1，相对该区域图像），`x0` 就是这行文字相对左边的位置。"),
            ("p", "换句话说，缩进没有被识别，但它被记录下来了。等宽字体下，把 `x0` 乘以区域宽度、再除以字符宽度，就是这行的空格数："),
            ("pre", """import json, zipfile
from pathlib import Path

# .snipx 就是 zip：session.json + img/*.png + ocr-batch.md + ocr-batch.csv
with zipfile.ZipFile("handover.snipx") as zf:
    session = json.loads(zf.read("session.json"))

CHAR_W = 8.4  # 等宽字体 14px 下的单字符宽度，按你的截图实测调整

for sel in session["selections"]:
    res = session["results"].get(str(sel["index"])) or session["results"].get(sel["index"])
    if not res or res.get("error"):
        continue
    width = sel["rect_phys"][2]
    for line in res["lines"]:
        x0 = line["box"][0] * width
        indent = max(0, round(x0 / CHAR_W))
        print(" " * indent + line["text"])""", "python"),
            ("p", "两个注意点：中文注释是全角字符，会把 `x0 / CHAR_W` 的估算拉偏，遇到含中文的行要单独处理；另外这段只还原了行首缩进，行内对齐（比如连续的赋值号）仍然要手工调。"),
            ("video", {
                "slug": "screenshot-code-to-text",
                "cap_zh": "演示（产品实录）：框选一段文字 → 批量识别 → 结果进入文本卡片，可直接编辑后导出。",
                "cap_en": "Demo (real capture): drag a region, recognize it, edit the result in the text card, then export.",
            }),
            ("h2", "校对按这个顺序做"),
            ("ol", [
                "**先看置信度最低的 10%。** CSV 里 `confidence` 升序排一下，最低的几行就是最可能出错的地方。",
                "**先修符号，再修标识符。** 括号、引号、运算符错了会直接导致语法错误，变量名错了通常只是逻辑错——先解决会让程序跑不起来的那类。",
                "**缩进统一用脚本处理。** 手工补缩进是最容易出错的一步，一次跑完。",
                "**最后交给编译器或 linter。** 让它替你找剩下的问题，比肉眼扫快得多。",
            ]),
            ("h2", "不该用它做的事"),
            ("ul", [
                "**整文件代码转文本。** 文件就在磁盘上，读文件比截图识别准确一万倍。",
                "**从手机拍的代码照片里提文本。** 这是文档扫描的活，不是截图工具的活。",
                "**指望保留语法高亮。** 导出是纯文本，颜色不在里面。",
                "**指望它理解语义。** 它给的是字符，不是 AST。",
            ]),
            ("p", "相关阅读：[把界面文案批量抽成 i18n 词表](/zh/blog/ui-strings-to-i18n-csv/)、[用会话包交接截图](/zh/blog/session-package-snipx-handoff/)、[极速模式还是精准模式](/zh/blog/fast-vs-accurate-ocr-mode/)。见[定价页](/zh/pricing/)。"),
        ],
        "body_en": [
            ("p", "Screenshotting an error message, a screen of logs, or a config snippet and turning it back into text you can paste into an editor is the most useful thing a screenshot OCR tool does — and the easiest to get wrong. A prose screenshot survives two bad characters. Code does not."),
            ("p", "This article covers three things only: which errors are structural, which are avoidable, and how to get indentation back after it is lost."),
            ("h2", "Why code screenshots are harder than prose"),
            ("ul", [
                "**Symbol density.** Half of an 80-character line can be brackets, dots, underscores and quotes. Each one is its own glyph, and one bad glyph breaks the line.",
                "**Monospace fonts flatten similar glyphs at small sizes.** `l`, `I` and `1` share the same advance width; at 12px, antialiasing erases the stroke-count difference.",
                "**Indentation is whitespace.** OCR only sees glyphs. Whitespace produces none, so indentation never enters the result.",
                "**Line numbers get dragged in.** Frame ten pixels too far left and every line gains a leading number you have to delete by hand.",
            ]),
            ("table", [
                ["Difficulty", "Consequence", "Avoidable?"],
                ["Symbol density", "Brackets and quotes shift, syntax errors follow", "Yes: enlarge the text before capturing, or use Accurate mode"],
                ["Similar glyphs", "l/I/1 and O/0 swap", "Mitigate: proofread by character family"],
                ["Lost indentation", "Pasted block is flush left", "Yes: recover from session-package coordinates"],
                ["Line numbers mixed in", "Extra column of digits", "Yes: frame away from the gutter"],
            ]),
            ("h2", "Character families that always break"),
            ("p", "These are not occasional mistakes; they are structural weaknesses of the pipeline. Knowing where they are gives you a proofreading order."),
            ("table", [
                ["Family", "Typical error", "Why"],
                ["l / I / 1", "Swap freely", "Identical advance width; stroke differences vanish at small sizes"],
                ["O / 0", "Swap", "The slash or dot inside 0 is erased by antialiasing"],
                ["rn / m", "Merge", "Adjacent strokes touch"],
                ["{} [] ()", "Half a bracket lost", "Thin top and bottom strokes break during binarization"],
                ["_ / -", "Swap", "Both sit on the baseline at similar height"],
                ["Full-width punctuation", "Confused with half-width", "Common residue of CJK input methods"],
                ["Look-alike CJK", "e.g. 己 / 已 / 巳", "High-frequency error inside Chinese comments"],
            ]),
            ("h2", "Three things that measurably help"),
            ("ol", [
                "**Enlarge before you capture.** OCR eats pixels. Going from 12px to 16px in the editor, or capturing at 125% scaling, hands the model roughly 30% more pixels per glyph. This beats any mode switch.",
                "**Keep the gutter out.** One region for code body only. Line numbers become a leading digit on every exported row, and deleting them costs more than re-framing.",
                "**Switch to Accurate mode.** Accurate uses the 30 MB small model: measured character accuracy 99.69% versus 99.24% for Fast, at roughly 258 ms versus 79 ms per region. For a few dozen lines, 0.2 s is worth it.",
            ]),
            ("figure", {
                "slug": "screenshot-code-to-text",
                "alt_zh": "CaptureOCR 的文本卡片显示识别结果，命中的行被高亮和圈注，可以直接在卡片里改字",
                "alt_en": "CaptureOCR text card showing recognized lines with highlights and circles drawn on top, editable in place",
                "cap_zh": "识别结果落在一张可编辑的文本卡片上：先圈出可疑行，再在卡片里直接改字，改完的文字会随导出生效。",
                "cap_en": "Results land in an editable text card. Circle the suspicious line, fix the text in place, and the correction is what gets exported.",
            }),
            ("h2", "Recovering indentation"),
            ("p", "Markdown and CSV exports carry **region** coordinates only, not per-line coordinates, so indentation is lost in the table. The `.snipx` session package is different: it is a zip whose `session.json` keeps a normalized bounding box per line — `box: [x0, y0, x1, y1]`, 0 to 1 relative to the region image. `x0` is where the line starts."),
            ("p", "In other words, indentation is not recognized, but it is recorded. With a monospace font, `x0` times the region width divided by the character advance gives you the leading space count:"),
            ("pre", """import json, zipfile

# A .snipx is a zip: session.json + img/*.png + ocr-batch.md + ocr-batch.csv
with zipfile.ZipFile("handover.snipx") as zf:
    session = json.loads(zf.read("session.json"))

CHAR_W = 8.4  # advance width of your monospace font at capture size

for sel in session["selections"]:
    res = session["results"].get(str(sel["index"])) or session["results"].get(sel["index"])
    if not res or res.get("error"):
        continue
    width = sel["rect_phys"][2]
    for line in res["lines"]:
        x0 = line["box"][0] * width
        indent = max(0, round(x0 / CHAR_W))
        print(" " * indent + line["text"])""", "python"),
            ("p", "Two caveats. CJK comments are full-width glyphs and skew the `x0 / CHAR_W` estimate, so handle lines containing Chinese separately. And this recovers leading indentation only; intra-line alignment (a column of `=` signs, for example) still needs a manual pass."),
            ("video", {
                "slug": "screenshot-code-to-text",
                "cap_zh": "演示（产品实录）：框选一段文字 → 批量识别 → 结果进入文本卡片，可直接编辑后导出。",
                "cap_en": "Demo (real capture): drag a region, recognize it, edit the result in the text card, then export.",
            }),
            ("h2", "Proofread in this order"),
            ("ol", [
                "**Start with the lowest 10% of confidence.** Sort the CSV by `confidence` ascending; the bottom rows are where the errors live.",
                "**Fix symbols before identifiers.** A wrong bracket stops the program; a wrong variable name usually only changes behaviour. Solve the first class first.",
                "**Restore indentation with a script.** Hand-fixing indentation is the most error-prone step in the whole workflow. Do it once, in code.",
                "**Let the compiler or linter finish.** It finds the rest faster than your eyes do.",
            ]),
            ("h2", "What not to use it for"),
            ("ul", [
                "**Converting a whole source file.** The file is already on disk; reading it is infinitely more accurate than screenshotting it.",
                "**Text from phone photos of code.** That is document scanning, not screen capture.",
                "**Preserving syntax highlighting.** Export is plain text; colour is not part of it.",
                "**Understanding semantics.** It returns characters, not an AST.",
            ]),
            ("p", "Related: [Extract UI strings into an i18n CSV](/blog/ui-strings-to-i18n-csv), [hand off screenshots as a .snipx package](/blog/session-package-snipx-handoff), [Fast vs Accurate mode](/blog/fast-vs-accurate-ocr-mode)."),
        ],
    },
    {
        "slug": "screenshot-history-full-text-search",
        "date": DATE,
        "tags_en": ["screenshot-history", "full-text-search", "sqlite-fts5", "workflow"],
        "tags_zh": ["截图历史", "全文检索", "sqlite-fts5", "工作流"],
        "title_zh": "截图历史记录全文检索：三个月前的报错还能搜回来",
        "title_en": "Full-Text Search Your Screenshot History on Windows",
        "desc_zh": "截图存下来却再也找不到，是因为文件名里没有内容。讲清截图历史库怎么建、能搜到什么、搜不到什么，以及为什么中文两字查询会走降级路径。",
        "desc_en": "Screenshots get lost because filenames carry no content. How a local screenshot history index works, what it can and cannot find, and why a two-character Chinese query takes the fallback path.",
        "body_zh": [
            ("p", "三个月前你在某个系统里看到过一条报错，当时截了图，随手存进了图片文件夹。现在要写复盘，需要那条报错的原话。你知道它在硬盘上，但文件名是 `Snip_20261020_143557.png`。"),
            ("p", "这类问题的根因不是没保存，而是**保存时丢掉了内容**。截图历史库要解决的就是这一件事：让图片按里面的文字被找到。"),
            ("h2", "历史库里存了什么"),
            ("p", "每次识别完成后，应用把这次会话写进本地 SQLite：识别出的全文、一张缩略图、识别模式、时间戳、区域数量。默认保留最近 200 条，超出按时间淘汰。"),
            ("table", [
                ["字段", "用途"],
                ["识别全文", "检索的主体；进入 FTS5 索引表"],
                ["缩略图", "列表里认出是哪张截图，不用打开原图"],
                ["模式与时间", "区分「极速 / 精准」，按时间倒排"],
                ["区域数量", "判断这次是一句话还是一整页"],
            ]),
            ("p", "全部数据在本地磁盘，不上传。历史库是 Pro 功能，免费版不写入。"),
            ("figure", {
                "slug": "screenshot-history-full-text-search",
                "alt_zh": "CaptureOCR 的历史记录窗口：顶部是全文检索输入框，下面一条记录显示时间、模式、区域数量与识别文本",
                "alt_en": "CaptureOCR history window with a full-text search field on top and one record showing timestamp, mode, region count and recognized text",
                "cap_zh": "历史窗口只有一个输入框加一个结果列表：输入识别文本里的任意片段即可过滤，条目下方是那次识别的原文。",
                "cap_en": "The history window is one search field and one list: type any fragment of recognized text and the list filters down to the matching sessions.",
            }),
            ("h2", "检索是怎么实现的"),
            ("p", "底层是 SQLite 的 FTS5 虚拟表，分词器优先用 `trigram`。选它的原因很具体：中文没有空格，`unicode61` 会把一整句当成一个词，只有 `trigram` 才能让「超时」「重试」这类中文子串被命中。"),
            ("ul", [
                "`trigram` 可用时：任意 ≥3 个字符的子串都能匹配，中文、英文、混排一致。",
                "`trigram` 不可用：退回 `unicode61`，按词切分，中文长句命中率下降。",
                "两者都不可用：退回 `LIKE '%query%'` 全表扫描，200 条数据量下依然很快。",
            ]),
            ("p", "这就是「两个汉字搜不到」的原因：`trigram` 要求查询串至少 3 个字符，`超时` 只有 2 个，走的是 `LIKE` 分支。结果对，只是没走索引。数据量在几百条这个量级，感觉不出差别。"),
            ("h2", "能搜到什么，搜不到什么"),
            ("table", [
                ["查询", "能不能搜到", "说明"],
                ["报错原文里的任意片段", "能", "这是设计目标"],
                ["中文子串（≥3 字）", "能", "trigram 分词，不需要分词词典"],
                ["中文子串（2 字）", "能", "走 LIKE 降级路径"],
                ["截图里的图像内容", "不能", "只索引文字，不索引画面"],
                ["没识别过的截图", "不能", "识别是入库的前提"],
                ["已删除的历史", "不能", "删除即从索引移除"],
            ]),
            ("video", {
                "slug": "screenshot-history-full-text-search",
                "cap_zh": "演示（产品实录）：一次完整会话，从框选到识别结果进入文本卡片，识别过的内容才会进历史库。",
                "cap_en": "Demo (real capture): a full session from region drag to text card. Only recognized sessions enter the history index.",
            }),
            ("h2", "四个按钮，把历史变成工作流"),
            ("ul", [
                "**复制文本**：把这条记录的全文放进剪贴板，直接粘进工单。",
                "**复制图片**：拿回原始截图，用于附图或对比。",
                "**在新会话中打开**：把这条记录还原成一个可编辑的会话，重新框选、重新识别、重新导出。三个月前的截图，今天还能继续加工。",
                "**删除所选 / 清空**：敏感内容用完就删，索引同步移除。",
            ]),
            ("p", "「在新会话中打开」是最容易被忽略的一个。它的意义是：历史不是只读档案，而是可以重新进入的工作现场。"),
            ("h2", "让历史库真正有用的三个习惯"),
            ("ol", [
                "**截图后立刻识别。** 只截图不识别，等于没入库。自动识别开关打开，这一步就不用记。",
                "**一条报错一个区域。** 一个区域对应一条记录，检索结果才精准；整屏框成一块，搜到的是整屏。",
                "**定期清空。** 200 条上限会自己淘汰旧数据，但含敏感信息的记录不必等它淘汰。",
            ]),
            ("p", "相关阅读：[从代码和日志截图里捞文字](/zh/blog/screenshot-code-to-text/)、[用会话包交接截图](/zh/blog/session-package-snipx-handoff/)。见[定价页](/zh/pricing/)。"),
        ],
        "body_en": [
            ("p", "Three months ago you saw an error message in some internal system, took a screenshot, and dropped it into your Pictures folder. Now you are writing the post-mortem and you need the exact wording. You know the file is on disk. Its name is `Snip_20261020_143557.png`."),
            ("p", "The root cause is not that you failed to save it. It is that **saving threw away the content**. A screenshot history index exists to fix exactly that: find images by the text inside them."),
            ("h2", "What the history index stores"),
            ("p", "After each recognition the app writes the session into a local SQLite database: the full recognized text, a thumbnail, the OCR mode, a timestamp, and the region count. The last 200 entries are kept; older ones are evicted by time."),
            ("table", [
                ["Field", "Purpose"],
                ["Recognized text", "The searchable payload; goes into the FTS5 index table"],
                ["Thumbnail", "Recognize the screenshot in the list without opening the original"],
                ["Mode and timestamp", "Distinguish Fast from Accurate, sort newest first"],
                ["Region count", "Tells you whether it was one line or a whole page"],
            ]),
            ("p", "Everything stays on the local disk. History is a Pro feature; the free tier does not write to it."),
            ("figure", {
                "slug": "screenshot-history-full-text-search",
                "alt_zh": "CaptureOCR 的历史记录窗口：顶部是全文检索输入框，下面一条记录显示时间、模式、区域数量与识别文本",
                "alt_en": "CaptureOCR history window with a full-text search field on top and one record showing timestamp, mode, region count and recognized text",
                "cap_zh": "历史窗口只有一个输入框加一个结果列表：输入识别文本里的任意片段即可过滤，条目下方是那次识别的原文。",
                "cap_en": "The history window is one search field and one list: type any fragment of recognized text and the list filters down to the matching sessions.",
            }),
            ("h2", "How the search actually works"),
            ("p", "Underneath is a SQLite FTS5 virtual table, preferring the `trigram` tokenizer. The reason is specific: Chinese has no spaces, so `unicode61` treats a whole sentence as one token. Only `trigram` lets a Chinese substring like 超时 or 重试 match."),
            ("ul", [
                "`trigram` available: any substring of 3+ characters matches, identically for Chinese, English and mixed text.",
                "`trigram` unavailable: falls back to `unicode61`, which tokenizes by word; Chinese hit rate drops.",
                "Neither available: falls back to `LIKE '%query%'` full scan, still fast at 200 rows.",
            ]),
            ("p", "That explains the \"two Chinese characters do not match\" complaint: `trigram` requires a query of at least 3 characters. 超时 is 2, so the query takes the `LIKE` branch. The result is still correct, it just skips the index. At a few hundred rows you cannot feel the difference."),
            ("h2", "What it finds, what it does not"),
            ("table", [
                ["Query", "Found?", "Why"],
                ["Any fragment of the error text", "Yes", "This is the design goal"],
                ["Chinese substring, 3+ characters", "Yes", "trigram tokenizer, no dictionary needed"],
                ["Chinese substring, 2 characters", "Yes", "LIKE fallback path"],
                ["Visual content of the screenshot", "No", "Text is indexed, pixels are not"],
                ["Screenshots never recognized", "No", "Recognition is the precondition for indexing"],
                ["Deleted history", "No", "Deletion removes the index row too"],
            ]),
            ("video", {
                "slug": "screenshot-history-full-text-search",
                "cap_zh": "演示（产品实录）：一次完整会话，从框选到识别结果进入文本卡片，识别过的内容才会进历史库。",
                "cap_en": "Demo (real capture): a full session from region drag to text card. Only recognized sessions enter the history index.",
            }),
            ("h2", "Four buttons that turn history into a workflow"),
            ("ul", [
                "**Copy text**: the full text of that session goes to the clipboard, ready for a ticket.",
                "**Copy image**: get the original screenshot back for an attachment or a comparison.",
                "**Open in new session**: restore the entry as an editable session — re-frame, re-recognize, re-export. A screenshot from three months ago is still workable today.",
                "**Delete selected / Clear all**: remove sensitive material and the index rows with it.",
            ]),
            ("p", "\"Open in new session\" is the one people miss. Its point is that history is not a read-only archive; it is a work site you can walk back into."),
            ("h2", "Three habits that make history useful"),
            ("ol", [
                "**Recognize immediately after capturing.** A screenshot that was never recognized is not in the index. Leave auto-recognize on and you never have to remember.",
                "**One error per region.** One region, one record, precise search results. Frame the whole screen as a single region and you will match the whole screen.",
                "**Clear it out periodically.** The 200-entry cap evicts old rows on its own, but sensitive records do not need to wait for eviction.",
            ]),
            ("p", "Related: [Screenshot code to text](/blog/screenshot-code-to-text), [hand off screenshots as a .snipx package](/blog/session-package-snipx-handoff)."),
        ],
    },
    {
        "slug": "session-package-snipx-handoff",
        "date": DATE,
        "tags_en": ["snipx", "handover", "session-package", "support"],
        "tags_zh": ["snipx", "交接", "会话包", "支持"],
        "title_zh": "用 .snipx 会话包交接截图：图、文字、坐标一起给出去",
        "title_en": "Hand Off Screenshots as a .snipx Session Package",
        "desc_zh": "发一堆 PNG 给对方，等于让对方重新框选一遍。会话包把原图、识别文本、每行坐标与置信度、区域顺序打成一个 zip，打开就能继续干活。",
        "desc_en": "Sending a folder of PNGs forces the other person to redo your framing. A session package bundles the originals, the recognized text, per-line boxes and confidence, and the region order into one zip you can reopen.",
        "body_zh": [
            ("p", "把问题现场交给别人，最常见的做法是截几张图发过去。对方收到三张 PNG，然后开始问：这张是哪一步？你说的「第三行」是哪一行？那个数字是哪里来的？"),
            ("p", "问题不在图，在于**图里没有你的判断**。你框了哪些区域、按什么顺序、每块文字识别成了什么、哪几行你不确定——这些信息都在你脑子里，没在图里。"),
            ("h2", "会话包里到底装了什么"),
            ("p", "`.snipx` 是一个 zip，展开是四样东西："),
            ("table", [
                ["成员", "内容", "给谁用"],
                ["`session.json`", "每个区域的物理坐标、屏幕序号、缩放比；每行文字的归一化包围盒、置信度、行号；识别模式与耗时", "要复现或写脚本的人"],
                ["`img/*.png`", "每个区域的原始截图，按区域号命名", "要核对原图的人"],
                ["`ocr-batch.md`", "Markdown 表格：编号、区域坐标、行号、置信度、文本", "直接贴进文档或 issue"],
                ["`ocr-batch.csv`", "同样的数据，CSV（UTF-8 BOM），列更全", "要进 Excel 或 Python 的人"],
            ]),
            ("p", "关键在 `session.json`。它保留了每行文字的归一化坐标 `box: [x0, y0, x1, y1]`（0~1，相对该区域图像）。这是普通截图永远给不了的信息：**这一行在区域里的哪个位置**。"),
            ("figure", {
                "slug": "session-package-snipx-handoff",
                "alt_zh": "CaptureOCR 的导出菜单与另存为对话框：文件名按命名模板生成，保存类型为 PNG",
                "alt_en": "CaptureOCR export menu and Save As dialog, with a filename generated from the naming template",
                "cap_zh": "导出走系统「另存为」：默认目录与文件名都来自设置里的命名模板，直接回车即落在默认位置。会话包与四种导出格式共用这个对话框。",
                "cap_en": "Export goes through the system Save As dialog. The default folder and filename come from the naming template in Settings, so Enter accepts them. The session package shares this dialog with the four export formats.",
            }),
            ("h2", "它和「发一堆 PNG」的差别"),
            ("table", [
                ["信息", "发 PNG", "发 .snipx"],
                ["原图", "有", "有"],
                ["哪块是哪块、顺序如何", "靠文件名或口头说明", "区域编号写在 JSON 和表格里"],
                ["识别文本", "没有", "有，且与区域一一对应"],
                ["每行位置与置信度", "没有", "有"],
                ["对方能否直接接着改", "要重新框选", "能，导入后就是可编辑会话"],
            ]),
            ("h2", "什么时候值得打包"),
            ("ul", [
                "**跨时区交接。** 你下班，同事接手。对方不需要再问你任何关于「你框了哪里」的问题。",
                "**缺陷复现。** 附上会话包，对方能按坐标回到同一块界面区域，复现路径一致。",
                "**审计留档。** 三个月后要证明「当时看到的是这行字」，包里有原图、有识别结果、有坐标。",
                "**给外包或乙方。** 只给会话包，不给整个屏幕的截图，暴露面更小。",
            ]),
            ("video", {
                "slug": "session-package-snipx-handoff",
                "cap_zh": "演示（产品实录）：导出流程，从导出菜单到另存为对话框，会话包与 Markdown / CSV 走同一条路径。",
                "cap_en": "Demo (real capture): the export path from the Export menu to the Save As dialog. The session package takes the same route as Markdown and CSV.",
            }),
            ("h2", "打包之前必须做的一件事"),
            ("p", "会话包里有**原图**。原图里有你没注意到的信息：窗口标题、侧边栏里的客户名、通知气泡、任务栏上的其他文件名。"),
            ("p", "如果这次交接涉及外部人员，先在应用里用马赛克或模糊工具把敏感区域盖掉，再导出会话包。注意：标注作用在导出的图片上，OCR 仍然跑在原图上——所以遮盖不会影响文字结果，但也意味着**你盖掉的内容仍然在 `ocr-batch.md` 里**。真要脱敏，遮盖之后重新识别，或者直接删掉那一行的文本。"),
            ("h2", "接收方怎么用"),
            ("ol", [
                "导入会话包，得到一个和发送方完全一样的会话：同样的区域、同样的顺序、同样的识别结果。",
                "在文本卡片里继续改字，改动随下一次导出生效。",
                "需要重新识别时点「重试失败项」或整批重识别，坐标不变，只是文字重算。",
                "处理完再把包导出一次，形成「发出 → 处理 → 回传」的闭环。",
            ]),
            ("p", "相关阅读：[用历史记录全文检索找回三个月前的截图](/zh/blog/screenshot-history-full-text-search/)、[从代码和日志截图里捞文字](/zh/blog/screenshot-code-to-text/)。见[定价页](/zh/pricing/)。"),
        ],
        "body_en": [
            ("p", "The usual way to hand off a problem is to screenshot a few times and send the files. The other person receives three PNGs and starts asking: which step is this one? Which line do you mean by \"the third line\"? Where did that number come from?"),
            ("p", "The images are not the problem. The problem is that **your judgement is not in them**: which regions you framed, in what order, what each block recognized as, which lines you are unsure about. All of that lives in your head, not in the file."),
            ("h2", "What a session package actually contains"),
            ("p", "A `.snipx` is a zip. Unzip it and there are four things:"),
            ("table", [
                ["Member", "Contents", "Who it is for"],
                ["`session.json`", "Physical rect, screen index and DPR per region; normalized box, confidence and line number per line; OCR mode and timing", "Anyone reproducing the session or scripting against it"],
                ["`img/*.png`", "The original screenshot of each region, named by region number", "Anyone checking against the source"],
                ["`ocr-batch.md`", "Markdown table: index, region coordinates, line number, confidence, text", "Paste straight into a doc or an issue"],
                ["`ocr-batch.csv`", "The same data as CSV (UTF-8 BOM) with more columns", "Excel or Python"],
            ]),
            ("p", "The important part is `session.json`. It keeps a normalized box per line — `box: [x0, y0, x1, y1]`, 0 to 1 relative to the region image. That is information a plain screenshot can never carry: **where inside the region this line sits**."),
            ("figure", {
                "slug": "session-package-snipx-handoff",
                "alt_zh": "CaptureOCR 的导出菜单与另存为对话框：文件名按命名模板生成，保存类型为 PNG",
                "alt_en": "CaptureOCR export menu and Save As dialog, with a filename generated from the naming template",
                "cap_zh": "导出走系统「另存为」：默认目录与文件名都来自设置里的命名模板，直接回车即落在默认位置。会话包与四种导出格式共用这个对话框。",
                "cap_en": "Export goes through the system Save As dialog. The default folder and filename come from the naming template in Settings, so Enter accepts them. The session package shares this dialog with the four export formats.",
            }),
            ("h2", "How it differs from sending PNGs"),
            ("table", [
                ["Information", "PNGs", ".snipx"],
                ["Original images", "Yes", "Yes"],
                ["Which block is which, and in what order", "Filename convention or a verbal note", "Region indices in JSON and in the tables"],
                ["Recognized text", "No", "Yes, one-to-one with regions"],
                ["Per-line position and confidence", "No", "Yes"],
                ["Can the receiver keep editing", "Must re-frame everything", "Yes: import gives an editable session"],
            ]),
            ("h2", "When packaging is worth it"),
            ("ul", [
                "**Cross-timezone handover.** You log off, a colleague picks it up, and they never have to ask where you framed.",
                "**Bug reproduction.** With the package attached, the other person returns to the same screen region by coordinate, so the reproduction path matches.",
                "**Audit trail.** Three months later you need to prove \"this is the line I saw\". The package has the image, the recognized text and the coordinates.",
                "**Contractors.** Send the package, not a full-screen capture; the exposed surface is smaller.",
            ]),
            ("video", {
                "slug": "session-package-snipx-handoff",
                "cap_zh": "演示（产品实录）：导出流程，从导出菜单到另存为对话框，会话包与 Markdown / CSV 走同一条路径。",
                "cap_en": "Demo (real capture): the export path from the Export menu to the Save As dialog. The session package takes the same route as Markdown and CSV.",
            }),
            ("h2", "One thing to do before packaging"),
            ("p", "The package contains the **original images**, and originals contain things you did not notice: window titles, a customer name in the sidebar, a notification toast, other filenames on the taskbar."),
            ("p", "If the handover goes outside your team, cover the sensitive area with the mosaic or blur tool first, then export. Two consequences worth knowing: annotation applies to the exported image while OCR still runs on the original, so covering does not change the recognized text — and that means **the covered content is still in `ocr-batch.md`**. For real redaction, re-recognize after covering, or delete that line's text."),
            ("h2", "How the receiver uses it"),
            ("ol", [
                "Import the package. You get a session identical to the sender's: same regions, same order, same results.",
                "Keep editing text in the cards; changes are reflected in the next export.",
                "To recompute, use Retry for failed regions or re-recognize the batch. Coordinates stay; only text is recalculated.",
                "Export the package again when done, closing the send → work → return loop.",
            ]),
            ("p", "Related: [Full-text search your screenshot history](/blog/screenshot-history-full-text-search), [screenshot code to text](/blog/screenshot-code-to-text)."),
        ],
    },
]
