#!/usr/bin/env python3
"""
Render an editable SVG diagram to a crisp high-DPI PNG (default 2x) with full CJK support.
Primary backend: headless Chromium/Chrome (preserves Noto Sans CJK / PingFang SC / SVG filters).
Fallbacks: rsvg-convert, inkscape, cairosvg.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def parse_svg_size(svg_path: str):
    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = root.attrib.get("viewBox")
    if vb:
        parts = [float(x) for x in re.split(r"[\s,]+", vb.strip()) if x]
        if len(parts) == 4:
            return int(round(parts[2])), int(round(parts[3]))
    def num(v, default):
        if not v:
            return default
        m = re.match(r"([0-9.]+)", v.strip())
        return int(round(float(m.group(1)))) if m else default
    return num(root.attrib.get("width"), 1200), num(root.attrib.get("height"), 760)


def find_browser():
    for cand in [
        "chromium",
        "chromium-browser",
        "google-chrome",
        "google-chrome-stable",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]:
        p = shutil.which(cand) if not cand.startswith("/") else (cand if os.path.exists(cand) else None)
        if p:
            return p
    return None


def render_with_chromium(browser: str, svg_path: str, png_path: str, scale: float, bg: str):
    w, h = parse_svg_size(svg_path)
    svg_text = open(svg_path, "r", encoding="utf-8").read()
    # Strip XML declaration for inline HTML embedding
    svg_inline = re.sub(r"<\?xml[^>]*\?>", "", svg_text, count=1).strip()
    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: {w}px;
    height: {h}px;
    overflow: hidden;
    background: {bg};
  }}
  svg {{
    display: block;
    width: {w}px;
    height: {h}px;
  }}
</style>
</head>
<body>{svg_inline}</body>
</html>
"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html)
        html_path = tf.name

    try:
        # Add +160px window height headroom because headless Chromium reserves ~87px for virtual chrome
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            f"--window-size={w},{h + 160}",
            f"--force-device-scale-factor={scale}",
            f"--screenshot={os.path.abspath(png_path)}",
            f"file://{html_path}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not os.path.exists(png_path) or os.path.getsize(png_path) < 1000:
            cmd[1] = "--headless"
            res2 = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res2.returncode != 0 or not os.path.exists(png_path):
                raise RuntimeError(f"Chromium render failed: {res.stderr}\n{res2.stderr}")
        # Crop cleanly to exact (w*scale, h*scale)
        try:
            from PIL import Image
            im = Image.open(png_path)
            tw, th = int(round(w * scale)), int(round(h * scale))
            if im.size[0] >= tw and im.size[1] >= th:
                im.crop((0, 0, tw, th)).save(png_path)
        except Exception:
            pass
    finally:
        if os.path.exists(html_path):
            os.remove(html_path)
    return w, h


def render_fallback(svg_path: str, png_path: str, scale: float):
    w, h = parse_svg_size(svg_path)
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run([rsvg, "-z", str(scale), "-o", png_path, svg_path], check=True)
        return w, h, "rsvg-convert"
    ink = shutil.which("inkscape")
    if ink:
        subprocess.run([ink, svg_path, f"--export-filename={png_path}", f"--export-dpi={int(96*scale)}"], check=True)
        return w, h, "inkscape"
    raise RuntimeError("No SVG renderer found. Install Chromium/Chrome, librsvg (rsvg-convert), or Inkscape.")


def main():
    ap = argparse.ArgumentParser(description="Render SVG architecture diagram to crisp high-DPI PNG.")
    ap.add_argument("svg", help="Input SVG file path")
    ap.add_argument("png", nargs="?", help="Output PNG file path (default: same stem .png)")
    ap.add_argument("--scale", type=float, default=2.0, help="Device scale factor (default: 2.0)")
    ap.add_argument("--bg", default="#FFFFFF", help="Canvas background color (default: #FFFFFF)")
    args = ap.parse_args()

    svg_path = os.path.abspath(args.svg)
    png_path = os.path.abspath(args.png) if args.png else os.path.splitext(svg_path)[0] + ".png"
    os.makedirs(os.path.dirname(png_path), exist_ok=True)

    browser = find_browser()
    if browser:
        w, h = render_with_chromium(browser, svg_path, png_path, args.scale, args.bg)
        backend = os.path.basename(browser)
    else:
        w, h, backend = render_fallback(svg_path, png_path, args.scale)

    print(f"OK [{backend}] {svg_path} -> {png_path} ({w}x{h} @ {args.scale}x, {os.path.getsize(png_path)//1024} KB)")


if __name__ == "__main__":
    main()
