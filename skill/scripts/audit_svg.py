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
import re
import sys
import xml.etree.ElementTree as ET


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


import math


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
    semantic_groups = 0
    z_counter = 0
    path_counter = 0

    def next_z():
        nonlocal z_counter
        z_counter += 1
        return z_counter

    def walk(el, parent_m=(1.0, 0.0, 0.0, 1.0, 0.0, 0.0), in_defs=False):
        nonlocal images, semantic_groups, path_counter
        tag = strip_ns(el.tag)
        if tag in ("defs", "marker", "clipPath", "mask", "pattern"):
            in_defs = True
        if in_defs:
            return
        m = mat_mul(parent_m, parse_transform(el.attrib.get("transform", "")))

        if tag == "g" and el.attrib.get("id"):
            semantic_groups += 1
        elif tag == "image":
            images += 1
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
                has_stroke = (el.attrib.get("stroke") or "none").strip().lower() not in ("none", "transparent")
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
            if el.attrib.get("marker-end") or el.attrib.get("marker-start") or el.attrib.get("data-connector") == "true":
                d = el.attrib.get("d", "")
                z = next_z()
                path_counter += 1
                pid = path_counter
                nums = re.findall(r"[MLHVCSQTAZmlhvcsqtaz]|[-+]?[0-9]*\.?[0-9]+", d)
                px, py = 0.0, 0.0
                i, cmd = 0, ""
                while i < len(nums):
                    if len(nums[i]) == 1 and nums[i].isalpha():
                        cmd = nums[i]; i += 1; continue
                    try:
                        if cmd == "M":
                            px, py = float(nums[i]), float(nums[i+1]); i += 2; cmd = "L"
                        elif cmd == "L":
                            nx, ny = float(nums[i]), float(nums[i+1]); i += 2
                            ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, nx, ny)
                            segments.append((ax, ay, bx, by, z, pid, True)); px, py = nx, ny
                        elif cmd == "H":
                            nx = float(nums[i]); i += 1
                            ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, nx, py)
                            segments.append((ax, ay, bx, by, z, pid, True)); px = nx
                        elif cmd == "V":
                            ny = float(nums[i]); i += 1
                            ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, px, ny)
                            segments.append((ax, ay, bx, by, z, pid, True)); py = ny
                        elif cmd == "A":
                            nx, ny = float(nums[i+5]), float(nums[i+6]); i += 7
                            ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, nx, ny)
                            segments.append((ax, ay, bx, by, z, pid, False)); px, py = nx, ny
                        elif cmd == "Q":
                            nx, ny = float(nums[i+2]), float(nums[i+3]); i += 4
                            ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, nx, ny)
                            segments.append((ax, ay, bx, by, z, pid, False)); px, py = nx, ny
                        elif cmd == "C":
                            nx, ny = float(nums[i+4]), float(nums[i+5]); i += 6
                            ax, ay = mat_apply(m, px, py); bx, by = mat_apply(m, nx, ny)
                            segments.append((ax, ay, bx, by, z, pid, False)); px, py = nx, ny
                        else:
                            i += 1
                    except (IndexError, ValueError):
                        i += 1
        elif tag == "text":
            fs = resolve_font_size(el, class_fs, 12.0)
            anchor = el.attrib.get("text-anchor", "start")
            tx = fnum(el.attrib.get("x"))
            ty = fnum(el.attrib.get("y"))
            tspans = [c for c in el if strip_ns(c.tag) == "tspan"]
            has_multiline_tspan = any(("y" in ts.attrib or ("dy" in ts.attrib and "x" in ts.attrib)) for ts in tspans)
            lines = []
            if tspans and has_multiline_tspan:
                cur_y = ty
                for ts in tspans:
                    tstr = "".join(ts.itertext()).strip()
                    if not tstr:
                        continue
                    lx = fnum(ts.attrib.get("x"), tx)
                    if "y" in ts.attrib:
                        cur_y = fnum(ts.attrib.get("y"))
                    elif "dy" in ts.attrib:
                        cur_y += fnum(ts.attrib.get("dy"))
                    raw_fs = ts.attrib.get("font-size")
                    lfs = fs * fnum(raw_fs, 100.0) / 100.0 if (raw_fs and "%" in str(raw_fs)) else resolve_font_size(ts, class_fs, fs)
                    h_sub, h_sup = detect_sub_sup(ts, tstr)
                    lines.append((tstr, lx, cur_y, lfs, h_sub, h_sup))
            else:
                tstr = "".join(el.itertext()).strip()
                if tstr:
                    h_sub, h_sup = detect_sub_sup(el, tstr)
                    lines.append((tstr, tx, ty, fs, h_sub, h_sup))
            z = next_z()
            for tstr, lx, ly, lfs, h_sub, h_sup in lines:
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
                    "has_sub": h_sub, "has_sup": h_sup,
                    "ext_y": ext_top, "ext_h": ext_h,
                })

        for child in el:
            walk(child, m, in_defs)

    walk(root)

    if images > 0:
        errors.append(f"Found {images} embedded <image> element(s); architecture SVGs must be 100% native vector.")
    if len(texts) == 0:
        errors.append("No editable <text> elements found.")
    if semantic_groups < 2:
        warnings.append(f"Low semantic grouping ({semantic_groups} named <g id=...> groups); add layer groups for editability.")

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
    for seg in segments:
        for t in texts:
            if seg_intersects_rect(seg[0], seg[1], seg[2], seg[3], t["x"], t["y"], t["w"], t["h"], pad=1.5):
                errors.append(f"Connector arrow crosses text: '{t['text'][:28]}'")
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
            "ellipses": len(ellipses),
            "texts": len(texts),
            "connector_segments": len(segments),
            "semantic_groups": semantic_groups,
            "raster_images": images,
        },
        "errors": errors,
        "warnings": warnings,
    }


def main():
    ap = argparse.ArgumentParser(description="Audit academic SVG for editability, overflow, overlap, occlusion, sub/sup collision, and collinear connectors.")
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
            print(f"[{status}] {p} | texts={res['stats'].get('texts',0)} groups={res['stats'].get('semantic_groups',0)} errors={len(res['errors'])} warnings={len(res['warnings'])}")
            for e in res["errors"]:
                print(f"  ERROR: {e}")
            for w in res["warnings"]:
                print(f"  WARN : {w}")
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
