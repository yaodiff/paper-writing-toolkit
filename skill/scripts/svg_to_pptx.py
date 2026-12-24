#!/usr/bin/env python3
"""
Convert a native vector SVG diagram into a 100% native editable PowerPoint (.pptx) file.
Zero external dependencies (pure Python stdlib).
Preserves:
- Native preset shapes (rect, roundRect with exact corner radius, ellipse/circle)
- Native freeform shapes (<a:custGeom>) for polygons, cells, membranes, curves, and arc bridges
- Native connectors (<p:cxnSp>) & freeform arrows with native arrowheads (<a:tailEnd>/<a:headEnd>)
- Native editable text boxes (txBox="1") with multi-run bold/italic/color & DrawingML sub/superscripts
- Native linear/radial gradients (<a:gradFill>), fill/stroke opacity, and dashed strokes (<a:prstDash>)
- Native PowerPoint grouping (<p:grpSp>) for semantic <g id="..."> component groups
- Zero embedded raster/SVG images (<p:pic> count == 0)
"""
import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

sys.dont_write_bytecode = True
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from pptx_ooxml import write_pptx_archive
from svg_css import Stylesheet
from svg_path_geom import ops_bbox, parse_svg_path

NAMED_COLORS = {
    "white": "FFFFFF", "black": "000000", "red": "FF0000", "green": "008000",
    "blue": "0000FF", "gray": "808080", "grey": "808080", "orange": "FFA500",
    "purple": "800080", "yellow": "FFFF00", "cyan": "00FFFF", "magenta": "FF00FF",
}


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def fnum(val, default=0.0):
    if val is None:
        return default
    m = re.match(r"\s*([-+]?[0-9]*\.?[0-9]+)", str(val))
    return float(m.group(1)) if m else default


def parse_color(val: str):
    if not val:
        return None
    v = val.strip().lower()
    if v in ("none", "transparent"):
        return None
    if v.startswith("url("):
        m = re.search(r"#([^)\s'\"]+)", val)
        return ("url", m.group(1)) if m else None
    if v.startswith("#"):
        h = v[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return ("rgb", h.upper()) if len(h) == 6 else None
    m = re.match(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", v)
    if m:
        return ("rgb", "{:02X}{:02X}{:02X}".format(int(m.group(1)), int(m.group(2)), int(m.group(3))))
    if v in NAMED_COLORS:
        return ("rgb", NAMED_COLORS[v])
    return None


def parse_gradients(root):
    grads = {}
    for el in root.iter():
        tag = strip_ns(el.tag)
        if tag in ("linearGradient", "radialGradient") and el.attrib.get("id"):
            stops = []
            for st in el:
                if strip_ns(st.tag) == "stop":
                    off_raw = st.attrib.get("offset", "0")
                    pos = fnum(off_raw, 0.0)
                    if "%" not in str(off_raw) and pos <= 1.0:
                        pos *= 100.0
                    pos_emu = max(0, min(100000, int(round(pos * 1000))))
                    col_raw = st.attrib.get("stop-color")
                    if not col_raw and "style" in st.attrib:
                        mc = re.search(r"stop-color\s*:\s*([^;]+)", st.attrib["style"])
                        col_raw = mc.group(1) if mc else None
                    c = parse_color(col_raw or "#FFFFFF")
                    rgb = c[1] if c and c[0] == "rgb" else "FFFFFF"
                    op = fnum(st.attrib.get("stop-opacity"), 1.0)
                    stops.append((pos_emu, rgb, op))
            if stops:
                x1, y1 = fnum(el.attrib.get("x1"), 0.0), fnum(el.attrib.get("y1"), 0.0)
                x2, y2 = fnum(el.attrib.get("x2"), 1.0), fnum(el.attrib.get("y2"), 0.0)
                ang = int(round((math.degrees(math.atan2(y2 - y1, x2 - x1)) % 360.0) * 60000))
                grads[el.attrib["id"]] = {"type": tag, "stops": stops, "ang": ang}
    return grads


def parse_translate(el):
    tr = el.attrib.get("transform", "")
    dx, dy = 0.0, 0.0
    for m in re.finditer(r"translate\(\s*([-+]?[0-9.]+)(?:[\s,]+([-+]?[0-9.]+))?\s*\)", tr):
        dx += float(m.group(1))
        if m.group(2) is not None:
            dy += float(m.group(2))
    return dx, dy


def fill_xml(st, grads):
    raw = st.get("fill")
    if raw is None:
        return '<a:solidFill><a:srgbClr val="000000"/></a:solidFill>'
    c = parse_color(raw)
    if not c:
        return "<a:noFill/>"
    op = max(0.0, min(1.0, fnum(st.get("fill-opacity"), 1.0) * fnum(st.get("opacity"), 1.0)))
    alpha = f'<a:alpha val="{int(round(op * 100000))}"/>' if op < 0.995 else ""
    if c[0] == "rgb":
        return f'<a:solidFill><a:srgbClr val="{c[1]}">{alpha}</a:srgbClr></a:solidFill>'
    gid = c[1]
    if gid in grads:
        g = grads[gid]
        gs = []
        for pos, rgb, sop in g["stops"]:
            eff = sop * op
            sa = f'<a:alpha val="{int(round(eff * 100000))}"/>' if eff < 0.995 else ""
            gs.append(f'<a:gs pos="{pos}"><a:srgbClr val="{rgb}">{sa}</a:srgbClr></a:gs>')
        if g["type"] == "radialGradient":
            geom = '<a:path path="circle"><a:fillToRect l="35000" t="30000" r="65000" b="70000"/></a:path>'
        else:
            geom = f'<a:lin ang="{g["ang"]}" scaled="1"/>'
        return f'<a:gradFill><a:gsLst>{"".join(gs)}</a:gsLst>{geom}</a:gradFill>'
    # Pattern fill fallback (honestly approximated as soft neutral tint; noted in REPORT.md)
    return '<a:solidFill><a:srgbClr val="E2E8F0"><a:alpha val="65000"/></a:srgbClr></a:solidFill>'


def line_xml(st, scale_emu):
    c = parse_color(st.get("stroke", "none"))
    if not c:
        return '<a:ln><a:noFill/></a:ln>'
    rgb = c[1] if c[0] == "rgb" else "334155"
    sw_px = fnum(st.get("stroke-width"), 1.2)
    w_emu = max(6350, int(round(sw_px * scale_emu)))
    op = max(0.0, min(1.0, fnum(st.get("stroke-opacity"), 1.0) * fnum(st.get("opacity"), 1.0)))
    alpha = f'<a:alpha val="{int(round(op * 100000))}"/>' if op < 0.995 else ""
    dash_raw = (st.get("stroke-dasharray") or "").strip().lower()
    dash = ""
    if dash_raw and dash_raw != "none":
        nums = [fnum(x) for x in re.split(r"[\s,]+", dash_raw) if x]
        dash = '<a:prstDash val="sysDot"/>' if (nums and nums[0] <= 2.5) else '<a:prstDash val="dash"/>'
    head = '<a:headEnd type="triangle" w="med" len="med"/>' if st.get("marker-start") else ""
    tail = '<a:tailEnd type="triangle" w="med" len="med"/>' if st.get("marker-end") else ""
    return f'<a:ln w="{w_emu}" cap="rnd"><a:solidFill><a:srgbClr val="{rgb}">{alpha}</a:srgbClr></a:solidFill>{dash}<a:round/>{head}{tail}</a:ln>'


# Unicode super/subscript characters are missing from many PPT fonts (they show as boxes),
# so they become ordinary characters carrying native super/subscript formatting.
SUPER_CHARS = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ", "0123456789+−=()ni"))
SUB_CHARS = dict(zip("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼ", "0123456789+−=()aeoxhklmnpstij"))
# Dingbats without a glyph in Arial-class fonts -> closest character that has one.
GLYPH_SUBSTITUTES = {"✕": "×", "✖": "×"}
SUB_BASELINE, SUPER_BASELINE = -25000, 30000


def split_script_runs(text: str, baseline: int):
    """Split text into (text, baseline) pieces with Unicode super/subscripts normalised."""
    out = []
    for ch in text:
        if ch in SUPER_CHARS:
            c, bl = SUPER_CHARS[ch], SUPER_BASELINE
        elif ch in SUB_CHARS:
            c, bl = SUB_CHARS[ch], SUB_BASELINE
        else:
            c, bl = GLYPH_SUBSTITUTES.get(ch, ch), baseline
        if out and out[-1][1] == bl:
            out[-1][0] += c
        else:
            out.append([c, bl])
    return [(t, b) for t, b in out]


def text_fill(st):
    """Effective text colour as (RRGGBB, alpha 0-1); SVG's initial fill is black. None = invisible."""
    c = parse_color(st.get("fill", "#000000"))
    if not c or c[0] != "rgb":
        return None
    return c[1], max(0.0, min(1.0, fnum(st.get("fill-opacity"), 1.0) * fnum(st.get("opacity"), 1.0)))


def text_paragraphs(el, st, css):
    """[[(text, style, baseline), ...], ...] for one <text>; whitespace collapsed like a browser."""
    paras = [[]]

    def add(raw, rst, bl):
        for t, b in split_script_runs(re.sub(r"\s+", " ", raw or ""), bl):
            if t:
                paras[-1].append([t, rst, b])

    def visit(node, nst, bl):
        add(node.text, nst, bl)
        for child in node:
            if strip_ns(child.tag) == "tspan":
                cst = css.resolve(child, nst)
                is_break = ("y" in child.attrib or ("dy" in child.attrib and "x" in child.attrib)) and paras[-1]
                if is_break:
                    paras.append([])
                shift = (cst.get("baseline-shift") or "").lower()
                cbl = {"sub": SUB_BASELINE, "super": SUPER_BASELINE}.get(shift, bl)
                if not shift and not is_break and "dy" in child.attrib and "x" not in child.attrib:
                    dyv = fnum(child.attrib.get("dy"), 0.0)
                    cbl = SUB_BASELINE if dyv > 1.0 else (SUPER_BASELINE if dyv < -1.0 else 0)
                visit(child, cst, cbl)
            add(child.tail, nst, bl)

    visit(el, st, 0)
    out = []
    for runs in paras:
        # Leading/trailing blanks would shift aligned text; SVG does not render them.
        while runs and not runs[0][0].strip():
            runs.pop(0)
        while runs and not runs[-1][0].strip():
            runs.pop()
        if runs:
            runs[0][0] = runs[0][0].lstrip()
            runs[-1][0] = runs[-1][0].rstrip()
            out.append([tuple(r) for r in runs])
    return out


def estimate_text_w(text: str, fs: float) -> float:
    w = 0.0
    for ch in text:
        code = ord(ch)
        if 0x4E00 <= code <= 0x9FFF or 0x3000 <= code <= 0x303F or 0xFF00 <= code <= 0xFFEF:
            w += 1.04 * fs
        elif ch.isupper() or ch in "WM@#%&":
            w += 0.68 * fs
        elif ch in "ilI1.,:;|!()[]{} ":
            w += 0.36 * fs
        else:
            w += 0.56 * fs
    return w


class SvgToPptxConverter:
    def __init__(self, svg_path: str):
        self.tree = ET.parse(svg_path)
        self.root = self.tree.getroot()
        vb = self.root.attrib.get("viewBox", "")
        parts = [float(x) for x in re.split(r"[\s,]+", vb.strip()) if x]
        if len(parts) == 4:
            self.vx, self.vy, self.vw, self.vh = parts
        else:
            self.vx, self.vy = 0.0, 0.0
            self.vw = fnum(self.root.attrib.get("width"), 1240.0)
            self.vh = fnum(self.root.attrib.get("height"), 660.0)
        # Standard PowerPoint widescreen width: 13.333 in = 12,192,000 EMU (960 pt)
        self.slide_cx = 12192000
        self.scale = self.slide_cx / self.vw
        self.slide_cy = int(round(self.vh * self.scale))
        self.pt_per_px = 960.0 / self.vw
        self.css = Stylesheet(self.root)
        self.grads = parse_gradients(self.root)
        self.next_id = 2

    def alloc_id(self) -> int:
        sid = self.next_id
        self.next_id += 1
        return sid

    def emu_x(self, x: float) -> int:
        return int(round((x - self.vx) * self.scale))

    def emu_y(self, y: float) -> int:
        return int(round((y - self.vy) * self.scale))

    def emu_d(self, d: float) -> int:
        return max(1, int(round(d * self.scale)))

    def make_preset_shape(self, name, prst, x, y, w, h, st, av_lst=""):
        sid = self.alloc_id()
        ox, oy, cx, cy = self.emu_x(x), self.emu_y(y), self.emu_d(w), self.emu_d(h)
        av = f"<a:avLst>{av_lst}</a:avLst>" if av_lst else "<a:avLst/>"
        xml = (
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{ox}" y="{oy}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="{prst}">{av}</a:prstGeom>{fill_xml(st, self.grads)}{line_xml(st, self.scale)}</p:spPr></p:sp>'
        )
        return xml, (ox, oy, ox + cx, oy + cy)

    def make_line_connector(self, name, x1, y1, x2, y2, st):
        sid = self.alloc_id()
        minx, maxx = min(x1, x2), max(x1, x2)
        miny, maxy = min(y1, y2), max(y1, y2)
        ox, oy = self.emu_x(minx), self.emu_y(miny)
        cx = max(0, int(round((maxx - minx) * self.scale)))
        cy = max(0, int(round((maxy - miny) * self.scale)))
        fh = ' flipH="1"' if x2 < x1 else ""
        fv = ' flipV="1"' if y2 < y1 else ""
        xml = (
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm{fh}{fv}><a:off x="{ox}" y="{oy}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom>{line_xml(st, self.scale)}</p:spPr></p:cxnSp>'
        )
        return xml, (ox, oy, ox + max(cx, 12700), oy + max(cy, 12700))

    def make_freeform(self, name, ops, st, closed=False):
        bb = ops_bbox(ops)
        if not bb:
            return None, None
        minx, miny, maxx, maxy = bb
        w = max(maxx - minx, 0.5)
        h = max(maxy - miny, 0.5)
        ox, oy, cx, cy = self.emu_x(minx), self.emu_y(miny), self.emu_d(w), self.emu_d(h)
        # Local integer coordinate space (scaled by 100 for sub-pixel precision)
        lw, lh = max(1, int(round(w * 100))), max(1, int(round(h * 100)))
        def lx(v): return int(round((v - minx) * 100))
        def ly(v): return int(round((v - miny) * 100))
        cmds = []
        for op in ops:
            k = op[0]
            if k == "M":
                cmds.append(f'<a:moveTo><a:pt x="{lx(op[1])}" y="{ly(op[2])}"/></a:moveTo>')
            elif k == "L":
                cmds.append(f'<a:lnTo><a:pt x="{lx(op[1])}" y="{ly(op[2])}"/></a:lnTo>')
            elif k == "Q":
                cmds.append(f'<a:quadBezTo><a:pt x="{lx(op[1])}" y="{ly(op[2])}"/><a:pt x="{lx(op[3])}" y="{ly(op[4])}"/></a:quadBezTo>')
            elif k == "C":
                cmds.append(
                    f'<a:cubicBezTo><a:pt x="{lx(op[1])}" y="{ly(op[2])}"/>'
                    f'<a:pt x="{lx(op[3])}" y="{ly(op[4])}"/><a:pt x="{lx(op[5])}" y="{ly(op[6])}"/></a:cubicBezTo>'
                )
            elif k == "Z":
                cmds.append("<a:close/>")
        if closed and (not ops or ops[-1][0] != "Z"):
            cmds.append("<a:close/>")
        sid = self.alloc_id()
        # For open paths with no explicit fill, prevent default black fill
        st_use = dict(st)
        if not closed and "fill" not in st_use:
            st_use["fill"] = "none"
        xml = (
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{ox}" y="{oy}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="{lw}" b="{lh}"/>'
            f'<a:pathLst><a:path w="{lw}" h="{lh}">{"".join(cmds)}</a:path></a:pathLst></a:custGeom>'
            f'{fill_xml(st_use, self.grads)}{line_xml(st_use, self.scale)}</p:spPr></p:sp>'
        )
        return xml, (ox, oy, ox + cx, oy + cy)

    def make_textbox(self, el, ox_px, oy_px, st):
        fs = fnum(st.get("font-size"), 12.0)
        anchor = (st.get("text-anchor") or "start").strip().lower()
        tx = ox_px + fnum(el.attrib.get("x"))
        ty = oy_px + fnum(el.attrib.get("y"))

        para_runs = text_paragraphs(el, st, self.css)
        if not para_runs:
            return None, None
        max_tw = max(estimate_text_w("".join(r[0] for r in p).strip(), fs) for p in para_runs)
        tw = max(max_tw + 12.0, fs * 1.6)
        th = fs * 1.45 * len(para_runs)
        # The box edge sits exactly on the SVG anchor and the box never auto-resizes, so left- and
        # right-aligned columns stay flush even when the opening app's font is wider or narrower.
        bx = tx - tw / 2.0 if anchor == "middle" else (tx - tw if anchor == "end" else tx)
        central = (st.get("dominant-baseline") or "").lower() in ("central", "middle")
        by = ty - th / 2.0 if central else ty - fs * 1.04
        ox, oy, cx, cy = self.emu_x(bx), self.emu_y(by), self.emu_d(tw), self.emu_d(th)
        algn = "ctr" if anchor == "middle" else ("r" if anchor == "end" else "l")

        p_xmls = []
        for runs in para_runs:
            r_xmls = []
            for rtxt, rst, bl in runs:
                # Super/subscripts keep the body size: PowerPoint shrinks them itself via baseline.
                r_fs_raw = str(rst.get("font-size", fs))
                r_fs = fs if bl != 0 else (fs * fnum(r_fs_raw) / 100.0 if "%" in r_fs_raw else fnum(r_fs_raw, fs))
                sz = max(500, int(round(r_fs * self.pt_per_px * 100)))
                fw = str(rst.get("font-weight", "400")).lower()
                bold = ' b="1"' if (fw in ("bold", "700", "800", "600") or fnum(fw, 400) >= 600) else ""
                ital = ' i="1"' if str(rst.get("font-style", "")).lower() == "italic" else ""
                bl_attr = f' baseline="{bl}"' if bl != 0 else ""
                fill = text_fill(rst)
                if fill:
                    rgb, op = fill
                    alpha = f'<a:alpha val="{int(round(op * 100000))}"/>' if op < 0.995 else ""
                    fill_run = f'<a:solidFill><a:srgbClr val="{rgb}">{alpha}</a:srgbClr></a:solidFill>'
                else:
                    fill_run = "<a:noFill/>"
                r_xmls.append(
                    f'<a:r><a:rPr lang="zh-CN" sz="{sz}"{bold}{ital}{bl_attr} dirty="0">'
                    f'{fill_run}'
                    f'<a:latin typeface="Arial"/><a:ea typeface="Noto Sans SC"/></a:rPr>'
                    f'<a:t>{escape(rtxt)}</a:t></a:r>'
                )
            p_xmls.append(f'<a:p><a:pPr algn="{algn}"/>{"".join(r_xmls)}</a:p>')

        rot_attr = ""
        mrot = re.search(r"rotate\(\s*([-+]?[0-9.]+)", el.attrib.get("transform", ""))
        if mrot:
            rot_deg = float(mrot.group(1)) % 360.0
            rot_attr = f' rot="{int(round(rot_deg * 60000))}"'

        sid = self.alloc_id()
        xml = (
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Text {sid}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm{rot_attr}><a:off x="{ox}" y="{oy}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"><a:noAutofit/></a:bodyPr>'
            f'<a:lstStyle/>{"".join(p_xmls)}</p:txBody></p:sp>'
        )
        return xml, (ox, oy, ox + cx, oy + cy)

    def walk(self, el, ox=0.0, oy=0.0, inherited=None, in_defs=False):
        if inherited is None:
            inherited = {}
        tag = strip_ns(el.tag)
        if tag in ("defs", "marker", "clipPath", "mask", "pattern", "style", "title", "desc"):
            return []
        dx, dy = parse_translate(el)
        cx, cy = ox + dx, oy + dy
        st = self.css.resolve(el, inherited)

        if tag == "svg":
            items = []
            for ch in el:
                items.extend(self.walk(ch, cx, cy, st, in_defs))
            return items

        if tag == "g":
            children = []
            for ch in el:
                children.extend(self.walk(ch, cx, cy, st, in_defs))
            gid = el.attrib.get("id", "")
            # Group semantic <g id="..."> components into native PowerPoint <p:grpSp>
            if gid and len(children) >= 2:
                bbs = [b for _, b in children if b]
                if bbs:
                    gx1 = min(b[0] for b in bbs)
                    gy1 = min(b[1] for b in bbs)
                    gx2 = max(b[2] for b in bbs)
                    gy2 = max(b[3] for b in bbs)
                    gcx, gcy = max(1, gx2 - gx1), max(1, gy2 - gy1)
                    sid = self.alloc_id()
                    inner = "\n".join(x for x, _ in children)
                    gxml = (
                        f'<p:grpSp><p:nvGrpSpPr><p:cNvPr id="{sid}" name="{escape(gid)}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                        f'<p:grpSpPr><a:xfrm><a:off x="{gx1}" y="{gy1}"/><a:ext cx="{gcx}" cy="{gcy}"/>'
                        f'<a:chOff x="{gx1}" y="{gy1}"/><a:chExt cx="{gcx}" cy="{gcy}"/></a:xfrm></p:grpSpPr>\n'
                        f'{inner}\n</p:grpSp>'
                    )
                    return [(gxml, (gx1, gy1, gx2, gy2))]
            return children

        if tag == "rect":
            x, y = cx + fnum(el.attrib.get("x")), cy + fnum(el.attrib.get("y"))
            w, h = fnum(el.attrib.get("width")), fnum(el.attrib.get("height"))
            # Skip full-canvas white background rect (already set as slide bg)
            if w >= self.vw * 0.98 and h >= self.vh * 0.98 and (st.get("fill") or "").lower() in ("#ffffff", "#fff", "white"):
                return []
            if w <= 0 or h <= 0:
                return []
            rx = fnum(el.attrib.get("rx"), fnum(el.attrib.get("ry"), 0.0))
            if rx > 0.5:
                adj = min(50000, int(round((rx / min(w, h)) * 100000)))
                return [self.make_preset_shape("RoundRect", "roundRect", x, y, w, h, st, f'<a:gd name="adj" fmla="val {adj}"/>')]
            return [self.make_preset_shape("Rect", "rect", x, y, w, h, st)]

        if tag == "circle":
            r = fnum(el.attrib.get("r"))
            if r <= 0:
                return []
            ex, ey = cx + fnum(el.attrib.get("cx")), cy + fnum(el.attrib.get("cy"))
            return [self.make_preset_shape("Circle", "ellipse", ex - r, ey - r, 2 * r, 2 * r, st)]

        if tag == "ellipse":
            rx, ry = fnum(el.attrib.get("rx")), fnum(el.attrib.get("ry"))
            if rx <= 0 or ry <= 0:
                return []
            ex, ey = cx + fnum(el.attrib.get("cx")), cy + fnum(el.attrib.get("cy"))
            return [self.make_preset_shape("Ellipse", "ellipse", ex - rx, ey - ry, 2 * rx, 2 * ry, st)]

        if tag == "line":
            x1, y1 = cx + fnum(el.attrib.get("x1")), cy + fnum(el.attrib.get("y1"))
            x2, y2 = cx + fnum(el.attrib.get("x2")), cy + fnum(el.attrib.get("y2"))
            return [self.make_line_connector("Line", x1, y1, x2, y2, st)]

        if tag in ("polygon", "polyline"):
            pts = [float(v) for v in re.findall(r"[-+]?[0-9]*\.?[0-9]+", el.attrib.get("points", ""))]
            if len(pts) < 4:
                return []
            ops = [("M", pts[0] + cx, pts[1] + cy)]
            for k in range(2, len(pts) - 1, 2):
                ops.append(("L", pts[k] + cx, pts[k + 1] + cy))
            closed = tag == "polygon"
            if closed:
                ops.append(("Z",))
            res = self.make_freeform(tag.capitalize(), ops, st, closed=closed)
            return [res] if res[0] else []

        if tag == "path":
            ops = parse_svg_path(el.attrib.get("d", ""), cx, cy)
            if not ops:
                return []
            # Straight 2-point path -> native <p:cxnSp> connector
            if len(ops) == 2 and ops[0][0] == "M" and ops[1][0] == "L" and not parse_color(st.get("fill", "none")):
                return [self.make_line_connector("Connector", ops[0][1], ops[0][2], ops[1][1], ops[1][2], st)]
            closed = any(op[0] == "Z" for op in ops)
            res = self.make_freeform("Freeform", ops, st, closed=closed)
            return [res] if res[0] else []

        if tag == "text":
            res = self.make_textbox(el, cx, cy, st)
            return [res] if res[0] else []

        return []

    def convert(self, out_path: str):
        items = self.walk(self.root)
        shapes_xml = "\n".join(x for x, _ in items if x)
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        write_pptx_archive(out_path, self.slide_cx, self.slide_cy, shapes_xml, bg_hex="FFFFFF")
        return len(items)


def main():
    ap = argparse.ArgumentParser(description="Convert native SVG diagram to 100% editable native PPTX (zero dependencies).")
    ap.add_argument("svg", help="Input SVG path")
    ap.add_argument("pptx", nargs="?", help="Output PPTX path (default: same stem .pptx)")
    args = ap.parse_args()
    svg_p = os.path.abspath(args.svg)
    pptx_p = os.path.abspath(args.pptx) if args.pptx else os.path.splitext(svg_p)[0] + ".pptx"
    conv = SvgToPptxConverter(svg_p)
    n = conv.convert(pptx_p)
    for sel in conv.css.unsupported:
        print(f"WARN CSS selector not applied (use a plain tag/.class/#id): {sel}", file=sys.stderr)
    print(f"OK {svg_p} -> {pptx_p} ({n} top-level objects/groups, {os.path.getsize(pptx_p)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
