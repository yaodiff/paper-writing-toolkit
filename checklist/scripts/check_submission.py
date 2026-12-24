#!/usr/bin/env python3
"""check_submission.py — 投稿前自动检查（仅使用 Python 3 标准库）。

扫描论文目录或单个文件，输出 PASS/WARN/FAIL 报告。

退出码：
  0  没有 FAIL（可能有 WARN）
  1  存在 FAIL
  2  用法或输入错误

检查边界见同目录 README.md：本脚本只做可机检的启发式检查，
不能替代人工复核、统计判断与目标会议/期刊的官方要求。
"""

from __future__ import annotations

import argparse
import datetime as _dt
import os
import re
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

FAIL = "FAIL"
WARN = "WARN"
PASS = "PASS"
INFO = "INFO"

# 常见排版宽度（英寸），用于按图片声明宽度估算 dpi。
DEFAULT_TEXTWIDTH_IN = 7.0
DEFAULT_COLUMNWIDTH_IN = 3.5
DEFAULT_MIN_DPI = 300
# 未声明宽度时，按单栏 3.5in @300dpi 估算的像素下限。
SINGLE_COL_MIN_PX = int(DEFAULT_COLUMNWIDTH_IN * DEFAULT_MIN_DPI)

TEX_SUFFIXES = {".tex"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".pdf", ".eps", ".svg", ".tif", ".tiff", ".gif"}
BIB_SUFFIXES = {".bib"}
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv"}

STATUS_FILE_CANDIDATES = [
    "checklist-status.md",
    "checklist_status.md",
    "submission-checklist.md",
    "CHECKLIST.status.md",
]


@dataclass
class Finding:
    severity: str
    file: str
    message: str
    line: Optional[int] = None


@dataclass
class Report:
    root: str
    started_at: str
    findings: List[Finding] = field(default_factory=list)
    tex_files: int = 0
    image_refs: int = 0
    root_label: str = "."

    def add(self, severity: str, file: str, message: str, line: Optional[int] = None) -> None:
        self.findings.append(Finding(severity, file, message, line))

    def count(self, severity: str) -> int:
        return sum(1 for f in self.findings if f.severity == severity)

    def has_fail(self) -> bool:
        return self.count(FAIL) > 0


# ---------------------------------------------------------------------------
# 文本与 LaTeX 工具
# ---------------------------------------------------------------------------

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def strip_latex_comments(text: str) -> str:
    """去掉未转义的 % 行尾注释，避免注释里的 \\ref 等被误解析。"""
    out_lines: List[str] = []
    for line in text.splitlines():
        cut = -1
        for i, ch in enumerate(line):
            if ch == "%":
                backslashes = 0
                j = i - 1
                while j >= 0 and line[j] == "\\":
                    backslashes += 1
                    j -= 1
                if backslashes % 2 == 0:
                    cut = i
                    break
        out_lines.append(line if cut < 0 else line[:cut])
    return "\n".join(out_lines)


def line_number_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def rel_path(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


PLACEHOLDER_PATTERNS = [
    (re.compile(r"\{\{\s*STAT\s*:[^}]*\}\}", re.IGNORECASE), "未填充的调研统计占位符 {{STAT:...}}"),
    (re.compile(r"\[填\s*[:：][^\]]*\]", re.IGNORECASE), "未填充的作者空位 [填：...]"),
    (re.compile(r"\[\s*FILL\s*[:：][^\]]*\]", re.IGNORECASE), "未填充的作者空位 [FILL: ...]"),
    (re.compile(r"\bTODO\b", re.IGNORECASE), "TODO 标记"),
    (re.compile(r"\bFIXME\b", re.IGNORECASE), "FIXME 标记"),
    (re.compile(r"\bXXX\b"), "XXX 占位标记"),
    (re.compile(r"\bTBD\b", re.IGNORECASE), "TBD 待补标记"),
    (re.compile(r"\bplaceholder\b", re.IGNORECASE), "placeholder 占位文字"),
    (re.compile(r"lorem ipsum", re.IGNORECASE), "lorem ipsum 占位文本"),
    (re.compile(r"\?\?\?"), "连续问号占位符 ???"),
    (re.compile(r"\\\s*[A-Za-z]*[Pp]laceholder"), "LaTeX placeholder 命令"),
]

REF_PATTERN = re.compile(
    r"\\(?:eq)?ref\s*\{([^}]+)\}"
    r"|\\(?:auto|cref|Cref|vref|pageref|eqref)\s*\{([^}]+)\}"
)
CITE_PATTERN = re.compile(
    r"\\(?:cite|citep|citet|citeauthor|citeyear|nocite)\s*"
    r"(?:\[[^\]]*\]\s*)*\{([^}]+)\}"
)
LABEL_PATTERN = re.compile(r"\\label\s*\{([^}]+)\}")
INCLUDEGRAPHICS_PATTERN = re.compile(
    r"\\includegraphics(?:\[(?P<opts>[^\]]*)\])?\s*\{([^}]+)\}"
)
WIDTH_PATTERN = re.compile(
    r"width\s*=\s*([0-9]*\.?[0-9]+)?\s*"
    r"(\\columnwidth|\\textwidth|\\linewidth|\\columnwidth\b|in|cm|mm|pt|em|ex)?",
    re.IGNORECASE,
)
CAPTION_PATTERN = re.compile(r"\\caption\s*(?:\[[^\]]*\])?\s*\{")
BEGIN_ENV_PATTERN = re.compile(r"\\begin\{(figure\*?|table\*?)\}")
END_ENV_PATTERN = re.compile(r"\\end\{(figure\*?|table\*?)\}")
ENV_LABEL_PATTERN = re.compile(r"\\label\s*\{([^}]+)\}")

BEST_KEYWORDS = re.compile(
    r"(best|state[- ]of[- ]the[- ]art|second[- ]best|runner[- ]up|bold|underline|最优|次优|加粗|下划线)",
    re.IGNORECASE,
)
BEST_NOTE_KEYWORDS = re.compile(
    r"(best|second[- ]best|runner[- ]up|bold|underline|最优|次优|加粗|下划线|标记|marker|denote|indicate)",
    re.IGNORECASE,
)


def scan_tex_files(root: Path, report: Report) -> None:
    tex_files = sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in TEX_SUFFIXES
        and not any(part in SKIP_DIRS for part in p.parts)
    )
    report.tex_files = len(tex_files)
    if not tex_files:
        report.add(WARN, report.root_label, "未找到 .tex 文件；若论文为 Word/PDF，请人工核对清单。")
        return

    # 第一遍：收集全部 label 与引用（跨文件）。
    all_labels: Dict[str, List[Tuple[Path, int]]] = {}
    all_refs: List[Tuple[str, Path, int]] = []
    all_cites: List[Tuple[str, Path, int]] = []
    bib_keys: set = set()
    raw_texts: Dict[Path, str] = {}

    for tex in tex_files:
        raw = read_text(tex)
        raw_texts[tex] = raw
        clean = strip_latex_comments(raw)
        for m in LABEL_PATTERN.finditer(clean):
            key = m.group(1).strip()
            all_labels.setdefault(key, []).append((tex, line_number_at(clean, m.start())))
        for m in REF_PATTERN.finditer(clean):
            key = (m.group(1) or m.group(2) or "").strip()
            if key:
                all_refs.append((key, tex, line_number_at(clean, m.start())))
        for m in CITE_PATTERN.finditer(clean):
            for key in m.group(1).split(","):
                key = key.strip()
                if key:
                    all_cites.append((key, tex, line_number_at(clean, m.start())))

    # 收集 .bib 条目 key。
    for bib in root.rglob("*.bib"):
        if any(part in SKIP_DIRS for part in bib.parts):
            continue
        text = read_text(bib)
        for m in re.finditer(r"@\w+\s*\{\s*([^,\s]+)\s*,", text):
            bib_keys.add(m.group(1).strip())

    # 重复 label。
    for key, occurrences in all_labels.items():
        if len(occurrences) > 1:
            for tex, ln in occurrences[1:]:
                report.add(
                    FAIL, rel_path(tex, root),
                    f"重复的 \\label{{{key}}}（首次出现于 {rel_path(occurrences[0][0], root)}:{occurrences[0][1]}）",
                    ln,
                )

    # 未定义引用。
    for key, tex, ln in all_refs:
        if key not in all_labels:
            report.add(FAIL, rel_path(tex, root), f"未定义的交叉引用 \\ref{{{key}}}", ln)

    # 未定义文献引用（仅有 .bib 时才判定；无 bib 可能用 bbl，给 WARN）。
    if bib_keys:
        for key, tex, ln in all_cites:
            if key not in bib_keys:
                report.add(FAIL, rel_path(tex, root), f"未在 .bib 中找到的引用 \\cite{{{key}}}", ln)
    elif all_cites:
        report.add(
            WARN, report.root_label,
            "检测到 \\cite 但未找到 .bib 文件；若使用 .bbl 或手工文献表请人工确认。",
        )

    # 第二遍：占位符、图表环境、图片引用、best 标记。
    for tex in tex_files:
        raw = raw_texts[tex]
        clean = strip_latex_comments(raw)
        _scan_placeholders(tex, clean, root, report)
        _scan_float_environments(tex, clean, root, report)
        _scan_graphics(tex, clean, root, report)
        _scan_best_markers(tex, clean, root, report)


def _scan_placeholders(tex: Path, clean: str, root: Path, report: Report) -> None:
    for pattern, desc in PLACEHOLDER_PATTERNS:
        for m in pattern.finditer(clean):
            ln = line_number_at(clean, m.start())
            report.add(FAIL, rel_path(tex, root), f"{desc}：{m.group(0)[:60]}", ln)


def _scan_float_environments(tex: Path, clean: str, root: Path, report: Report) -> None:
    """检查 figure/table 环境是否含 caption，以及 caption 首句是否过短。"""
    for m in BEGIN_ENV_PATTERN.finditer(clean):
        env = m.group(1)
        end = clean.find(f"\\end{{{env}}}", m.end())
        block = clean[m.start(): end if end >= 0 else len(clean)]
        start_line = line_number_at(clean, m.start())
        if not CAPTION_PATTERN.search(block):
            report.add(
                FAIL, rel_path(tex, root),
                f"{env} 环境缺少 \\caption（图表必须有图注/表题）", start_line,
            )
            continue
        cap_m = CAPTION_PATTERN.search(block)
        if cap_m:
            # cap_m 位置相对于 block，需加回环境起点偏移。
            cap_brace_pos = m.start() + cap_m.end() - 1
            content = _extract_braced(clean, cap_brace_pos)
            first_sentence = re.split(r"(?<=[.!?。！？])\s+", content.strip(), maxsplit=1)[0]
            if len(first_sentence.strip()) < 12:
                report.add(
                    WARN, rel_path(tex, root),
                    f"{env} 的 caption 首句过短（{len(first_sentence.strip())} 字符），"
                    "建议首句直接陈述结论而非仅描述对象",
                    line_number_at(clean, m.start()),
                )
            # 图注中是否出现误差/n 提示（仅对 figure 给启发式 WARN）。
            if env.startswith("figure") and not re.search(
                r"(error bar|standard deviation|standard error|confidence interval|\bSD\b|\bSE\b|\bCI\b|n\s*=|样本|误差|标准差|标准误|置信区间)",
                content, re.IGNORECASE,
            ):
                report.add(
                    WARN, rel_path(tex, root),
                    f"{env} 图注未提及误差含义或样本量 n；若图中无误差棒可忽略，否则必须说明",
                    line_number_at(clean, m.start()),
                )


def _extract_braced(text: str, open_pos: int) -> str:
    """从 open_pos（指向 '{'）开始提取配对花括号内容。"""
    if open_pos >= len(text) or text[open_pos] != "{":
        return ""
    depth = 0
    for i in range(open_pos, len(text)):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_pos + 1:i]
    return text[open_pos + 1:]


def _scan_graphics(tex: Path, clean: str, root: Path, report: Report) -> None:
    tex_dir = tex.parent
    for m in INCLUDEGRAPHICS_PATTERN.finditer(clean):
        raw_name = m.group(2).strip()
        if not raw_name or raw_name.startswith(("http://", "https://")):
            continue
        report.image_refs += 1
        width_in = _parse_width(m.group("opts") or "")
        candidates = _resolve_image(raw_name, tex_dir, root)
        if not candidates:
            report.add(
                FAIL, rel_path(tex, root),
                f"\\includegraphics 引用的图片不存在：{raw_name}",
                line_number_at(clean, m.start()),
            )
            continue
        img_path = candidates[0]
        _check_image_file(img_path, raw_name, tex, root, width_in, report)


def _parse_width(options_prefix: str) -> Optional[float]:
    m = WIDTH_PATTERN.search(options_prefix)
    if not m:
        return None
    number = m.group(1)
    unit = (m.group(2) or "").lower()
    value = float(number) if number else 1.0
    # 相对宽度命令：按常见排版宽度估算（单栏/正文宽），再乘前面的系数。
    if unit in ("\\columnwidth", "\\linewidth"):
        return value * DEFAULT_COLUMNWIDTH_IN
    if unit == "\\textwidth":
        return value * DEFAULT_TEXTWIDTH_IN
    factor = {"in": 1.0, "cm": 1 / 2.54, "mm": 1 / 25.4, "pt": 1 / 72,
              "em": 10 / 72, "ex": 8 / 72}.get(unit, 1.0)
    return value * factor


def _resolve_image(name: str, tex_dir: Path, root: Path) -> List[Path]:
    """按常见 TeX 搜索路径解析图片，支持省略扩展名。"""
    name = name.strip()
    search_dirs = [tex_dir, root, root / "figures", root / "figure", root / "images",
                   root / "img", root / "figs"]
    # 去掉前导 ./
    name = name.lstrip("./")
    candidates: List[Path] = []
    seen = set()
    for base in search_dirs:
        direct = base / name
        if direct.is_file():
            candidates.append(direct)
        if direct.suffix == "":
            for ext in IMAGE_SUFFIXES:
                p = base / (name + ext)
                if p.is_file():
                    candidates.append(p)
    # 递归兜底：按文件名在 root 下查找（限制深度由 rglob 自然完成）。
    if not candidates:
        target_stem = Path(name).name
        for p in root.rglob("*"):
            if p.is_file() and p.name == target_stem:
                candidates.append(p)
            elif p.is_file() and p.stem == target_stem and p.suffix.lower() in IMAGE_SUFFIXES:
                candidates.append(p)
    unique = []
    for p in candidates:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(p)
    return unique


def _scan_best_markers(tex: Path, clean: str, root: Path, report: Report) -> None:
    """启发式：正文出现 best/second-best 比较，但同环境 caption 未说明标记规则。"""
    for m in BEGIN_ENV_PATTERN.finditer(clean):
        env = m.group(1)
        end = clean.find(f"\\end{{{env}}}", m.end())
        block = clean[m.start(): end if end >= 0 else len(clean)]
        if not BEST_KEYWORDS.search(block):
            continue
        cap_m = CAPTION_PATTERN.search(block)
        if cap_m:
            caption = _extract_braced(clean, m.start() + cap_m.end() - 1)
        else:
            caption = ""
        if not BEST_NOTE_KEYWORDS.search(caption):
            report.add(
                WARN, rel_path(tex, root),
                f"{env} 中出现最优/次优比较，但 caption 未说明加粗/下划线等标记规则；"
                "请在图注或表注中明确（脚本为启发式判断，需人工确认）",
                line_number_at(clean, m.start()),
            )


def _png_dimensions(path: Path) -> Optional[Tuple[int, int]]:
    """读取 PNG IHDR 宽高，不依赖第三方库。"""
    try:
        with path.open("rb") as fh:
            sig = fh.read(8)
            if sig != b"\x89PNG\r\n\x1a\n":
                return None
            length = struct.unpack(">I", fh.read(4))[0]
            chunk_type = fh.read(4)
            if chunk_type != b"IHDR" or length < 8:
                return None
            data = fh.read(8)
            width, height = struct.unpack(">II", data[:8])
            return width, height
    except (OSError, struct.error):
        return None


def _png_has_text_chunk(path: Path) -> bool:
    """粗略检测 PNG 是否含 tEXt/iTXt 元数据（用于提示元数据清理）。"""
    try:
        with path.open("rb") as fh:
            fh.read(8)
            while True:
                header = fh.read(8)
                if len(header) < 8:
                    return False
                length, ctype = struct.unpack(">I4s", header)
                if ctype in (b"tEXt", b"iTXt", b"zTXt"):
                    return True
                fh.seek(length + 4, os.SEEK_CUR)  # data + CRC
                if ctype == b"IEND":
                    return False
    except OSError:
        return False


def _check_image_file(
    img_path: Path,
    raw_name: str,
    tex: Path,
    root: Path,
    width_in: Optional[float],
    report: Report,
) -> None:
    suffix = img_path.suffix.lower()
    display = rel_path(img_path, root)

    if suffix == ".png":
        dims = _png_dimensions(img_path)
        if dims is None:
            report.add(WARN, display, "PNG 文件无法解析尺寸（可能损坏或为非标准 PNG）")
            return
        px_w, px_h = dims
        assumed_in = width_in if width_in else DEFAULT_COLUMNWIDTH_IN
        eff_dpi = px_w / assumed_in if assumed_in > 0 else 0
        if eff_dpi < DEFAULT_MIN_DPI:
            report.add(
                WARN, display,
                f"PNG 尺寸 {px_w}x{px_h}px，按声明宽度 {assumed_in:.2f}in 估算约 "
                f"{eff_dpi:.0f} dpi，低于常见 {DEFAULT_MIN_DPI} dpi 要求；"
                "若为矢量内容请改用 PDF/EPS/SVG",
            )
        else:
            report.add(
                PASS, display,
                f"PNG {px_w}x{px_h}px，估算约 {eff_dpi:.0f} dpi（按 {assumed_in:.2f}in 宽）",
            )
        if _png_has_text_chunk(img_path):
            report.add(
                WARN, display,
                "PNG 含文本元数据块（tEXt/iTXt/zTXt）；双盲投稿前请检查是否含作者/路径信息",
            )
    elif suffix in (".jpg", ".jpeg", ".tif", ".tiff", ".gif"):
        report.add(
            WARN, display,
            f"位图格式 {suffix}：脚本无法可靠读取其 dpi/嵌入信息，请人工确认分辨率"
            "（常见 ≥300 dpi，线稿建议更高）与色彩模式",
        )
    elif suffix in (".pdf", ".eps", ".svg"):
        report.add(
            PASS, display,
            f"矢量图格式 {suffix}：请人工确认字体已嵌入/转曲、文字未被位图化",
        )
        if suffix == ".pdf":
            _check_pdf_embedded_raster(img_path, display, report)
    else:
        report.add(WARN, display, f"未识别的图片格式 {suffix}，请人工确认")


def _check_pdf_embedded_raster(path: Path, display: str, report: Report) -> None:
    """启发式：PDF 中出现图像 XObject 时提示可能含位图（不解析压缩流）。"""
    try:
        data = path.read_bytes()
    except OSError:
        return
    if b"/Image" in data or b"/Subtype /Image" in data or b"/Subtype/Image" in data:
        report.add(
            WARN, display,
            "PDF 中检测到图像 XObject（可能整体为位图嵌入）；请确认是矢量图还是"
            "由位图导出，并人工核对分辨率与字体",
        )


def scan_standalone_images(root: Path, report: Report) -> None:
    """未被 tex 引用的图片只做信息提示；这里检查明显低分辨率的独立 PNG。"""
    referenced = set()
    for tex in root.rglob("*.tex"):
        if any(part in SKIP_DIRS for part in tex.parts):
            continue
        clean = strip_latex_comments(read_text(tex))
        for m in INCLUDEGRAPHICS_PATTERN.finditer(clean):
            referenced.add(m.group(2).strip())
    for img in root.rglob("*"):
        if not img.is_file() or img.suffix.lower() != ".png":
            continue
        if any(part in SKIP_DIRS for part in img.parts):
            continue
        if img.stem in {Path(r).stem for r in referenced}:
            continue
        dims = _png_dimensions(img)
        if dims and dims[0] < SINGLE_COL_MIN_PX:
            report.add(
                WARN, rel_path(img, root),
                f"未在 .tex 中确认引用的 PNG 仅 {dims[0]}x{dims[1]}px，"
                "若用于论文请确认分辨率；若为素材/截图可忽略",
            )


CHECKBOX_RE = re.compile(r"^\s*(?:[-*]\s*)?\[(?P<mark>[ xX])\]\s*(?P<text>.+)$")


def find_status_file(root: Path) -> Optional[Path]:
    for name in STATUS_FILE_CANDIDATES:
        candidate = root / name
        if candidate.is_file():
            return candidate
    # 递归找（限制深度）。
    for p in root.rglob("*"):
        if p.is_file() and p.name in STATUS_FILE_CANDIDATES:
            return p
    return None


def scan_checklist_status(root: Path, report: Report) -> None:
    status = find_status_file(root)
    if status is None:
        report.add(
            INFO, report.root_label,
            "未找到勾选状态文件（如 checklist-status.md）；可复制 CHECKLIST.md 后逐项勾选，"
            "脚本会统计未完成项",
        )
        return
    text = read_text(status)
    total = 0
    checked = 0
    unchecked: List[Tuple[int, str]] = []
    for i, line in enumerate(text.splitlines(), start=1):
        m = CHECKBOX_RE.match(line)
        if not m:
            continue
        total += 1
        if m.group("mark").lower() == "x":
            checked += 1
        else:
            unchecked.append((i, m.group("text").strip()[:100]))
    report.add(
        INFO, rel_path(status, root),
        f"清单勾选进度：{checked}/{total} 已完成"
        + (f"，{len(unchecked)} 项未勾选" if unchecked else "，全部已勾选"),
    )
    # 未勾选项超过阈值时给 WARN（不判 FAIL，因为清单含按要求项）。
    if unchecked:
        report.add(
            WARN, rel_path(status, root),
            f"仍有 {len(unchecked)} 项未勾选；请确认其中【必查】项已处理"
            "（脚本无法区分必查/建议/按要求，需人工核对）",
        )


def render_text(report: Report) -> str:
    lines: List[str] = []
    lines.append("=" * 72)
    lines.append("投稿前自查报告 (submission pre-check)")
    lines.append(f"扫描目标: {report.root}")
    lines.append(f"时间: {report.started_at}")
    lines.append(
        f"统计: .tex 文件 {report.tex_files} 个, 图片引用 {report.image_refs} 处, "
        f"FAIL={report.count(FAIL)} WARN={report.count(WARN)} "
        f"PASS={report.count(PASS)} INFO={report.count(INFO)}"
    )
    lines.append("=" * 72)
    order = {FAIL: 0, WARN: 1, PASS: 2, INFO: 3}
    for f in sorted(report.findings, key=lambda x: (order[x.severity], x.file, x.line or 0)):
        loc = f"{f.file}:{f.line}" if f.line else f.file
        lines.append(f"[{f.severity}] {loc}")
        lines.append(f"    {f.message}")
    lines.append("-" * 72)
    if report.has_fail():
        lines.append("结论: 存在 FAIL，必须修复后再投稿。")
    elif report.count(WARN):
        lines.append("结论: 无 FAIL，但有 WARN，请逐条人工确认。")
    else:
        lines.append("结论: 自动检查未发现问题；仍需按 CHECKLIST.md 人工复核。")
    lines.append("注意: 本脚本仅做启发式机检，不能替代人工、统计判断与官方作者指南。")
    return "\n".join(lines)


def render_markdown(report: Report) -> str:
    lines: List[str] = []
    lines.append("# 投稿前自查报告")
    lines.append("")
    lines.append(f"- 扫描目标: `{report.root}`")
    lines.append(f"- 时间: {report.started_at}")
    lines.append(
        f"- 统计: .tex 文件 {report.tex_files} 个，图片引用 {report.image_refs} 处；"
        f"**FAIL={report.count(FAIL)}**，WARN={report.count(WARN)}，"
        f"PASS={report.count(PASS)}，INFO={report.count(INFO)}"
    )
    lines.append("")
    for sev in (FAIL, WARN, PASS, INFO):
        items = [f for f in report.findings if f.severity == sev]
        if not items:
            continue
        lines.append(f"## {sev}（{len(items)}）")
        lines.append("")
        for f in sorted(items, key=lambda x: (x.file, x.line or 0)):
            loc = f"`{f.file}:{f.line}`" if f.line else f"`{f.file}`"
            lines.append(f"- {loc} {f.message}")
        lines.append("")
    lines.append("---")
    if report.has_fail():
        lines.append("**结论：存在 FAIL，必须修复后再投稿。**")
    elif report.count(WARN):
        lines.append("**结论：无 FAIL，但有 WARN，请逐条人工确认。**")
    else:
        lines.append("**结论：自动检查未发现问题；仍需按 CHECKLIST.md 人工复核。**")
    lines.append("")
    lines.append("> 本报告由 `scripts/check_submission.py` 生成，仅为启发式机检，"
                 "不能替代人工复核、统计判断与目标会议/期刊的官方要求。")
    return "\n".join(lines)


def collect_targets(target: Path) -> Tuple[List[Path], Path]:
    """返回待扫描的根目录列表与展示用根路径。

    输入为目录时扫描该目录；输入为文件时扫描其所在目录。
    """
    if target.is_dir():
        return [target], target
    if target.is_file():
        return [target.parent], target.parent
    raise FileNotFoundError(f"路径不存在: {target}")


def run(target: Path, out_format: str, display_name: Optional[str] = None) -> Tuple[str, int]:
    roots, display_root = collect_targets(target)
    report = Report(
        root=display_name or str(display_root),
        started_at=_dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        root_label=display_name or ".",
    )
    for root in roots:
        scan_tex_files(root, report)
        scan_standalone_images(root, report)
        scan_checklist_status(root, report)
    text = render_markdown(report) if out_format == "markdown" else render_text(report)
    return text, (1 if report.has_fail() else 0)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="投稿前自动检查：扫描 LaTeX 占位符、引用、图表与图片分辨率等。",
    )
    parser.add_argument(
        "target",
        help="论文目录或单个 .tex/图片文件路径",
    )
    parser.add_argument(
        "--format", choices=["text", "markdown"], default="text",
        help="报告格式（默认 text）",
    )
    parser.add_argument(
        "-o", "--output",
        help="将报告写入文件（默认输出到 stdout）",
    )
    args = parser.parse_args(argv)

    target = Path(args.target).expanduser().resolve()
    if not target.exists():
        print(f"错误：路径不存在: {target}", file=sys.stderr)
        return 2

    try:
        report_text, code = run(target, args.format, display_name=args.target)
    except Exception as exc:  # 脚本自身不应因单个坏文件崩溃
        print(f"错误：扫描失败: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report_text + "\n", encoding="utf-8")
        print(f"报告已写入: {out_path}")
    else:
        print(report_text)
    return code


if __name__ == "__main__":
    sys.exit(main())
