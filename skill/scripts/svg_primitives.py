#!/usr/bin/env python3
"""
Reusable pure-stdlib SVG visual primitives for academic architecture diagrams.
All outputs are 100% native vector SVG (<polygon>, <rect>, <path> with C/Q) — zero <image>,
zero <clipPath>, and 100% natively editable in PowerPoint via svg_to_pptx.py.
"""
import math


def iso_cube(
    x: float,
    y: float,
    w: float,
    h: float,
    dx: float = 12.0,
    dy: float = -10.0,
    front_fill: str = "#DCEAF7",
    top_fill: str = "#EEF5FC",
    side_fill: str = "#B7D3EE",
    stroke: str = "#355C8A",
    stroke_width: float = 1.3,
    label: str = "",
    label_attrs: str = 'class="body" text-anchor="middle"',
    extra_front: str = "",
) -> str:
    """Draw a 3D isometric feature/tensor block (front face + top & right extruded faces).
    (x, y, w, h) is the front face; (dx, dy) is the depth vector (typically dx>0, dy<0).
    """
    top_pts = f"{x:.1f},{y:.1f} {x+dx:.1f},{y+dy:.1f} {x+w+dx:.1f},{y+dy:.1f} {x+w:.1f},{y:.1f}"
    side_pts = f"{x+w:.1f},{y:.1f} {x+w+dx:.1f},{y+dy:.1f} {x+w+dx:.1f},{y+h+dy:.1f} {x+w:.1f},{y+h:.1f}"
    parts = [
        f'<polygon points="{top_pts}" fill="{top_fill}" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"/>',
        f'<polygon points="{side_pts}" fill="{side_fill}" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"/>',
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{front_fill}" stroke="{stroke}" stroke-width="{stroke_width}" stroke-linejoin="round"/>',
    ]
    if extra_front:
        parts.append(extra_front)
    if label:
        parts.append(f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 5:.1f}" {label_attrs}>{label}</text>')
    return "\n".join(parts)


def stacked_layers(
    x: float,
    y: float,
    w: float,
    h: float,
    n: int = 3,
    dx: float = 6.0,
    dy: float = -6.0,
    fills=None,
    stroke: str = "#355C8A",
    stroke_width: float = 1.2,
    rx: float = 4.0,
    skew_y: float = 0.0,
) -> str:
    """Draw n staggered overlapping feature/channel slices from back to front.
    Optional skew_y turns each slice into a perspective parallelogram (<polygon>).
    """
    if not fills:
        fills = ["#EEF5FC", "#DCEAF7", "#C5DEF5"]
    parts = []
    for idx in range(n - 1, -1, -1):
        ox = x + idx * dx
        oy = y + idx * dy
        fl = fills[min(idx, len(fills) - 1)]
        if abs(skew_y) > 0.1:
            pts = (
                f"{ox:.1f},{oy:.1f} {ox+w:.1f},{oy+skew_y:.1f} "
                f"{ox+w:.1f},{oy+h+skew_y:.1f} {ox:.1f},{oy+h:.1f}"
            )
            parts.append(
                f'<polygon points="{pts}" fill="{fl}" stroke="{stroke}" '
                f'stroke-width="{stroke_width}" stroke-linejoin="round"/>'
            )
        else:
            parts.append(
                f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{w:.1f}" height="{h:.1f}" '
                f'rx="{rx:.1f}" fill="{fl}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
            )
    return "\n".join(parts)


def oblique_frames(
    x: float,
    y: float,
    w: float,
    h: float,
    n: int = 3,
    dx: float = 14.0,
    dy: float = 5.0,
    skew_y: float = -14.0,
    fills=None,
    stroke: str = "#355C8A",
    highlight_stroke: str = "",
    stroke_width: float = 1.3,
) -> str:
    """Draw n oblique perspective-skewed frames/slices stacked front-to-back (ideal for video/multi-temporal/sequence inputs)."""
    if not fills:
        fills = ["#F1F5F9", "#E2E8F0", "#DCEAF7"]
    parts = []
    for idx in range(n):
        ox = x + idx * dx
        oy = y + idx * dy
        fl = fills[min(idx, len(fills) - 1)]
        st = highlight_stroke if (highlight_stroke and idx == n - 1) else stroke
        sw = stroke_width + (0.5 if (highlight_stroke and idx == n - 1) else 0.0)
        pts = (
            f"{ox:.1f},{oy:.1f} {ox+w:.1f},{oy+skew_y:.1f} "
            f"{ox+w:.1f},{oy+h+skew_y:.1f} {ox:.1f},{oy+h:.1f}"
        )
        parts.append(
            f'<polygon points="{pts}" fill="{fl}" stroke="{st}" '
            f'stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        )
    return "\n".join(parts)


def zoom_wedge(
    src_x1: float,
    src_x2: float,
    src_y: float,
    box_x: float,
    box_y: float,
    box_w: float,
    box_h: float,
    neck_x1: float = None,
    neck_x2: float = None,
    fill: str = "#FBF0E3",
    r: float = 20.0,
) -> str:
    """Draw a seamless borderless pastel spotlight wedge connecting a top overview module
    directly into a rounded breakdown panel below (zero stroke, top-conference style).
    """
    nx1 = neck_x1 if neck_x1 is not None else max(box_x + r + 8.0, min(src_x1, box_x + box_w * 0.45))
    nx2 = neck_x2 if neck_x2 is not None else min(box_x + box_w - r - 8.0, max(src_x2, nx1 + 64.0))
    if nx2 <= nx1 + 12.0:
        nx1 = box_x + box_w * 0.35
        nx2 = box_x + box_w * 0.65
    x1, x2 = box_x, box_x + box_w
    y1, y2 = box_y, box_y + box_h
    d = (
        f"M {x1+r:.1f} {y1:.1f} H {nx1:.1f} L {src_x1:.1f} {src_y:.1f} "
        f"L {src_x2:.1f} {src_y:.1f} L {nx2:.1f} {y1:.1f} H {x2-r:.1f} "
        f"Q {x2:.1f} {y1:.1f} {x2:.1f} {y1+r:.1f} V {y2-r:.1f} "
        f"Q {x2:.1f} {y2:.1f} {x2-r:.1f} {y2:.1f} H {x1+r:.1f} "
        f"Q {x1:.1f} {y2:.1f} {x1:.1f} {y2-r:.1f} V {y1+r:.1f} "
        f"Q {x1:.1f} {y1:.1f} {x1+r:.1f} {y1:.1f} Z"
    )
    return f'<path d="{d}" fill="{fill}" stroke="none"/>'


def zoom_callout(
    top_x1: float,
    top_x2: float,
    top_y: float,
    bot_x1: float,
    bot_x2: float,
    bot_y: float,
    fill: str = "#355C8A",
    stroke: str = "#355C8A",
    fill_opacity: float = 0.10,
    dashed: str = "4,3",
) -> str:
    """Draw a diagonal translucent trapezoid zoom-in band linking an overview module to its breakdown panel below."""
    pts = f"{top_x1:.1f},{top_y:.1f} {top_x2:.1f},{top_y:.1f} {bot_x2:.1f},{bot_y:.1f} {bot_x1:.1f},{bot_y:.1f}"
    parts = [f'<polygon points="{pts}" fill="{fill}" fill-opacity="{fill_opacity:.2f}" stroke="none"/>']
    if stroke and stroke.lower() != "none":
        da = f' stroke-dasharray="{dashed}"' if dashed else ""
        parts.append(
            f'<line x1="{top_x1:.1f}" y1="{top_y:.1f}" x2="{bot_x1:.1f}" y2="{bot_y:.1f}" '
            f'stroke="{stroke}" stroke-width="1.1" stroke-opacity="0.55"{da}/>'
        )
        parts.append(
            f'<line x1="{top_x2:.1f}" y1="{top_y:.1f}" x2="{bot_x2:.1f}" y2="{bot_y:.1f}" '
            f'stroke="{stroke}" stroke-width="1.1" stroke-opacity="0.55"{da}/>'
        )
    return "\n".join(parts)


def trapezoid(
    x: float,
    y: float,
    w: float,
    h_left: float,
    h_right: float,
    fill: str = "#DCEAF7",
    stroke: str = "#355C8A",
    stroke_width: float = 1.4,
) -> str:
    """Draw a vertically centered trapezoid (encoder/decoder/projection stage)."""
    h_max = max(h_left, h_right)
    cy = y + h_max / 2.0
    pts = (
        f"{x:.1f},{cy - h_left/2:.1f} {x+w:.1f},{cy - h_right/2:.1f} "
        f"{x+w:.1f},{cy + h_right/2:.1f} {x:.1f},{cy + h_left/2:.1f}"
    )
    return (
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{stroke_width}" stroke-linejoin="round"/>'
    )


def curve_arrow(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = "#355C8A",
    stroke_width: float = 1.6,
    marker_end: str = "",
    marker_start: str = "",
    dashed: str = "",
    mode: str = "s_h",
    bend: float = 0.48,
    arc_offset: float = 0.0,
) -> str:
    """Draw a smooth Bezier connector (100% native editable in PPTX).
    Modes:
      - 's_h': horizontal-tangent S-curve (ideal for fork/merge between left & right stages)
      - 's_v': vertical-tangent S-curve (ideal for top-down / bottom-up branches)
      - 'arc': quadratic Bezier bowing by arc_offset perpendicular to chord (ideal for feedback/skip loops)
    """
    if mode == "s_h":
        dx = x2 - x1
        c1x, c1y = x1 + dx * bend, y1
        c2x, c2y = x2 - dx * bend, y2
        d = f"M {x1:.1f} {y1:.1f} C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {x2:.1f} {y2:.1f}"
    elif mode == "s_v":
        dy = y2 - y1
        c1x, c1y = x1, y1 + dy * bend
        c2x, c2y = x2, y2 - dy * bend
        d = f"M {x1:.1f} {y1:.1f} C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {x2:.1f} {y2:.1f}"
    else:
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        vx, vy = x2 - x1, y2 - y1
        length = math.hypot(vx, vy) or 1.0
        off = arc_offset if arc_offset != 0.0 else length * 0.18
        nx, ny = -vy / length, vx / length
        cx, cy = mx + nx * off, my + ny * off
        d = f"M {x1:.1f} {y1:.1f} Q {cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}"

    attrs = [
        f'd="{d}"',
        'fill="none"',
        f'stroke="{stroke}"',
        f'stroke-width="{stroke_width}"',
        'stroke-linecap="round"',
        'data-connector="true"',
    ]
    if dashed:
        attrs.append(f'stroke-dasharray="{dashed}"')
    if marker_start:
        attrs.append(f'marker-start="url(#{marker_start})"')
    if marker_end:
        attrs.append(f'marker-end="url(#{marker_end})"')
    return f'<path {" ".join(attrs)}/>'


def smooth_curve_path(
    points,
    stroke: str = "#355C8A",
    stroke_width: float = 1.8,
    fill: str = "none",
    dashed: str = "",
    tension: float = 0.22,
) -> str:
    """Convert a list of (x, y) data points into a smooth Catmull-Rom cubic Bezier <path>."""
    pts = list(points)
    if len(pts) < 2:
        return ""
    if len(pts) == 2:
        d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} L {pts[1][0]:.1f} {pts[1][1]:.1f}"
    else:
        cmds = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(len(pts) - 1):
            p0 = pts[max(0, i - 1)]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[min(len(pts) - 1, i + 2)]
            c1x = p1[0] + (p2[0] - p0[0]) * tension
            c1y = p1[1] + (p2[1] - p0[1]) * tension
            c2x = p2[0] - (p3[0] - p1[0]) * tension
            c2y = p2[1] - (p3[1] - p1[1]) * tension
            cmds.append(f"C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {p2[0]:.1f} {p2[1]:.1f}")
        d = " ".join(cmds)
    attrs = [f'd="{d}"', f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{stroke_width}"', 'stroke-linecap="round"']
    if dashed:
        attrs.append(f'stroke-dasharray="{dashed}"')
    return f'<path {" ".join(attrs)}/>'
