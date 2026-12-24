#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""redraw.py — 读取自造 CSV/JSON 数据，生成论文结果图（柱状图 / 折线图 / 热力图）。

设计目标：
  * 一份数据同时产出 "before"（matplotlib 默认风格）与 "after"（paper.mplstyle 规范风格）；
  * 只依赖 matplotlib + numpy（CSV 用标准库解析）；
  * 输出 PNG（300 dpi）与矢量 PDF，可选 SVG 与灰度自检 PNG；
  * 不联网、不读取任何论文原图，所有示例数据均为虚构。

安装依赖：
  pip install matplotlib numpy

用法示例：
  python redraw.py --data examples/bar/data.json --chart bar --style after \
      --name after --formats png,pdf
  python redraw.py --data examples/line/data.csv --chart line --both --name fig

数据格式见 SKILL.md「数据格式」一节。
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
STYLE_DIR = HERE.parent / "styles"

# ---- 规范色板（Okabe-Ito，色觉友好）与单主角灰阶 ----
BLUE = "#0072B2"
GRAY_DARK = "#5B6470"
GRAYS = ["#C9CED6", "#B3BAC4", "#98A1AD", "#7E8896", "#66707C"]
OKABE_ITO = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]

# 单栏 / 双栏宽度（英寸），按目标会议/期刊调整（见 SKILL.md）
W_SINGLE = 3.5
W_DOUBLE = 7.0


# ---------------------------------------------------------------------------
# 数据读取
# ---------------------------------------------------------------------------

def _read_csv(path: Path) -> dict:
    """读取 CSV。首列作为类别/x/行标签；列名以 _err 结尾的列视为误差。

    以 '#' 开头的行是注释（可在文件头标注「虚构示例」）。
    """
    highlight = None
    meta: dict = {}
    with path.open("r", encoding="utf-8") as fh:
        raw_lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
    kept = []
    for ln in raw_lines:
        s = ln.lstrip()
        if s.startswith("#"):
            if ":" in s:
                key, _, val = s.lstrip("#").strip().partition(":")
                key = key.strip().lower()
                if key == "highlight":
                    highlight = val.strip()
                elif key in ("x_label", "y_label", "title", "legend",
                             "colorbar_label", "cell_fmt", "color_mode"):
                    meta[key] = val.strip()
                elif key in ("y_min", "y_max", "x_min", "x_max"):
                    try:
                        meta[key] = float(val.strip())
                    except ValueError:
                        pass
            continue
        kept.append(ln)
    reader = csv.DictReader(kept)
    rows = list(reader)
    if not rows:
        raise ValueError(f"CSV 为空：{path}")
    fields = [f for f in reader.fieldnames if f]
    first = fields[0]
    value_cols = [c for c in fields[1:] if not c.endswith("_err")]
    err_cols = {c[:-4]: c for c in fields[1:] if c.endswith("_err")}

    labels = [r[first] for r in rows]

    def col(name: str) -> np.ndarray:
        return np.array([float(r[name]) for r in rows], dtype=float)

    series = []
    for name in value_cols:
        item = {"name": name, "values": col(name)}
        if name in err_cols:
            item["errors"] = col(err_cols[name])
        if highlight and name == highlight:
            item["highlight"] = True
        series.append(item)

    out = {
        "labels": labels,
        "series": series,
        "matrix": None,
        "raw": {"first_col": first},
    }
    out.update(meta)
    # 首列若全部可解析为数值（如 epoch），同时作为折线图 x 轴
    try:
        out["x"] = np.array([float(v) for v in labels], dtype=float)
    except ValueError:
        pass
    return out


def _read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        obj = json.load(fh)
    return {k: v for k, v in obj.items() if not k.startswith("_")}


def load_data(path: Path) -> dict:
    if path.suffix.lower() == ".json":
        data = _read_json(path)
    elif path.suffix.lower() == ".csv":
        data = _read_csv(path)
    else:
        raise ValueError(f"不支持的数据格式：{path.suffix}（仅 .csv/.json）")
    return data


def infer_chart(data: dict, explicit: str | None) -> str:
    if explicit and explicit != "auto":
        return explicit
    if data.get("chart"):
        return data["chart"]
    if data.get("matrix") is not None:
        return "heatmap"
    if any("x" in s for s in data.get("series", [])) or "x" in data:
        return "line"
    return "bar"


# ---------------------------------------------------------------------------
# 样式
# ---------------------------------------------------------------------------

def apply_style(style: str) -> None:
    if style == "after":
        plt.style.use(str(STYLE_DIR / "paper.mplstyle"))
        # mplstyle 无法可靠解析含 '#' 的 cycler，在此显式注入色板
        plt.rcParams["axes.prop_cycle"] = plt.cycler(color=OKABE_ITO)
    else:
        # before：恢复 matplotlib 出厂默认（默认色循环、jet 色带、完整框线、
        # 图内图例），用于与规范样式做直观对照。导出仍保留 tight bbox 与
        # 最小边距，避免 x 轴标签被裁掉；这是导出完整性修正，不改变图中信息。
        plt.rcdefaults()
        plt.rcParams["savefig.bbox"] = "tight"
        plt.rcParams["savefig.pad_inches"] = 0.08


def series_colors(series: list[dict], style: str, data: dict | None = None) -> list[str]:
    """after 模式：默认单主角蓝+灰阶；color_mode=multi 时保留 Okabe-Ito 多色。"""
    if style == "before":
        return [None] * len(series)  # 交给 rcParams 默认色循环
    highlights = [i for i, s in enumerate(series) if s.get("highlight")]
    if data and data.get("color_mode") == "multi":
        return [OKABE_ITO[i % len(OKABE_ITO)] for i in range(len(series))]
    if len(highlights) <= 1:
        colors = []
        gi = 0
        for i, s in enumerate(series):
            if s.get("highlight"):
                colors.append(BLUE)
            else:
                colors.append(GRAYS[min(gi, len(GRAYS) - 1)])
                gi += 1
        return colors
    return [OKABE_ITO[i % len(OKABE_ITO)] for i in range(len(series))]


# ---------------------------------------------------------------------------
# 柱状图
# ---------------------------------------------------------------------------

def draw_bar(ax, data: dict, style: str) -> None:
    cats = data.get("categories") or data.get("labels")
    series = data["series"]
    n = len(series)
    x = np.arange(len(cats))
    width = 0.8 / n
    colors = series_colors(series, style, data)

    highlight_bars = []
    for i, s in enumerate(series):
        off = (i - (n - 1) / 2) * width
        kw = {}
        if colors[i] is not None:
            kw["color"] = colors[i]
        if style == "after" and s.get("errors") is not None:
            kw["yerr"] = np.asarray(s["errors"], dtype=float)
            kw["capsize"] = 3.0
            kw["error_kw"] = {"elinewidth": 1.0, "capthick": 1.0, "ecolor": GRAY_DARK}
        ax.bar(x + off, s["values"], width, label=s["name"], **kw)
        if style == "after" and s.get("highlight") and data.get("annotate_values", True):
            highlight_bars.append((x + off, np.asarray(s["values"], dtype=float)))

    ax.set_xticks(x)
    ax.set_xticklabels(cats)
    ax.set_xlabel(data.get("x_label", ""))
    ax.set_ylabel(data.get("y_label", ""))

    if style == "after":
        all_v = np.concatenate([np.asarray(s["values"], dtype=float) for s in series])
        all_e = np.concatenate([np.asarray(s.get("errors", [0] * len(s["values"])),
                                          dtype=float) for s in series])
        ymax = float(np.max(all_v + all_e))
        ax.set_ylim(0, data.get("y_max") or ymax * 1.18)
        if data.get("y_min") is not None:
            ax.set_ylim(data["y_min"], ax.get_ylim()[1])
        # 柱顶数值在纵轴范围确定后按比例偏移，避免小数值数据被挤出
        top = ax.get_ylim()[1]
        for xs, vals in highlight_bars:
            for xi, v in zip(xs, vals):
                ax.text(xi, v + top * 0.012, f"{v:.1f}", ha="center", va="bottom",
                        fontsize=8.5, color=BLUE, fontweight="bold")
        ax.tick_params(axis="x", length=0)
        ax.grid(axis="y", color="#E5E8EC", linewidth=0.8)
        _legend_outside(ax, n)
    else:
        # before：图内默认图例、自动纵轴（柱状图仍从 0 起，但无留白与误差）
        ax.legend(loc="best")
        if data.get("title"):
            ax.set_title(data["title"])


# ---------------------------------------------------------------------------
# 折线图
# ---------------------------------------------------------------------------

def _end_label_positions(x_end: float, ys: np.ndarray, ylo: float, yhi: float,
                         min_gap_frac: float = 0.075) -> np.ndarray:
    """线尾标签防重叠：按末端 y 排序后强制最小间距，并夹在纵轴范围内。"""
    gap = (yhi - ylo) * min_gap_frac
    order = np.argsort(ys)
    adjusted = ys.copy()
    for k in range(1, len(order)):
        prev = order[k - 1]
        cur = order[k]
        if adjusted[cur] - adjusted[prev] < gap:
            adjusted[cur] = adjusted[prev] + gap
    # 若顶部溢出，整体下压
    over = adjusted.max() - (yhi - (yhi - ylo) * 0.02)
    if over > 0:
        adjusted -= over
    under = (ylo + (yhi - ylo) * 0.02) - adjusted.min()
    if under > 0:
        adjusted += under
    return adjusted


def _series_x(s: dict, global_x, n: int) -> np.ndarray:
    if s.get("x") is not None:
        return np.asarray(s["x"], dtype=float)
    if global_x is not None:
        return np.asarray(global_x, dtype=float)
    return np.arange(n, dtype=float)


def draw_line(ax, data: dict, style: str) -> None:
    series = data["series"]
    colors = series_colors(series, style, data)
    global_x = data.get("x")
    legend_mode = data.get("legend", "auto")  # auto | end | outside | none

    for i, s in enumerate(series):
        x = _series_x(s, global_x, len(s["values"]))
        y = np.asarray(s["values"], dtype=float)
        if colors[i] is not None:
            c = colors[i]
        else:
            c = None  # 默认色循环
        if style == "after":
            hl = bool(s.get("highlight"))
            # 单主角灰阶模式由 series_colors 给出灰；多方法同色板模式保留各自颜色。
            # 主角用更粗实线和标记突出，其他方法用线型/标记兜底，避免只靠颜色。
            lw = 3.0 if hl else 1.8
            ls = "-" if hl else ["-", "--", "-.", ":"][i % 4]
            marker = "o" if hl else (["s", "^", "D", "v"][i % 4] if len(series) <= 5 else None)
            markevery = max(1, len(x) // 8) if marker else None
            z = 6 if hl else 3 - i
            ax.plot(x, y, color=c, lw=lw, ls=ls, marker=marker, markevery=markevery,
                    markersize=4.2 if hl else 3.4, zorder=z, label=s["name"])
            err = s.get("errors")
            if err is not None:
                e = np.asarray(err, dtype=float)
                ax.fill_between(x, y - e, y + e, color=c,
                                alpha=0.14 if hl else 0.08, lw=0, zorder=1)
            elif s.get("lower") is not None and s.get("upper") is not None:
                ax.fill_between(x, np.asarray(s["lower"], dtype=float),
                                np.asarray(s["upper"], dtype=float),
                                color=c, alpha=0.14 if hl else 0.08, lw=0, zorder=1)
        else:
            ax.plot(x, y, label=s["name"])
            err = s.get("errors")
            if err is not None:
                e = np.asarray(err, dtype=float)
                ax.fill_between(x, y - e, y + e, alpha=0.2)

    ax.set_xlabel(data.get("x_label", ""))
    ax.set_ylabel(data.get("y_label", ""))
    if data.get("title") and style == "before":
        ax.set_title(data["title"])

    x_all = np.concatenate([_series_x(s, global_x, len(s["values"])) for s in series])
    xmin, xmax = float(x_all.min()), float(x_all.max())

    if style == "after":
        y_all = np.concatenate([np.asarray(s["values"], dtype=float) for s in series])
        ylo = data.get("y_min")
        yhi = data.get("y_max")
        if ylo is None:
            ylo = float(np.min(y_all))
        if yhi is None:
            yhi = float(np.max(y_all))
        pad = (yhi - ylo) * 0.08
        ax.set_ylim(ylo - pad * 0.4, yhi + pad)
        if data.get("y_min") is not None:
            ax.set_ylim(data["y_min"], ax.get_ylim()[1])
        if data.get("y_max") is not None:
            ax.set_ylim(ax.get_ylim()[0], data["y_max"])
        ax.grid(axis="y", color="#E5E8EC", linewidth=0.8)

        use_end = legend_mode == "end" or (legend_mode == "auto" and len(series) <= 4)
        if legend_mode == "none":
            pass
        elif use_end:
            ax.set_xlim(xmin, xmax + (xmax - xmin) * 0.20)
            # 刻度仍只落在数据区间，避免留白区出现 120 这类“假刻度”
            ax.set_xticks(np.linspace(xmin, xmax, 6))
            ylo2, yhi2 = ax.get_ylim()
            ends = []
            for s in series:
                x = _series_x(s, global_x, len(s["values"]))
                y = np.asarray(s["values"], dtype=float)
                ends.append((x[-1], float(np.mean(y[-3:]))))
            ys = np.array([e[1] for e in ends])
            adj = _end_label_positions(xmax, ys, ylo2, yhi2)
            for (xe, _), yt, s, c in zip(ends, adj, series, colors):
                hl = bool(s.get("highlight"))
                ax.text(xe + (xmax - xmin) * 0.015, yt, s["name"],
                        va="center", ha="left", fontsize=9,
                        color=(c if c is not None else (BLUE if hl else GRAY_DARK)),
                        fontweight="bold" if hl else "normal")
        else:
            ax.set_xlim(xmin, xmax)
            _legend_outside(ax, len(series))
    else:
        ax.set_xlim(xmin, xmax)
        ax.legend(loc="best")


# ---------------------------------------------------------------------------
# 热力图
# ---------------------------------------------------------------------------

def draw_heatmap(ax, data: dict, style: str, fig) -> None:
    mat = np.asarray(data["matrix"], dtype=float)
    rows = data.get("row_labels") or data.get("labels")
    cols = data.get("col_labels")
    nrow, ncol = mat.shape

    vmin = data.get("vmin")
    vmax = data.get("vmax")
    if style == "after":
        im = ax.imshow(mat, cmap="viridis", origin="upper", aspect="auto",
                       vmin=vmin, vmax=vmax)
        ax.set_xticks(np.arange(ncol))
        ax.set_xticklabels(cols if cols else [str(j + 1) for j in range(ncol)],
                           rotation=30, ha="right")
        ax.set_yticks(np.arange(nrow))
        ax.set_yticklabels(rows if rows else [str(i + 1) for i in range(nrow)])
        ax.tick_params(length=0)
        for spine in ax.spines.values():
            spine.set_visible(False)
        # 小矩阵标注数值；文字颜色按背景亮度自适应
        if data.get("annotate_cells", nrow * ncol <= 96):
            lo = vmin if vmin is not None else float(np.nanmin(mat))
            hi = vmax if vmax is not None else float(np.nanmax(mat))
            span = (hi - lo) or 1.0
            fmt = data.get("cell_fmt") or ("{:.0f}" if np.allclose(mat, np.round(mat))
                                           else "{:.2f}")
            for i in range(nrow):
                for j in range(ncol):
                    frac = (mat[i, j] - lo) / span
                    txt_color = "white" if frac < 0.45 else "#1F2328"
                    ax.text(j, i, fmt.format(mat[i, j]), ha="center", va="center",
                            fontsize=8.0, color=txt_color)
        cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cb.set_label(data.get("colorbar_label", ""), fontsize=9.5)
        cb.outline.set_visible(False)
        cb.ax.tick_params(length=0)
    else:
        # before：显式使用 jet 彩虹色带（matplotlib 3.x 默认已是 viridis，
        # 这里刻意还原旧论文常见的 jet，用于对照彩虹色带的问题）
        im = ax.imshow(mat, cmap="jet", origin="upper", aspect="auto",
                       vmin=vmin, vmax=vmax)
        ax.set_xticks(np.arange(ncol))
        ax.set_xticklabels(cols if cols else [str(j + 1) for j in range(ncol)])
        ax.set_yticks(np.arange(nrow))
        ax.set_yticklabels(rows if rows else [str(i + 1) for i in range(nrow)])
        cb = fig.colorbar(im, ax=ax)
        if data.get("title"):
            ax.set_title(data["title"])


# ---------------------------------------------------------------------------
# 图例 / 输出
# ---------------------------------------------------------------------------

def _legend_outside(ax, n: int) -> None:
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02),
              ncol=min(n, 5), frameon=False, fontsize=9.5,
              columnspacing=1.2, handlelength=1.4)


def _figsize(data: dict, chart: str) -> tuple[float, float]:
    if data.get("figsize"):
        return tuple(data["figsize"])
    if chart == "heatmap":
        mat = np.asarray(data["matrix"], dtype=float)
        nrow, ncol = mat.shape
        w = min(W_DOUBLE, max(4.6, 0.62 * ncol + 1.8))
        h = max(3.4, 0.52 * nrow + 1.6)
        return (w, h)
    if data.get("wide"):
        return (W_DOUBLE, 3.6)
    return (W_SINGLE + 0.6, 3.5)


def _save_gray_from_png(png_path: Path, path: Path) -> None:
    """不依赖 PIL 的灰度自检：读回已 tight 裁切的 PNG，按 Rec.601 亮度转灰度。

    必须基于 savefig(bbox_inches='tight') 的产物，而不是 canvas buffer：
    外部图例在原始画布上会让 constrained_layout 把 axes 压塌。
    """
    img = plt.imread(str(png_path))  # float32, 0..1
    if img.ndim == 3:
        rgb = img[:, :, :3]
        gray = rgb @ np.array([0.299, 0.587, 0.114])
    else:
        gray = img
    plt.imsave(str(path), gray, cmap="gray", vmin=0, vmax=1)


def render(data: dict, chart: str, style: str, out_dir: Path, name: str,
           formats: list[str], dpi: int, gray_check: bool, panel: str | None) -> list[Path]:
    apply_style(style)
    # 不使用 constrained_layout：同一 figure 连续导出 PNG/PDF/SVG 时它会在
    # 第二次 savefig 报 "axes sizes collapsed to zero"。统一依赖
    # savefig.bbox='tight'（见 paper.mplstyle）裁切，外部图例也会被纳入。
    fig, ax = plt.subplots(figsize=_figsize(data, chart))
    if chart == "bar":
        draw_bar(ax, data, style)
    elif chart == "line":
        draw_line(ax, data, style)
    elif chart == "heatmap":
        draw_heatmap(ax, data, style, fig)
    else:
        raise ValueError(f"未知图表类型：{chart}")

    if panel:
        ax.set_title(panel, loc="left", fontweight="bold", fontsize=11)

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    png_path = out_dir / f"{name}.png"
    fig.savefig(str(png_path), dpi=dpi)
    written.append(png_path)
    for fmt in formats:
        if fmt == "png":
            continue
        out = out_dir / f"{name}.{fmt}"
        fig.savefig(str(out), dpi=dpi)
        written.append(out)
    if gray_check:
        gpath = out_dir / f"{name}.gray.png"
        _save_gray_from_png(png_path, gpath)
        written.append(gpath)
    plt.close(fig)
    return written


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="论文结果图重绘：CSV/JSON -> PNG/PDF/SVG")
    ap.add_argument("--data", required=True, help="输入数据文件（.csv/.json）")
    ap.add_argument("--chart", choices=["auto", "bar", "line", "heatmap"], default="auto")
    ap.add_argument("--style", choices=["before", "after"], default="after",
                    help="after=paper.mplstyle 规范样式；before=默认风格对照")
    ap.add_argument("--both", action="store_true",
                    help="同时输出 before 与 after（文件名追加 _before/_after）")
    ap.add_argument("--out-dir", default=None, help="输出目录（默认与数据文件同目录）")
    ap.add_argument("--name", default=None, help="输出文件名前缀（默认数据文件名）")
    ap.add_argument("--formats", default="png,pdf", help="逗号分隔：png,pdf,svg")
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--gray-check", action="store_true", help="额外输出灰度自检 PNG")
    ap.add_argument("--panel", default=None, help="面板标签，如 (a)")
    args = ap.parse_args(argv)

    data_path = Path(args.data).resolve()
    if not data_path.exists():
        print(f"[ERROR] 数据文件不存在：{data_path}", file=sys.stderr)
        return 2
    data = load_data(data_path)
    chart = infer_chart(data, args.chart)
    out_dir = Path(args.out_dir).resolve() if args.out_dir else data_path.parent
    base_name = args.name or data_path.stem
    formats = [f.strip() for f in args.formats.split(",") if f.strip()]

    styles = ["before", "after"] if args.both else [args.style]
    all_written = []
    for st in styles:
        name = base_name if not args.both else f"{base_name}_{st}"
        written = render(data, chart, st, out_dir, name, formats,
                          args.dpi, args.gray_check, args.panel)
        for p in written:
            print(f"[OK] {st:6s} {p}")
        all_written.extend(written)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
