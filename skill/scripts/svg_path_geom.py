#!/usr/bin/env python3
"""
Pure-stdlib SVG path & arc-to-cubic-Bezier parser for native DrawingML <a:custGeom> conversion.
Supports M/m, L/l, H/h, V/v, C/c, S/s, Q/q, T/t, A/a, Z/z commands.
"""
import math
import re

CMD_RE = re.compile(r"[MLHVCSQTAZmlhvcsqtaz]|[-+]?(?:[0-9]*\.[0-9]+|[0-9]+)(?:[eE][-+]?[0-9]+)?")


def arc_to_cubics(x1, y1, rx, ry, phi_deg, large_arc, sweep, x2, y2):
    """Convert SVG elliptical arc (W3C F.6.5) to a list of cubic Bezier tuples (c1x,c1y,c2x,c2y,ex,ey)."""
    if (abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6) or rx == 0 or ry == 0:
        return []
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(phi_deg % 360.0)
    c_phi, s_phi = math.cos(phi), math.sin(phi)
    dx2, dy2 = (x1 - x2) / 2.0, (y1 - y2) / 2.0
    x1p = c_phi * dx2 + s_phi * dy2
    y1p = -s_phi * dx2 + c_phi * dy2

    lam = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if lam > 1.0:
        s_lam = math.sqrt(lam)
        rx *= s_lam
        ry *= s_lam

    rx2, ry2 = rx * rx, ry * ry
    x1p2, y1p2 = x1p * x1p, y1p * y1p
    num = max(0.0, rx2 * ry2 - rx2 * y1p2 - ry2 * x1p2)
    den = rx2 * y1p2 + ry2 * x1p2
    coef = math.sqrt(num / den) if den > 1e-12 else 0.0
    if large_arc == sweep:
        coef = -coef
    cxp = coef * (rx * y1p / ry)
    cyp = coef * (-ry * x1p / rx)

    cx = c_phi * cxp - s_phi * cyp + (x1 + x2) / 2.0
    cy = s_phi * cxp + c_phi * cyp + (y1 + y2) / 2.0

    def vec_ang(ux, uy, vx, vy):
        dot = ux * vx + uy * vy
        mag = math.hypot(ux, uy) * math.hypot(vx, vy)
        val = max(-1.0, min(1.0, dot / mag)) if mag > 1e-12 else 1.0
        ang = math.acos(val)
        return -ang if (ux * vy - uy * vx) < 0 else ang

    vx1, vy1 = (x1p - cxp) / rx, (y1p - cyp) / ry
    vx2, vy2 = (-x1p - cxp) / rx, (-y1p - cyp) / ry
    t1 = vec_ang(1.0, 0.0, vx1, vy1)
    dt = vec_ang(vx1, vy1, vx2, vy2)
    if not sweep and dt > 0:
        dt -= 2.0 * math.pi
    elif sweep and dt < 0:
        dt += 2.0 * math.pi

    segs = max(1, int(math.ceil(abs(dt) / (math.pi / 2.0))))
    step = dt / segs
    alpha = (4.0 / 3.0) * math.tan(step / 4.0)

    def pt(th):
        ct, st = math.cos(th), math.sin(th)
        px, py = rx * ct, ry * st
        return (c_phi * px - s_phi * py + cx, s_phi * px + c_phi * py + cy)

    def deriv(th):
        ct, st = math.cos(th), math.sin(th)
        dx, dy = -rx * st, ry * ct
        return (c_phi * dx - s_phi * dy, s_phi * dx + c_phi * dy)

    cubics = []
    for k in range(segs):
        a0 = t1 + k * step
        a1 = a0 + step
        p0, p1 = pt(a0), pt(a1)
        d0, d1 = deriv(a0), deriv(a1)
        c1 = (p0[0] + alpha * d0[0], p0[1] + alpha * d0[1])
        c2 = (p1[0] - alpha * d1[0], p1[1] - alpha * d1[1])
        cubics.append((c1[0], c1[1], c2[0], c2[1], p1[0], p1[1]))
    return cubics


def parse_svg_path(d: str, ox: float = 0.0, oy: float = 0.0):
    """Parse SVG path 'd' into normalized absolute drawing ops:
    ('M', x, y), ('L', x, y), ('C', c1x, c1y, c2x, c2y, x, y), ('Q', cx, cy, x, y), ('Z',).
    """
    tokens = CMD_RE.findall(d or "")
    ops = []
    i = 0
    cmd = ""
    px, py = 0.0, 0.0
    sx, sy = 0.0, 0.0
    last_ctrl = None
    last_cmd = ""

    def nf():
        nonlocal i
        val = float(tokens[i])
        i += 1
        return val

    while i < len(tokens):
        if len(tokens[i]) == 1 and tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in ("Z", "z"):
                ops.append(("Z",))
                px, py = sx, sy
                last_ctrl = None
                last_cmd = cmd
                continue
        if not cmd:
            break
        try:
            if cmd in ("M", "m"):
                x, y = nf(), nf()
                if cmd == "m":
                    x += px; y += py
                px, py = x, y
                sx, sy = x, y
                ops.append(("M", px + ox, py + oy))
                cmd = "L" if cmd == "M" else "l"
                last_ctrl = None
            elif cmd in ("L", "l"):
                x, y = nf(), nf()
                if cmd == "l":
                    x += px; y += py
                px, py = x, y
                ops.append(("L", px + ox, py + oy))
                last_ctrl = None
            elif cmd in ("H", "h"):
                x = nf()
                px = x + px if cmd == "h" else x
                ops.append(("L", px + ox, py + oy))
                last_ctrl = None
            elif cmd in ("V", "v"):
                y = nf()
                py = y + py if cmd == "v" else y
                ops.append(("L", px + ox, py + oy))
                last_ctrl = None
            elif cmd in ("C", "c"):
                x1, y1, x2, y2, x, y = nf(), nf(), nf(), nf(), nf(), nf()
                if cmd == "c":
                    x1 += px; y1 += py; x2 += px; y2 += py; x += px; y += py
                ops.append(("C", x1 + ox, y1 + oy, x2 + ox, y2 + oy, x + ox, y + oy))
                last_ctrl = (x2, y2)
                px, py = x, y
            elif cmd in ("S", "s"):
                x2, y2, x, y = nf(), nf(), nf(), nf()
                if cmd == "s":
                    x2 += px; y2 += py; x += px; y += py
                if last_cmd in ("C", "c", "S", "s") and last_ctrl:
                    x1, y1 = 2 * px - last_ctrl[0], 2 * py - last_ctrl[1]
                else:
                    x1, y1 = px, py
                ops.append(("C", x1 + ox, y1 + oy, x2 + ox, y2 + oy, x + ox, y + oy))
                last_ctrl = (x2, y2)
                px, py = x, y
            elif cmd in ("Q", "q"):
                cx, cy, x, y = nf(), nf(), nf(), nf()
                if cmd == "q":
                    cx += px; cy += py; x += px; y += py
                ops.append(("Q", cx + ox, cy + oy, x + ox, y + oy))
                last_ctrl = (cx, cy)
                px, py = x, y
            elif cmd in ("T", "t"):
                x, y = nf(), nf()
                if cmd == "t":
                    x += px; y += py
                if last_cmd in ("Q", "q", "T", "t") and last_ctrl:
                    cx, cy = 2 * px - last_ctrl[0], 2 * py - last_ctrl[1]
                else:
                    cx, cy = px, py
                ops.append(("Q", cx + ox, cy + oy, x + ox, y + oy))
                last_ctrl = (cx, cy)
                px, py = x, y
            elif cmd in ("A", "a"):
                rx, ry, rot, la, sw, x, y = nf(), nf(), nf(), int(nf()), int(nf()), nf(), nf()
                if cmd == "a":
                    x += px; y += py
                for c1x, c1y, c2x, c2y, ex, ey in arc_to_cubics(px, py, rx, ry, rot, la, sw, x, y):
                    ops.append(("C", c1x + ox, c1y + oy, c2x + ox, c2y + oy, ex + ox, ey + oy))
                px, py = x, y
                last_ctrl = None
            else:
                i += 1
            last_cmd = cmd
        except (IndexError, ValueError):
            break
    return ops


def ops_bbox(ops):
    xs, ys = [], []
    for op in ops:
        k = op[0]
        if k in ("M", "L"):
            xs.append(op[1]); ys.append(op[2])
        elif k == "Q":
            xs.extend([op[1], op[3]]); ys.extend([op[2], op[4]])
        elif k == "C":
            xs.extend([op[1], op[3], op[5]]); ys.extend([op[2], op[4], op[6]])
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)
