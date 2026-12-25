#!/usr/bin/env python3
"""
Inspect and validate native editable PPTX files produced by svg_to_pptx.py.
Pure Python stdlib: validates ZIP/XML integrity and counts native shapes, freeforms,
text boxes, connectors/arrows, groups, gradients, sub/sup runs, and embedded images (must be 0).
Also checks that super/subscripts keep the body font size (PowerPoint shrinks them itself), that no
Unicode super/subscript characters remain, that text boxes do not auto-resize, and, against the source
SVG (same file name, or --svg), that every character has the colour the SVG actually renders.
"""
import argparse
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.dont_write_bytecode = True
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from svg_css import Stylesheet
from svg_to_pptx import SUB_CHARS, SUPER_CHARS, resolve_font_pair, strip_ns, text_fill, text_paragraphs

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}


def pptx_text_colors(sp):
    """[(character, 'RRGGBB', alpha%), ...] for one text box."""
    out = []
    for r in sp.iterfind("p:txBody/a:p/a:r", NS):
        clr = r.find("a:rPr/a:solidFill/a:srgbClr", NS)
        al = clr.find("a:alpha", NS) if clr is not None else None
        key = (clr.attrib["val"].upper() if clr is not None else None,
               round(int(al.attrib["val"]) / 1000) if al is not None else 100)
        out.extend((ch,) + key for ch in r.findtext("a:t", "", NS))
    return out


def svg_text_colors(svg_path):
    """Same structure as pptx_text_colors, one list per visible SVG <text>, in document order."""
    root = ET.parse(svg_path).getroot()
    css = Stylesheet(root)
    texts = []

    def walk(el, inherited):
        tag = strip_ns(el.tag)
        if tag in ("defs", "marker", "clipPath", "mask", "pattern", "style", "title", "desc"):
            return
        st = css.resolve(el, inherited)
        if tag == "text":
            chars = []
            for para in text_paragraphs(el, st, css):
                for txt, rst, _ in para:
                    rgb, op = text_fill(rst) or (None, 1.0)
                    alpha = round(op * 100) if op < 0.995 else 100
                    chars.extend((ch, rgb, alpha) for ch in txt)
            if chars:
                texts.append(chars)
            return
        for ch in el:
            walk(ch, st)

    walk(root, {})
    return texts


def font_family_kind(face: str):
    f = (face or "").lower()
    if any(k in f for k in ("courier", "consolas", "mono")):
        return "mono"
    if any(k in f for k in ("times", "serif", "song", "simsun", "georgia", "cambria")):
        return "serif"
    if any(k in f for k in ("arial", "sans", "helvetica", "pingfang", "yahei", "heiti")):
        return "sans"
    return "other"


def svg_expected_font_pairs(svg_path):
    root = ET.parse(svg_path).getroot()
    css = Stylesheet(root)
    pairs = set()

    def walk(el, inherited):
        tag = strip_ns(el.tag)
        if tag in ("defs", "marker", "clipPath", "mask", "pattern", "style", "title", "desc"):
            return
        st = css.resolve(el, inherited)
        if tag == "text":
            for para in text_paragraphs(el, st, css):
                for _, rst, _ in para:
                    pairs.add(resolve_font_pair(rst.get("font-family", st.get("font-family", ""))))
            return
        for ch in el:
            walk(ch, st)

    walk(root, {})
    return pairs


def check_text(sp, errors, font_pairs=None):
    """Super/subscript size, leftover Unicode scripts, font pairs, and box anchoring of one text box."""
    label = "".join(t.text or "" for t in sp.iterfind(".//a:t", NS))[:24]
    body = sp.find("p:txBody/a:bodyPr", NS)
    if body is not None and (body.find("a:spAutoFit", NS) is not None or body.find("a:normAutofit", NS) is not None):
        errors.append(f"Text box auto-resizes, aligned edges can drift: '{label}'")
    for para in sp.iterfind("p:txBody/a:p", NS):
        runs = [(r.find("a:rPr", NS), r.findtext("a:t", "", NS)) for r in para.iterfind("a:r", NS)]
        base = [int(p.get("sz", 0)) for p, _ in runs if p is not None and int(p.get("baseline", 0)) == 0]
        for p, txt in runs:
            if p is None:
                continue
            if font_pairs is not None:
                lat = p.find("a:latin", NS)
                ea = p.find("a:ea", NS)
                font_pairs.add((lat.get("typeface") if lat is not None else None, ea.get("typeface") if ea is not None else None))
            if int(p.get("baseline", 0)) != 0 and base and int(p.get("sz", 0)) < min(base):
                errors.append(f"Super/subscript '{txt}' shrunk twice (sz {p.get('sz')} < body {min(base)}): '{label}'")
            left = [c for c in txt if c in SUPER_CHARS or c in SUB_CHARS]
            if left:
                errors.append(f"Unicode super/subscript characters {left} may show as boxes: '{label}'")


def compare_colors(slide_texts, svg_path, errors):
    svg_texts = svg_text_colors(svg_path)
    if len(svg_texts) != len(slide_texts):
        errors.append(f"Text count differs: SVG {len(svg_texts)}, PPTX {len(slide_texts)}")
        return 0
    same = 0
    for want, got in zip(svg_texts, slide_texts):
        label = "".join(c[0] for c in want)[:24]
        if [c[0] for c in want] != [c[0] for c in got]:
            errors.append(f"Text differs from SVG: '{label}'")
            continue
        bad = next(((w, g) for w, g in zip(want, got) if w != g), None)
        if bad:
            errors.append(f"Text colour differs at '{bad[0][0]}' (SVG {bad[0][1:]}, PPTX {bad[1][1:]}): '{label}'")
        else:
            same += 1
    return same


def inspect_pptx(path: str, svg_path=None):
    errors = []
    counts = {
        "preset_shapes": 0,
        "freeform_shapes": 0,
        "textboxes": 0,
        "connectors_and_arrows": 0,
        "groups": 0,
        "images": 0,
        "gradients": 0,
        "dashed_lines": 0,
        "sub_sup_runs": 0,
    }
    media_files = []
    slide_texts = []
    pptx_font_pairs = set()
    with zipfile.ZipFile(path, "r") as zf:
        names = zf.namelist()
        for n in names:
            if n.startswith("ppt/media/"):
                media_files.append(n)
            if n.endswith(".xml") or n.endswith(".rels"):
                try:
                    ET.fromstring(zf.read(n))
                except ET.ParseError as e:
                    errors.append(f"XML parse error in {n}: {e}")
        slide_names = [n for n in names if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        if not slide_names:
            errors.append("No slide XML found in PPTX.")
        for sn in slide_names:
            root = ET.fromstring(zf.read(sn))
            for el in root.iter():
                tag = el.tag.split("}", 1)[-1]
                if tag == "pic":
                    counts["images"] += 1
                elif tag == "grpSp":
                    counts["groups"] += 1
                elif tag == "cxnSp":
                    counts["connectors_and_arrows"] += 1
                elif tag == "sp":
                    nv = el.find("p:nvSpPr/p:cNvSpPr", NS)
                    is_tx = nv is not None and nv.attrib.get("txBox") == "1"
                    if is_tx:
                        counts["textboxes"] += 1
                        check_text(el, errors, pptx_font_pairs)
                        slide_texts.append(pptx_text_colors(el))
                    else:
                        spPr = el.find("p:spPr", NS)
                        has_cust = spPr is not None and spPr.find("a:custGeom", NS) is not None
                        ln = spPr.find("a:ln", NS) if spPr is not None else None
                        has_arrow = ln is not None and (ln.find("a:tailEnd", NS) is not None or ln.find("a:headEnd", NS) is not None)
                        is_no_fill = spPr is not None and spPr.find("a:noFill", NS) is not None
                        if has_arrow or (has_cust and is_no_fill and ln is not None):
                            counts["connectors_and_arrows"] += 1
                        elif has_cust:
                            counts["freeform_shapes"] += 1
                        else:
                            counts["preset_shapes"] += 1
                elif tag == "gradFill":
                    counts["gradients"] += 1
                elif tag == "prstDash":
                    counts["dashed_lines"] += 1
                elif tag == "rPr" and "baseline" in el.attrib and el.attrib["baseline"] != "0":
                    counts["sub_sup_runs"] += 1

    if media_files:
        counts["images"] += len(media_files)
        errors.append(f"Found embedded media file(s) in ppt/media/: {media_files}")
    if counts["images"] > 0:
        errors.append(f"Embedded image count must be 0, found {counts['images']}.")
    if counts["textboxes"] == 0:
        errors.append("No editable textboxes found.")

    color_matched = compare_colors(slide_texts, svg_path, errors) if svg_path else None

    # Font consistency checks across PPTX runs and vs source SVG
    latin_kinds = set()
    for lat, ea in sorted(pptx_font_pairs):
        lk, ek = font_family_kind(lat), font_family_kind(ea)
        if lk in ("serif", "sans"):
            latin_kinds.add(lk)
        if lk in ("serif", "sans") and ek in ("serif", "sans") and lk != ek:
            errors.append(f"PPTX font mismatch: Latin '{lat}' ({lk}) paired with EA '{ea}' ({ek})")
    if len(latin_kinds) > 1:
        errors.append(f"PPTX mixes serif and sans-serif fonts across slide: {sorted(pptx_font_pairs)}")
    if svg_path:
        exp_pairs = svg_expected_font_pairs(svg_path)
        if exp_pairs and pptx_font_pairs != exp_pairs:
            errors.append(f"PPTX fonts {sorted(pptx_font_pairs)} differ from SVG {sorted(exp_pairs)}")

    return {
        "color_matched": color_matched,
        "font_pairs": sorted(pptx_font_pairs),
        "ok": len(errors) == 0,
        "file": path,
        "size_kb": round(os.path.getsize(path) / 1024.0, 1),
        "counts": counts,
        "errors": errors,
    }


def main():
    ap = argparse.ArgumentParser(description="Inspect native PPTX elements and verify zero embedded images.")
    ap.add_argument("files", nargs="+", help="PPTX file(s) to inspect")
    ap.add_argument("--svg", help="Source SVG for the colour check (default: same name next to the PPTX)")
    ap.add_argument("--json", action="store_true", help="Print JSON output")
    args = ap.parse_args()

    if args.svg and len(args.files) != 1:
        ap.error("--svg works with exactly one PPTX")
    all_ok = True
    results = []
    for p in args.files:
        svg = args.svg or os.path.splitext(p)[0] + ".svg"
        if args.svg and not os.path.exists(svg):
            ap.error(f"SVG not found: {svg}")
        res = inspect_pptx(p, svg if os.path.exists(svg) else None)
        results.append(res)
        if not res["ok"]:
            all_ok = False
        if not args.json:
            c = res["counts"]
            st = "PASS" if res["ok"] else "FAIL"
            native_shapes = c["preset_shapes"] + c["freeform_shapes"]
            fp_str = ",".join(f"{l}+{e}" for l, e in res.get("font_pairs", [])) or "none"
            print(
                f"[{st}] {os.path.basename(p)} ({res['size_kb']} KB) | "
                f"shapes={native_shapes} (preset={c['preset_shapes']}, freeform={c['freeform_shapes']}) | "
                f"textboxes={c['textboxes']} (sub/sup={c['sub_sup_runs']}) | "
                f"connectors={c['connectors_and_arrows']} | groups={c['groups']} | "
                f"gradients={c['gradients']} | dashed={c['dashed_lines']} | images={c['images']} | "
                f"fonts={fp_str} | "
                + (f"colors={res['color_matched']}/{c['textboxes']}" if res["color_matched"] is not None
                   else "colors=not checked (no source SVG)")
            )
            for e in res["errors"]:
                print(f"  ERROR: {e}")
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
