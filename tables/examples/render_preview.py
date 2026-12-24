#!/usr/bin/env python3
"""Render fictional CSV demo data into HTML + PNG table previews.

No third-party packages required for HTML. PNG uses Pillow if available.
The script resolves paths relative to its own location, so it does not depend
on any machine-specific absolute path.

Usage:
    python3 render_preview.py [--out-dir DIR]
Outputs:
    <out-dir>/main_results_preview.html / .png
    <out-dir>/ablation_preview.html     / .png
"""
from __future__ import annotations

import argparse
import csv
import html
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
DEFAULT_OUT_DIR = os.path.join(HERE, "preview")

FICTIONAL_BANNER = (
    "FICTIONAL DEMO DATA — 全部数值为自造，仅用于演示排版，"
    "不代表任何真实方法或实验。"
)


def read_csv(path: str) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader((line for line in f if not line.startswith("#"))):
            rows.append(row)
    return rows


def fmt(v: float, decimals: int = 2) -> str:
    return f"{v:.{decimals}f}"


def rank_column(entries: list[tuple[str, float, str]]) -> dict[str, str]:
    """Return {method: 'best'|'second'|''} within one metric column.

    entries: (method, mean, direction). Ties at displayed precision share
    the same rank; ties for best are both marked best.
    """
    ordered = sorted(entries, key=lambda e: e[1], reverse=(entries[0][2] == "higher"))
    # Group by rounded value so exact ties (at shown precision) share rank.
    marks: dict[str, str] = {}
    seen_best = False
    seen_second = False
    best_val = None
    for method, mean, direction in ordered:
        key = round(mean, 2)
        if best_val is None:
            best_val = key
        if key == best_val:
            marks[method] = "best"
            seen_best = True
        elif not seen_second:
            marks[method] = "second"
            seen_second = True
        else:
            marks[method] = ""
    return marks


def gain_text(ours: float, base: float, direction: str, unit: str) -> str:
    """Absolute difference and relative gain vs strongest baseline.

    Percentage metrics use percentage points (pp) for the absolute difference;
    other units (e.g. RMSE) keep their own unit.
    """
    abs_unit = "pp" if unit == "%" else unit
    abs_diff = ours - base
    rel = (ours - base) / base * 100.0 if base != 0 else float("nan")
    if direction == "higher":
        sign = "+" if abs_diff >= 0 else ""
        return f"{sign}{abs_diff:.2f} {abs_unit} / {sign}{rel:.1f}%"
    # lower is better: report reduction as positive magnitude
    reduction_abs = base - ours
    reduction_rel = (base - ours) / base * 100.0 if base != 0 else float("nan")
    return f"-{reduction_abs:.2f} {abs_unit} / -{reduction_rel:.1f}%"


def build_main(rows: list[dict]) -> dict:
    datasets = sorted({r["dataset"] for r in rows})
    # metrics are per dataset (different datasets may use different metrics)
    metrics_by_ds: dict[str, list[tuple[str, str, str]]] = {}
    for ds in datasets:
        seen = []
        for r in rows:
            if r["dataset"] != ds:
                continue
            key = (r["metric"], r["direction"], r["unit"])
            if key not in seen:
                seen.append(key)
        metrics_by_ds[ds] = seen
    methods = []
    groups = {}
    for r in rows:
        if r["method"] not in methods:
            methods.append(r["method"])
        groups[r["method"]] = r["group"]

    # index[(method, dataset, metric)] = row
    idx = {(r["method"], r["dataset"], r["metric"]): r for r in rows}

    # best/second marks per (dataset, metric)
    marks = {}
    strongest_base = {}
    for ds in datasets:
        for metric, direction, unit in metrics_by_ds[ds]:
            entries = []
            base_entries = []
            for m in methods:
                r = idx[(m, ds, metric)]
                entries.append((m, float(r["mean"]), direction))
                if r["group"] == "baseline":
                    base_entries.append((m, float(r["mean"])))
            marks[(ds, metric)] = rank_column(entries)
            # strongest baseline according to direction
            if direction == "higher":
                strongest_base[(ds, metric)] = max(base_entries, key=lambda x: x[1])
            else:
                strongest_base[(ds, metric)] = min(base_entries, key=lambda x: x[1])

    return {
        "datasets": datasets,
        "metrics_by_ds": metrics_by_ds,
        "methods": methods,
        "groups": groups,
        "idx": idx,
        "marks": marks,
        "strongest_base": strongest_base,
    }


def render_main_html(data: dict) -> str:
    parts = [
        "<!doctype html><html lang='zh'><head><meta charset='utf-8'>",
        "<title>Main results preview (fictional)</title>",
        "<style>",
        "body{font-family:'Times New Roman',Georgia,serif;margin:24px;color:#111}",
        ".banner{background:#fff4e5;border:1px solid #e0a458;padding:8px 12px;",
        "font-family:Arial,sans-serif;font-size:13px;margin-bottom:16px}",
        "table{border-collapse:collapse;margin:0 auto;font-size:14px}",
        "th,td{border-bottom:1px solid #999;padding:6px 10px;text-align:center}",
        "thead th{border-top:2px solid #111;border-bottom:1px solid #111}",
        "tbody tr:last-child td{border-bottom:2px solid #111}",
        ".grp{text-align:left;font-style:italic;color:#444;border-bottom:none}",
        ".best{font-weight:bold}.second{text-decoration:underline}",
        ".gain{font-size:12px;color:#333}",
        ".note{font-size:12px;max-width:900px;margin:10px auto;line-height:1.5}",
        "</style></head><body>",
        f"<div class='banner'>{html.escape(FICTIONAL_BANNER)}</div>",
        "<h3 style='text-align:center'>Table 1. Main results (fictional demo)</h3>",
        "<table><thead><tr><th rowspan='2'>Method</th>",
    ]
    total_cols = 1
    for ds in data["datasets"]:
        n_metrics = len(data["metrics_by_ds"][ds])
        total_cols += n_metrics
        parts.append(f"<th colspan='{n_metrics}'>{html.escape(ds)}</th>")
    parts.append("</tr><tr>")
    for ds in data["datasets"]:
        for metric, direction, unit in data["metrics_by_ds"][ds]:
            arrow = "↑" if direction == "higher" else "↓"
            parts.append(
                f"<th>{html.escape(metric)} ({html.escape(unit)}) {arrow}</th>"
            )
    parts.append("</tr></thead><tbody>")

    prev_group = None
    for m in data["methods"]:
        g = data["groups"][m]
        if g != prev_group:
            parts.append(
                f"<tr><td class='grp' colspan='{total_cols}'>"
                f"{html.escape(g)}</td></tr>"
            )
            prev_group = g
        parts.append(f"<tr><td>{html.escape(m)}</td>")
        for ds in data["datasets"]:
            for metric, direction, unit in data["metrics_by_ds"][ds]:
                r = data["idx"][(m, ds, metric)]
                mean, std = float(r["mean"]), float(r["std"])
                mark = data["marks"][(ds, metric)].get(m, "")
                cls = "best" if mark == "best" else ("second" if mark == "second" else "")
                cell = f"{fmt(mean)} ± {fmt(std)}"
                if m == "Ours":
                    bm, bv = data["strongest_base"][(ds, metric)]
                    gain = gain_text(mean, bv, direction, unit)
                    cell += f"<div class='gain'>{gain}</div>"
                parts.append(f"<td class='{cls}'>{cell}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table>")
    parts.append(
        "<p class='note'><b>Notes.</b> Bold = best, underline = second best within "
        "each dataset–metric column; ties are both bold. Values are mean ± SD over "
        "n=3 independent runs (fictional). Gain is against the strongest baseline "
        "in that column; pp = percentage points. No significance test was performed "
        "on this demo data. 真实使用时请替换为实测 n、误差类型、检验与 p 值。</p>"
    )
    parts.append("</body></html>")
    return "\n".join(parts)


def build_ablation(rows: list[dict]) -> dict:
    full = next(r for r in rows if r["variant"] == "Full model")
    return {"rows": rows, "full": full}


def render_ablation_html(data: dict) -> str:
    rows = data["rows"]
    full = data["full"]
    # best per metric among variants
    metrics = [
        ("mAP", "mAP_mean", "higher"),
        ("Accuracy", "Acc_mean", "higher"),
    ]
    best = {}
    for label, key, direction in metrics:
        vals = [(r["variant"], float(r[key])) for r in rows]
        if direction == "higher":
            top = max(v for _, v in vals)
        else:
            top = min(v for _, v in vals)
        best[label] = {v for name, v in vals if abs(v - top) < 1e-9}

    parts = [
        "<!doctype html><html lang='zh'><head><meta charset='utf-8'>",
        "<title>Ablation preview (fictional)</title><style>",
        "body{font-family:'Times New Roman',Georgia,serif;margin:24px;color:#111}",
        ".banner{background:#fff4e5;border:1px solid #e0a458;padding:8px 12px;",
        "font-family:Arial,sans-serif;font-size:13px;margin-bottom:16px}",
        "table{border-collapse:collapse;margin:0 auto;font-size:14px}",
        "th,td{border-bottom:1px solid #999;padding:6px 10px;text-align:center}",
        "thead th{border-top:2px solid #111;border-bottom:1px solid #111}",
        "tbody tr:last-child td{border-bottom:2px solid #111}",
        ".best{font-weight:bold}.gain{font-size:12px;color:#333}",
        ".note{font-size:12px;max-width:820px;margin:10px auto;line-height:1.5}",
        "</style></head><body>",
        f"<div class='banner'>{html.escape(FICTIONAL_BANNER)}</div>",
        "<h3 style='text-align:center'>Table 2. Component ablation (fictional demo)</h3>",
        "<table><thead><tr><th>Variant</th><th>mAP (%) ↑</th><th>Accuracy (%) ↑</th>",
        "<th>Params (M)</th><th>Latency (ms/img) ↓</th></tr></thead><tbody>",
    ]
    for r in rows:
        is_full = r["variant"] == "Full model"
        cells = []
        for label, key, _ in metrics:
            v = float(r[key])
            cls = "best" if v in best[label] else ""
            if is_full:
                gain = "<div class='gain'>0.00 pp</div>"
            else:
                fv = float(full[key])
                gain = f"<div class='gain'>{v - fv:+.2f} pp</div>"
            cells.append(f"<td class='{cls}'>{v:.2f}{gain}</td>")
        cells.append(f"<td>{float(r['params_M']):.1f}</td>")
        cells.append(f"<td>{float(r['latency_ms']):.1f}</td>")
        name = f"<b>{html.escape(r['variant'])}</b>" if is_full else html.escape(r["variant"])
        parts.append(f"<tr><td>{name}</td>{''.join(cells)}</tr>")
    parts.append("</tbody></table>")
    parts.append(
        "<p class='note'><b>Notes.</b> Each variant changes one component; all share "
        "the same split, schedule and n=3 seeds (fictional). Values are mean (std "
        "omitted in this compact preview; see CSV). Change is relative to the full "
        "model. No significance test was performed.</p>"
    )
    parts.append("</body></html>")
    return "\n".join(parts)


# ------------------------- PNG rendering (Pillow) -------------------------

def _load_font(size: int, bold: bool = False):
    from PIL import ImageFont
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_png(rows: list[dict], title: str, out_path: str, kind: str) -> None:
    """Simple table rasterizer; English labels only (CJK font not assumed)."""
    from PIL import Image, ImageDraw

    font = _load_font(15)
    font_b = _load_font(15, bold=True)
    font_s = _load_font(12)
    pad_x, pad_y = 10, 7
    line_h = 22

    if kind == "main":
        datasets = sorted({r["dataset"] for r in rows})
        metrics_by_ds = {}
        for ds in datasets:
            seen = []
            for r in rows:
                if r["dataset"] != ds:
                    continue
                key = (r["metric"], r["direction"], r["unit"])
                if key not in seen:
                    seen.append(key)
            metrics_by_ds[ds] = seen
        methods = []
        for r in rows:
            if r["method"] not in methods:
                methods.append(r["method"])
        idx = {(r["method"], r["dataset"], r["metric"]): r for r in rows}
        # column headers
        headers = ["Method"]
        for ds in datasets:
            for metric, direction, unit in metrics_by_ds[ds]:
                headers.append(f"{ds}\n{metric} {('↑' if direction=='higher' else '↓')}")
        ncols = len(headers)
        # compute marks
        marks = {}
        for ds in datasets:
            for metric, direction, unit in metrics_by_ds[ds]:
                entries = [(m, float(idx[(m, ds, metric)]["mean"]), direction) for m in methods]
                marks[(ds, metric)] = rank_column(entries)
        col_w = [150] + [118] * (ncols - 1)
        width = sum(col_w) + 40
        height = 70 + (len(methods) + 1) * (line_h + 14) + 60
    else:
        headers = ["Variant", "mAP (%)", "Accuracy (%)", "Params (M)", "Latency (ms)"]
        ncols = len(headers)
        col_w = [270, 110, 120, 100, 130]
        width = sum(col_w) + 40
        height = 70 + (len(rows) + 1) * (line_h + 14) + 40

    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    d.text((20, 12), title, fill="black", font=font_b)
    y = 44
    x0 = 20
    # header
    x = x0
    for j, h in enumerate(headers):
        lines = h.split("\n")
        for k, ln in enumerate(lines):
            d.text((x + pad_x, y + k * 15), ln, fill="black", font=font_b)
        x += col_w[j]
    d.line([(x0, y + 34), (x0 + sum(col_w), y + 34)], fill="black", width=2)
    y += 40

    if kind == "main":
        for m in methods:
            x = x0
            d.text((x + pad_x, y), m, fill="black", font=font)
            x += col_w[0]
            for ds in datasets:
                for metric, direction, unit in metrics_by_ds[ds]:
                    r = idx[(m, ds, metric)]
                    mark = marks[(ds, metric)].get(m, "")
                    f = font_b if mark == "best" else font
                    txt = f"{float(r['mean']):.2f} ± {float(r['std']):.2f}"
                    d.text((x + pad_x, y), txt, fill="black", font=f)
                    if mark == "second":
                        tw = d.textlength(txt, font=f)
                        d.line([(x + pad_x, y + 18), (x + pad_x + tw, y + 18)],
                               fill="black", width=1)
                    x += 118
            y += line_h + 14
    else:
        for r in rows:
            x = x0
            name = r["variant"]
            d.text((x + pad_x, y), name, fill="black",
                   font=font_b if name == "Full model" else font)
            x += col_w[0]
            for key in ["mAP_mean", "Acc_mean", "params_M", "latency_ms"]:
                d.text((x + pad_x, y), f"{float(r[key]):.2f}", fill="black", font=font)
                x += col_w[["mAP_mean", "Acc_mean", "params_M", "latency_ms"].index(key) + 1]
            y += line_h + 14

    d.line([(x0, y), (x0 + sum(col_w), y)], fill="black", width=2)
    d.text((20, y + 12), "FICTIONAL DEMO DATA — for layout preview only.",
           fill="#a05a00", font=font_s)
    img.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render fictional table previews.")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR,
                        help="Output directory (default: examples/preview)")
    args = parser.parse_args()
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    main_rows = read_csv(os.path.join(DATA_DIR, "main_results_fictional.csv"))
    abl_rows = read_csv(os.path.join(DATA_DIR, "ablation_fictional.csv"))

    main_data = build_main(main_rows)
    with open(os.path.join(out_dir, "main_results_preview.html"), "w", encoding="utf-8") as f:
        f.write(render_main_html(main_data))

    abl_data = build_ablation(abl_rows)
    with open(os.path.join(out_dir, "ablation_preview.html"), "w", encoding="utf-8") as f:
        f.write(render_ablation_html(abl_data))

    try:
        render_png(main_rows, "Main results (fictional demo)",
                   os.path.join(out_dir, "main_results_preview.png"), "main")
        render_png(abl_rows, "Ablation (fictional demo)",
                   os.path.join(out_dir, "ablation_preview.png"), "ablation")
        png_status = "PNG rendered with Pillow"
    except Exception as exc:  # noqa: BLE001
        png_status = f"PNG skipped: {type(exc).__name__}: {exc}"

    print("HTML previews written to:", out_dir)
    print(png_status)


if __name__ == "__main__":
    main()
