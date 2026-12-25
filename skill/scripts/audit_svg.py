#!/usr/bin/env python3
"""
Static geometry, typography, occlusion, collinear-connector, and sub/sup auditor for academic SVG diagrams.
Checks:
1. Valid XML & explicit viewBox.
2. Zero embedded raster <image> tags (ensures 100% native vector editability).
3. Editable <text> presence and semantic <g id="..."> grouping.
4. CSS <style> class font-size resolution + CJK/Latin text width vs enclosing container <rect> overflow.
5. Canvas clipping (text extending past viewBox edges).
6. Line/arrow segment crossings over <text> bounding boxes.
7. Text-to-text overlap, including actual vertical extent of subscript/superscript <tspan> elements.
8. Paint-order (z-order) occlusion checks:
   - Later opaque rect/circle/ellipse covering an earlier <text>.
   - Later floating label pill rect covering an earlier connector arrow or small graphic/sphere.
9. Text straddling the stroke boundary of a circle/ellipse (e.g., cell membrane edge collision).
10. Collinear overlapping connector segments from distinct paths.
"""
import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from svg_css import Stylesheet
from svg_path_geom import parse_svg_path


# Emoji characters that silently disappear or turn into missing-glyph boxes in PowerPoint/LibreOffice
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000026FF\U00002700-\U00002704"
    "\U00002706-\U00002712\U00002714\U00002728\U00002733-\U00002734"
    "\U00002744\U00002747\U0000274C\U0000274E\U00002753-\U00002755"
    "\U00002757\U00002764\U00002795-\U00002797\U000027B0\U00002B50\U0000FE0F]"
)


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def fnum(val, default=0.0):
    if val is None:
        return default
    m = re.match(r"\s*([-+]?[0-9]*\.?[0-9]+)", str(val))
    return float(m.group(1)) if m else default


def is_opaque_fill(el) -> bool:
    fill = (el.attrib.get("fill") or "").strip().lower()
    if fill in ("none", "transparent"):
        return False
    op = fnum(el.attrib.get("fill-opacity"), 1.0) * fnum(el.attrib.get("opacity"), 1.0)
    return op >= 0.45


def parse_css_font_sizes(root):
    """Extract .class { font-size: Npx; } rules from inline <style> blocks."""
    class_fs = {}
    for el in root.iter():
        if strip_ns(el.tag) == "style" and el.text:
            for m in re.finditer(r"\.([A-Za-z0-9_-]+)\s*\{([^}]*)\}", el.text):
                cls, body = m.group(1), m.group(2)
                mfs = re.search(r"font-size\s*:\s*([0-9.]+)\s*(?:px)?", body)
                if mfs:
                    class_fs[cls] = float(mfs.group(1))
    return class_fs


def resolve_font_size(el, class_fs, default=12.0):
    if "font-size" in el.attrib:
        return fnum(el.attrib.get("font-size"), default)
    style = el.attrib.get("style", "")
    mfs = re.search(r"font-size\s*:\s*([0-9.]+)", style)
    if mfs:
        return float(mfs.group(1))
    for cls in (el.attrib.get("class") or "").split():
        if cls in class_fs:
            return class_fs[cls]
    return default


def estimate_text_width(text: str, font_size: float) -> float:
    w = 0.0
    for ch in text:
        code = ord(ch)
        if 0x4E00 <= code <= 0x9FFF or 0x3000 <= code <= 0x303F or 0xFF00 <= code <= 0xFFEF:
            w += 1.02 * font_size
        elif ch.isupper() or ch in "WM@#%&":
            w += 0.66 * font_size
        elif ch in "ilI1.,:;|!()[]{} ":
            w += 0.34 * font_size
        else:
            w += 0.54 * font_size
    return w


def classify_font_stack(ff_raw: str):
    """Return (primary_kind, has_cjk_mismatch) where primary_kind in ('serif','sans','mono','unset')."""
    if not ff_raw or not ff_raw.strip():
        return "unset", False
    ff = ff_raw.lower()
    tokens = [t.strip().strip("'\"") for t in ff.split(",") if t.strip()]
    primary = "unset"
    for tok in tokens:
        if any(k in tok for k in ("courier", "consolas", "menlo", "monaco", "mono")):
            primary = "mono"; break
        if tok == "sans-serif" or any(k in tok for k in ("arial", "helvetica", "liberation sans", "dejavu sans", "noto sans", "pingfang", "yahei", "heiti")):
            primary = "sans"; break
        if tok == "serif" or any(k in tok for k in ("times", "liberation serif", "tinos", "georgia", "stix", "cambria", "dejavu serif", "noto serif", "songti", "simsun", "宋体")):
            primary = "serif"; break
    has_sans_cjk = any(any(k in tok for k in ("noto sans cjk", "source han sans", "pingfang", "yahei", "heiti", "微软雅黑")) for tok in tokens)
    has_serif_cjk = any(any(k in tok for k in ("noto serif cjk", "source han serif", "songti", "simsun", "stsong", "宋体")) for tok in tokens)
    mismatch = (primary == "serif" and has_sans_cjk) or (primary == "sans" and has_serif_cjk)
    return primary, mismatch


def sample_bezier_segments(ops, m, z, pid, steps=8):
    """Convert normalized SVG path ops into (x1, y1, x2, y2, z, pid, is_straight) segments."""
    out = []
    px, py = 0.0, 0.0
    sx, sy = 0.0, 0.0
    for op in ops:
        k = op[0]
        if k == "M":
            px, py = op[1], op[2]
            sx, sy = px, py
        elif k == "L":
            nx, ny = op[1], op[2]
            ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, nx, ny)
            out.append((ax, ay, bx, by, z, pid, True))
            px, py = nx, ny
        elif k == "Q":
            cx, cy, nx, ny = op[1], op[2], op[3], op[4]
            prev = mat_apply(m, px, py)
            for s in range(1, steps + 1):
                t = s / steps; mt = 1.0 - t
                qx = mt * mt * px + 2 * mt * t * cx + t * t * nx
                qy = mt * mt * py + 2 * mt * t * cy + t * t * ny
                cur = mat_apply(m, qx, qy)
                out.append((prev[0], prev[1], cur[0], cur[1], z, pid, False))
                prev = cur
            px, py = nx, ny
        elif k == "C":
            c1x, c1y, c2x, c2y, nx, ny = op[1], op[2], op[3], op[4], op[5], op[6]
            prev = mat_apply(m, px, py)
            for s in range(1, steps + 1):
                t = s / steps; mt = 1.0 - t
                qx = mt**3 * px + 3 * mt**2 * t * c1x + 3 * mt * t**2 * c2x + t**3 * nx
                qy = mt**3 * py + 3 * mt**2 * t * c1y + 3 * mt * t**2 * c2y + t**3 * ny
                cur = mat_apply(m, qx, qy)
                out.append((prev[0], prev[1], cur[0], cur[1], z, pid, False))
                prev = cur
            px, py = nx, ny
        elif k == "Z":
            if math.hypot(px - sx, py - sy) > 0.5:
                ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, sx, sy)
                out.append((ax, ay, bx, by, z, pid, True))
            px, py = sx, sy
    return out


def parse_transform(tr: str):
    """Parse SVG transform into 2D affine matrix (a, b, c, d, e, f)."""
    m = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    if not tr:
        return m
    for match in re.finditer(r"([a-zA-Z]+)\s*\(([^)]*)\)", tr):
        fn = match.group(1).lower()
        nums = [float(x) for x in re.findall(r"[-+]?(?:[0-9]*\.[0-9]+|[0-9]+)(?:[eE][-+]?[0-9]+)?", match.group(2))]
        if fn == "translate" and nums:
            tx = nums[0]; ty = nums[1] if len(nums) > 1 else 0.0
            lm = (1.0, 0.0, 0.0, 1.0, tx, ty)
        elif fn == "scale" and nums:
            sx = nums[0]; sy = nums[1] if len(nums) > 1 else sx
            lm = (sx, 0.0, 0.0, sy, 0.0, 0.0)
        elif fn == "rotate" and nums:
            ang = math.radians(nums[0]); ca, sa = math.cos(ang), math.sin(ang)
            if len(nums) >= 3:
                cx, cy = nums[1], nums[2]
                lm = (ca, sa, -sa, ca, cx - ca * cx + sa * cy, cy - sa * cx - ca * cy)
            else:
                lm = (ca, sa, -sa, ca, 0.0, 0.0)
        elif fn == "matrix" and len(nums) >= 6:
            lm = tuple(nums[:6])
        else:
            continue
        a1, b1, c1, d1, e1, f1 = m
        a2, b2, c2, d2, e2, f2 = lm
        m = (
            a1 * a2 + c1 * b2, b1 * a2 + d1 * b2,
            a1 * c2 + c1 * d2, b1 * c2 + d1 * d2,
            a1 * e2 + c1 * f2 + e1, b1 * e2 + d1 * f2 + f1,
        )
    return m


def mat_mul(m1, m2):
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (
        a1 * a2 + c1 * b2, b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2, b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1, b1 * e2 + d1 * f2 + f1,
    )


def mat_apply(m, x, y):
    a, b, c, d, e, f = m
    return a * x + c * y + e, b * x + d * y + f


def transform_bbox(m, x, y, w, h):
    pts = [mat_apply(m, px, py) for px, py in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def box_overlap(a, b):
    ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return ox, oy


def seg_intersects_rect(x1, y1, x2, y2, rx, ry, rw, rh, pad=1.0):
    minx, maxx = rx + pad, rx + rw - pad
    miny, maxy = ry + pad, ry + rh - pad
    if minx >= maxx or miny >= maxy:
        return False
    dx, dy = x2 - x1, y2 - y1
    p = [-dx, dx, -dy, dy]
    q = [x1 - minx, maxx - x1, y1 - miny, maxy - y1]
    u1, u2 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if pi == 0:
            if qi < 0:
                return False
        else:
            t = qi / pi
            if pi < 0:
                if t > u2:
                    return False
                if t > u1:
                    u1 = t
            else:
                if t < u1:
                    return False
                if t < u2:
                    u2 = t
    return u1 <= u2


def detect_sub_sup(el, text_str):
    has_sub, has_sup = False, False
    for c in el:
        if strip_ns(c.tag) == "tspan":
            bs = (c.attrib.get("baseline-shift") or "").strip().lower()
            if bs == "sub":
                has_sub = True
            elif bs == "super":
                has_sup = True
            elif "x" not in c.attrib and "y" not in c.attrib and "dy" in c.attrib:
                dy = fnum(c.attrib.get("dy"), 0.0)
                if dy > 1.0:
                    has_sub = True
                elif dy < -1.0:
                    has_sup = True
    if any(ch in text_str for ch in "₀₁₂₃₄₅₆₇₈₉₊₋"):
        has_sub = True
    if any(ch in text_str for ch in "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻"):
        has_sup = True
    return has_sub, has_sup


def audit_svg(svg_path: str):
    errors = []
    warnings = []
    try:
        tree = ET.parse(svg_path)
    except ET.ParseError as e:
        return {"ok": False, "errors": [f"XML ParseError: {e}"], "warnings": [], "stats": {}}

    root = tree.getroot()
    css = Stylesheet(root)
    class_fs = parse_css_font_sizes(root)
    vb = root.attrib.get("viewBox", "")
    parts = [float(x) for x in re.split(r"[\s,]+", vb.strip()) if x]
    if len(parts) != 4:
        errors.append("Missing or invalid viewBox attribute on <svg>.")
        vw, vh = 1200.0, 800.0
    else:
        vw, vh = parts[2], parts[3]

    rects = []
    ellipses = []
    texts = []
    # segment tuple: (x1, y1, x2, y2, z, path_id, is_straight)
    segments = []
    images = 0
    clip_uses = 0
    semantic_groups = 0
    polygons = 0
    curved_paths = 0
    font_kinds = set()
    cjk_mismatches = set()
    z_counter = 0
    path_counter = 0

    def next_z():
        nonlocal z_counter
        z_counter += 1
        return z_counter

    def walk(el, parent_m=(1.0, 0.0, 0.0, 1.0, 0.0, 0.0), inherited=None, in_defs=False):
        nonlocal images, clip_uses, semantic_groups, path_counter, polygons, curved_paths
        if inherited is None:
            inherited = {}
        tag = strip_ns(el.tag)
        if tag in ("defs", "marker", "clipPath", "mask", "pattern"):
            in_defs = True
        if in_defs:
            return
        if el.attrib.get("clip-path"):
            clip_uses += 1
        m = mat_mul(parent_m, parse_transform(el.attrib.get("transform", "")))
        st = css.resolve(el, inherited)

        if tag == "g" and el.attrib.get("id"):
            semantic_groups += 1
        elif tag == "image":
            images += 1
        elif tag == "polygon":
            polygons += 1
        elif tag == "rect":
            x = fnum(el.attrib.get("x"))
            y = fnum(el.attrib.get("y"))
            w = fnum(el.attrib.get("width"))
            h = fnum(el.attrib.get("height"))
            if w > 0 and h > 0:
                rx, ry, rw, rh = transform_bbox(m, x, y, w, h)
                rects.append({
                    "x": rx, "y": ry, "w": rw, "h": rh, "z": next_z(),
                    "opaque": is_opaque_fill(el), "id": el.attrib.get("id", ""),
                })
        elif tag in ("circle", "ellipse"):
            ex0 = fnum(el.attrib.get("cx"))
            ey0 = fnum(el.attrib.get("cy"))
            rx0 = fnum(el.attrib.get("r")) if tag == "circle" else fnum(el.attrib.get("rx"))
            ry0 = rx0 if tag == "circle" else fnum(el.attrib.get("ry"))
            if rx0 > 0 and ry0 > 0:
                bx, by, bw, bh = transform_bbox(m, ex0 - rx0, ey0 - ry0, 2 * rx0, 2 * ry0)
                ex, ey = bx + bw / 2.0, by + bh / 2.0
                rx, ry = bw / 2.0, bh / 2.0
                has_stroke = (st.get("stroke") or "none").strip().lower() not in ("none", "transparent")
                ellipses.append({
                    "cx": ex, "cy": ey, "rx": rx, "ry": ry,
                    "x": bx, "y": by, "w": bw, "h": bh,
                    "z": next_z(), "opaque": is_opaque_fill(el), "has_stroke": has_stroke,
                })
        elif tag == "line":
            x1, y1 = mat_apply(m, fnum(el.attrib.get("x1")), fnum(el.attrib.get("y1")))
            x2, y2 = mat_apply(m, fnum(el.attrib.get("x2")), fnum(el.attrib.get("y2")))
            if el.attrib.get("marker-end") or el.attrib.get("marker-start") or el.attrib.get("data-connector") == "true":
                path_counter += 1
                segments.append((x1, y1, x2, y2, next_z(), path_counter, True))
        elif tag == "path":
            d = el.attrib.get("d", "")
            ops = parse_svg_path(d)
            if any(op[0] in ("C", "Q") for op in ops):
                curved_paths += 1
            if el.attrib.get("marker-end") or el.attrib.get("marker-start") or el.attrib.get("data-connector") == "true":
                z = next_z()
                path_counter += 1
                segments.extend(sample_bezier_segments(ops, m, z, path_counter, steps=8))
        elif tag == "text":
            fs = fnum(st.get("font-size"), resolve_font_size(el, class_fs, 12.0))
            anchor = (st.get("text-anchor") or el.attrib.get("text-anchor") or "start").strip().lower()
            tx = fnum(el.attrib.get("x"))
            ty = fnum(el.attrib.get("y"))
            fw_raw = str(st.get("font-weight", "400")).lower()
            is_bold = fw_raw in ("bold", "600", "700", "800") or fnum(fw_raw, 400.0) >= 600.0
            ff_raw = st.get("font-family", "")
            fkind, fmismatch = classify_font_stack(ff_raw)
            if fkind in ("serif", "sans"):
                font_kinds.add(fkind)
            if fmismatch:
                cjk_mismatches.add(ff_raw)
            tspans = [c for c in el if strip_ns(c.tag) == "tspan"]
            has_multiline_tspan = any(("y" in ts.attrib or ("dy" in ts.attrib and "x" in ts.attrib)) for ts in tspans)
            lines = []
            if tspans and has_multiline_tspan:
                cur_y = ty
                for ts in tspans:
                    tstr = "".join(ts.itertext()).strip()
                    if not tstr:
                        continue
                    ts_st = css.resolve(ts, st)
                    lx = fnum(ts.attrib.get("x"), tx)
                    if "y" in ts.attrib:
                        cur_y = fnum(ts.attrib.get("y"))
                    elif "dy" in ts.attrib:
                        cur_y += fnum(ts.attrib.get("dy"))
                    raw_fs = ts.attrib.get("font-size")
                    lfs = fs * fnum(raw_fs, 100.0) / 100.0 if (raw_fs and "%" in str(raw_fs)) else fnum(ts_st.get("font-size"), fs)
                    ts_fw = str(ts_st.get("font-weight", fw_raw)).lower()
                    ts_bold = ts_fw in ("bold", "600", "700", "800") or fnum(ts_fw, 400.0) >= 600.0
                    h_sub, h_sup = detect_sub_sup(ts, tstr)
                    lines.append((tstr, lx, cur_y, lfs, h_sub, h_sup, ts_bold))
            else:
                tstr = "".join(el.itertext()).strip()
                if tstr:
                    h_sub, h_sup = detect_sub_sup(el, tstr)
                    lines.append((tstr, tx, ty, fs, h_sub, h_sup, is_bold))
            z = next_z()
            for tstr, lx, ly, lfs, h_sub, h_sup, tbold in lines:
                tw_l = estimate_text_width(tstr, lfs)
                th_l = lfs * 1.15
                bx_l = lx - tw_l / 2.0 if anchor == "middle" else (lx - tw_l if anchor == "end" else lx)
                by_l = ly - lfs * 0.88
                ext_top_l = by_l - (0.28 * lfs if h_sup else 0.0)
                ext_bot_l = (by_l + th_l) + (0.42 * lfs if h_sub else 0.0)
                bx, by, tw, th = transform_bbox(m, bx_l, by_l, tw_l, th_l)
                _, ext_top, _, ext_h = transform_bbox(m, bx_l, ext_top_l, tw_l, ext_bot_l - ext_top_l)
                texts.append({
                    "text": tstr, "x": bx, "y": by, "w": tw, "h": th, "fs": lfs, "z": z,
                    "has_sub": h_sub, "has_sup": h_sup, "bold": tbold,
                    "ext_y": ext_top, "ext_h": ext_h,
                })

        for child in el:
            walk(child, m, st, in_defs)

    walk(root)

    if images > 0:
        errors.append(f"Found {images} embedded <image> element(s); architecture SVGs must be 100% native vector.")
    if clip_uses > 0:
        errors.append(f"Found {clip_uses} clip-path usage(s); PowerPoint DrawingML does not support SVG <clipPath> clipping.")
    if len(texts) == 0:
        errors.append("No editable <text> elements found.")
    if semantic_groups < 2:
        warnings.append(f"Low semantic grouping ({semantic_groups} named <g id=...> groups); add layer groups for editability.")

    # 0. Two-column paper readability (7 in = 504 pt full width), font consistency, bold restraint & anti-boxy checks
    pt_scale = 504.0 / vw if vw > 0 else 1.0
    fss_pt = sorted(t["fs"] * pt_scale for t in texts)
    med_pt = fss_pt[len(fss_pt) // 2] if fss_pt else 0.0
    min_pt = fss_pt[0] if fss_pt else 0.0
    cell_re = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)%?$")
    non_cell_list = [t for t in texts if not cell_re.match(t["text"].strip())]
    non_cell_texts = len(non_cell_list)
    bold_non_cell = sum(1 for t in non_cell_list if t.get("bold"))
    bold_ratio = (bold_non_cell / non_cell_texts) if non_cell_texts else 0.0

    if len(font_kinds) > 1:
        errors.append(
            f"Mixed font styles ({', '.join(sorted(font_kinds))}); use one single font set across the entire figure"
        )
    for bad_ff in sorted(cjk_mismatches):
        errors.append(
            f"Font stack mixes serif/sans-serif CJK ({bad_ff[:60]}); pair Times with Noto Serif CJK SC/Songti/SimSun, or use unified sans-serif"
        )
    if non_cell_texts >= 10:
        if bold_ratio > 0.60:
            errors.append(
                f"Excessive bold text ({bold_ratio:.0%} of labels); reserve bold for panel titles and key module headers only"
            )
        elif bold_ratio > 0.45:
            warnings.append(
                f"High bold ratio ({bold_ratio:.0%} of labels); keep body, formulas, and cells at regular weight (400)"
            )
    if len(rects) >= 40 and curved_paths == 0 and polygons == 0:
        errors.append(
            f"Flat boxy layout ({len(rects)} rects, 0 curves, 0 polygons); use 3D/stacked blocks, trapezoids, or meaningful curved connectors"
        )
    elif len(rects) >= 25 and curved_paths == 0:
        warnings.append(
            f"No curved paths ({len(rects)} rects, 0 curves); consider smooth Bezier curves at fork/merge/feedback or signal plots"
        )
    if vw >= 900 and texts:
        if med_pt < 4.0:
            errors.append(
                f"Text too small at two-column width (504pt): median {round(med_pt, 2):.1f}pt < 4.0pt "
                f"(raise body/grid font sizes to >=15px on ~1300px canvas)"
            )
        elif med_pt < 5.2:
            warnings.append(
                f"Small median text at two-column width (504pt): {round(med_pt, 2):.1f}pt < 5.2pt "
                f"(prefer ~1280-1320px canvas with 15-17px body text)"
            )
        if non_cell_texts > 120:
            warnings.append(
                f"High label density ({non_cell_texts} non-cell texts > 120); merge duplicate labels or trim prose"
            )

    # 1. Canvas boundary & Emoji check
    for t in texts:
        m_emoji = EMOJI_RE.findall(t["text"])
        if m_emoji:
            uniq = "".join(sorted(set(m_emoji)))
            errors.append(
                f"Emoji in <text> ('{uniq}' in '{t['text'][:28]}'): draw vector SVG paths instead (emoji drops in PPTX)"
            )
        if t["x"] < -2 or t["ext_y"] < -2 or t["x"] + t["w"] > vw + 4 or t["ext_y"] + t["ext_h"] > vh + 4:
            errors.append(f"Text outside canvas: '{t['text'][:30]}' bbox=({t['x']:.1f},{t['ext_y']:.1f},{t['w']:.1f},{t['ext_h']:.1f}) canvas=({vw},{vh})")

    # 2. Text vs tightest enclosing card rect (drawn BEFORE text)
    label_pills = []
    for r in rects:
        if r["opaque"] and r["w"] <= 260 and r["h"] <= 48:
            inner_ts = [t for t in texts if t["z"] > r["z"] and r["x"] - 3 <= t["x"] + t["w"]/2 <= r["x"] + r["w"] + 3 and r["y"] - 3 <= t["y"] + t["h"]/2 <= r["y"] + r["h"] + 3]
            if inner_ts:
                label_pills.append((r, inner_ts[0]["text"]))

    for t in texts:
        tcx, tcy = t["x"] + t["w"] / 2.0, t["y"] + t["h"] / 2.0
        enclosing = [
            r for r in rects
            if r["z"] < t["z"] and r["w"] < vw * 0.92 and r["h"] < vh * 0.92
            and r["x"] - 4 <= tcx <= r["x"] + r["w"] + 4
            and r["y"] - 4 <= tcy <= r["y"] + r["h"] + 4
        ]
        if enclosing:
            tight = min(enclosing, key=lambda r: r["w"] * r["h"])
            if t["w"] > tight["w"] - 4:
                errors.append(f"Text width overflow in card: '{t['text'][:32]}' est_w={t['w']:.1f} > rect_w={tight['w']:.1f}")
            elif t["x"] < tight["x"] - 3 or t["x"] + t["w"] > tight["x"] + tight["w"] + 3:
                warnings.append(f"Text near/past card horizontal edge: '{t['text'][:32]}'")

    # 3. Text-to-text overlap & subscript/superscript vertical collision check
    for i in range(len(texts)):
        a = texts[i]
        for j in range(i + 1, len(texts)):
            b = texts[j]
            ox, oy = box_overlap(a, b)
            if ox > 3.0 and oy > 3.0:
                errors.append(f"Text overlap: '{a['text'][:24]}' <-> '{b['text'][:24]}' (overlap {ox:.1f}x{oy:.1f}px)")
            elif (a["has_sub"] or a["has_sup"] or b["has_sub"] or b["has_sup"]) and ox > 3.0:
                # Check extended vertical bbox accounting for real sub/sup glyph shift
                e_oy = min(a["ext_y"] + a["ext_h"], b["ext_y"] + b["ext_h"]) - max(a["ext_y"], b["ext_y"])
                if e_oy > 0.5:
                    errors.append(f"Sub/Sup vertical collision: '{a['text'][:26]}' <-> '{b['text'][:26]}' (sub/sup overlap {e_oy:.1f}px)")

    # 4. Connector crossing text check
    reported_cross = set()
    for seg in segments:
        pid = seg[5]
        for idx_t, t in enumerate(texts):
            if (pid, idx_t) in reported_cross:
                continue
            if seg_intersects_rect(seg[0], seg[1], seg[2], seg[3], t["x"], t["y"], t["w"], t["h"], pad=1.5):
                errors.append(f"Connector arrow crosses text: '{t['text'][:28]}'")
                reported_cross.add((pid, idx_t))
                break

    # 5. Paint-order occlusion: later opaque rect or sphere covering an earlier <text>
    for r in rects:
        if not r["opaque"] or (r["w"] > vw * 0.9 and r["h"] > vh * 0.9):
            continue
        for t in texts:
            if r["z"] > t["z"]:
                ox, oy = box_overlap(r, t)
                if ox > 4.0 and oy > 4.0:
                    errors.append(f"Occlusion: later opaque <rect> covers earlier text '{t['text'][:26]}' (overlap {ox:.1f}x{oy:.1f}px)")

    for e in ellipses:
        if not e["opaque"]:
            continue
        for t in texts:
            if e["z"] > t["z"]:
                ox, oy = box_overlap(e, t)
                if ox > 4.0 and oy > 4.0:
                    errors.append(f"Occlusion: later opaque sphere/circle covers earlier text '{t['text'][:26]}'")

    # 6. Paint-order occlusion: floating label pill covering earlier connector arrow or small molecule/icon sphere
    for r, pill_lbl in label_pills:
        for seg in segments:
            if seg[4] < r["z"] and seg_intersects_rect(seg[0], seg[1], seg[2], seg[3], r["x"], r["y"], r["w"], r["h"], pad=2.0):
                errors.append(f"Occlusion: floating label box '{pill_lbl[:24]}' covers earlier connector arrow")
                break
        for e in ellipses:
            if e["z"] < r["z"] and max(e["rx"], e["ry"]) <= 22:
                ox, oy = box_overlap(r, e)
                if ox > 4.0 and oy > 4.0:
                    errors.append(f"Occlusion: floating label box '{pill_lbl[:24]}' covers earlier small circle/molecule")
                    break

    # 7. Boundary collision: text straddling the stroke perimeter of a medium/large circle or ellipse
    for e in ellipses:
        if not e["has_stroke"] or min(e["rx"], e["ry"]) < 18:
            continue
        for t in texts:
            corners = [
                (t["x"], t["y"]), (t["x"] + t["w"], t["y"]),
                (t["x"], t["y"] + t["h"]), (t["x"] + t["w"], t["y"] + t["h"]),
            ]
            dists = [((px - e["cx"]) / e["rx"]) ** 2 + ((py - e["cy"]) / e["ry"]) ** 2 for px, py in corners]
            if any(d < 0.85 for d in dists) and any(d > 1.18 for d in dists):
                errors.append(f"Boundary collision: text '{t['text'][:26]}' straddles circle/ellipse border")

    # 8. Collinear overlapping connector segments from distinct paths
    reported_pairs = set()
    for i in range(len(segments)):
        x1, y1, x2, y2, _, pid1, st1 = segments[i]
        if not st1:
            continue
        h1 = abs(y1 - y2) < 2.0 and abs(x1 - x2) >= 6.0
        v1 = abs(x1 - x2) < 2.0 and abs(y1 - y2) >= 6.0
        if not (h1 or v1):
            continue
        for j in range(i + 1, len(segments)):
            x3, y3, x4, y4, _, pid2, st2 = segments[j]
            if not st2 or pid1 == pid2:
                continue
            pair_key = (min(pid1, pid2), max(pid1, pid2))
            if pair_key in reported_pairs:
                continue
            if h1 and abs(y3 - y4) < 2.0 and abs(x3 - x4) >= 6.0:
                ym = (y1 + y2) / 2.0
                if abs(ym - (y3 + y4) / 2.0) < 3.5:
                    ov = min(max(x1, x2), max(x3, x4)) - max(min(x1, x2), min(x3, x4))
                    if ov > 6.0:
                        errors.append(f"Overlapping connectors: distinct paths share collinear horizontal segment at y≈{ym:.1f} (overlap {ov:.1f}px)")
                        reported_pairs.add(pair_key)
            elif v1 and abs(x3 - x4) < 2.0 and abs(y3 - y4) >= 6.0:
                xm = (x1 + x2) / 2.0
                if abs(xm - (x3 + x4) / 2.0) < 3.5:
                    ov = min(max(y1, y2), max(y3, y4)) - max(min(y1, y2), min(y3, y4))
                    if ov > 6.0:
                        errors.append(f"Overlapping connectors: distinct paths share collinear vertical segment at x≈{xm:.1f} (overlap {ov:.1f}px)")
                        reported_pairs.add(pair_key)

    return {
        "ok": len(errors) == 0,
        "file": svg_path,
        "viewBox": [vw, vh],
        "stats": {
            "rects": len(rects),
            "polygons": polygons,
            "curved_paths": curved_paths,
            "ellipses": len(ellipses),
            "texts": len(texts),
            "non_cell_texts": non_cell_texts,
            "bold_ratio": round(bold_ratio, 3),
            "font_style": "+".join(sorted(font_kinds)) or "unset",
            "med_pt_2col": round(med_pt, 2),
            "min_pt_2col": round(min_pt, 2),
            "connector_segments": len(segments),
            "semantic_groups": semantic_groups,
            "raster_images": images,
        },
        "errors": errors,
        "warnings": warnings,
    }


def main():
    ap = argparse.ArgumentParser(description="Audit academic SVG for editability, overflow, overlap, occlusion, sub/sup collision, readability, and collinear connectors.")
    ap.add_argument("svgs", nargs="+", help="SVG file(s) to audit")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    all_ok = True
    results = []
    for p in args.svgs:
        res = audit_svg(p)
        results.append(res)
        if not res["ok"]:
            all_ok = False
        if not args.json:
            status = "PASS" if res["ok"] else "FAIL"
            st = res["stats"]
            print(
                f"[{status}] {p} | texts={st.get('texts',0)} (labels={st.get('non_cell_texts',0)}, bold={st.get('bold_ratio',0):.0%}) "
                f"2col={st.get('med_pt_2col',0):.1f}pt(min {st.get('min_pt_2col',0):.1f}pt) "
                f"geom=R{st.get('rects',0)}/P{st.get('polygons',0)}/C{st.get('curved_paths',0)} "
                f"font={st.get('font_style','unset')} groups={st.get('semantic_groups',0)} "
                f"errors={len(res['errors'])} warnings={len(res['warnings'])}"
            )
            for e in res["errors"]:
                print(f"  ERROR: {e}")
            for w in res["warnings"]:
                print(f"  WARN : {w}")
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
