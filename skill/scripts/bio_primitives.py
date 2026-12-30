"""Editable SVG fragments for cell and chip diagrams. Coordinates are in SVG units.

Redrawn and parameterized from Amartumur et al., Nature Communications
15, 2219 (2024), Fig. 2, https://doi.org/10.1038/s41467-024-46554-8
under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
"""
import math

FONT_SANS = "'Arial','Liberation Sans',sans-serif"

# Crisp publication-grade ink (refined thin strokes, never heavy thick borders)
STROKE_DARK = "#1E2530"
STROKE_MID = "#475569"
STROKE_SOFT = "#5A6577"
STROKE_DIV = "#94A3B8"
TEXT_MAIN = "#000000"

# Biological entity colors (restrained Nature palette)
COL_NEURON_BLUE = "#799CB4"
COL_NEURON_BLUE_ST = "#445F79"
COL_NEURON_PURPLE = "#8E6BA5"
COL_NEURON_PURPLE_ST = "#624378"
COL_NEURON_ORANGE = "#E58742"
COL_NEURON_ORANGE_ST = "#B35B20"
COL_NEURON_TEAL = "#54B197"
COL_NEURON_TEAL_ST = "#33806B"
COL_MICROGLIA = "#70A393"
COL_MICROGLIA_ST = "#416E64"
COL_ASTRO_PINK = "#E584A4"
COL_ASTRO_PINK_ST = "#B55476"
COL_ABETA = "#A45260"
COL_NFT = "#93574A"
COL_PSYN = "#506C92"
COL_MATRIGEL = "#E99894"
COL_COLLAGEN = "#F2CFE0"
COL_MUSCLE = "#DE9989"
COL_MUSCLE_INNER = "#F2C6BA"
COL_VALVE = "#E3D93B"
COL_PORT_BLUE = "#378BC6"
COL_PORT_LIGHT = "#EAF0F7"
COL_YEAST = "#93BDB6"
COL_PRMT6 = "#CA7962"
COL_BDNF = "#CA7962"


# ---------------------------------------------------------------------------
# Low-level SVG Helpers
# ---------------------------------------------------------------------------
def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def text_el(
    x: float,
    y: float,
    content: str,
    size: float = 21,
    weight: str = "400",
    fill: str = TEXT_MAIN,
    anchor: str = "start",
    style_extra: str = "",
    baseline: str = "",
    italic: bool = False,
    transform: str = "",
    raw_content: bool = False,
) -> str:
    attrs = [
        f'x="{x:.1f}"',
        f'y="{y:.1f}"',
        f'font-family="{FONT_SANS}"',
        f'font-size="{size:.1f}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
        f'text-anchor="{anchor}"',
    ]
    if italic:
        attrs.append('font-style="italic"')
    if baseline:
        attrs.append(f'dominant-baseline="{baseline}"')
    if transform:
        attrs.append(f'transform="{transform}"')
    if style_extra:
        attrs.append(f'style="{style_extra}"')
    body = content if raw_content else esc(content)
    return f'<text {" ".join(attrs)}>{body}</text>'


def line_el(
    x1, y1, x2, y2,
    stroke=STROKE_DARK, sw=1.15, dash="", opacity=1.0
) -> str:
    attrs = [
        f'x1="{x1:.1f}"', f'y1="{y1:.1f}"',
        f'x2="{x2:.1f}"', f'y2="{y2:.1f}"',
        f'stroke="{stroke}"', f'stroke-width="{sw:.2f}"',
        'stroke-linecap="round"',
    ]
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if opacity < 0.999:
        attrs.append(f'stroke-opacity="{opacity:.2f}"')
    return f'<line {" ".join(attrs)}/>'


def small_arrow(x1, y1, x2, y2, color=STROKE_DARK, sw=1.25, head=5.5, dash="", double=False) -> str:
    """Draw a crisp arrow with native small triangle head(s), safe in SVG and PPTX."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return ""
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    head = min(head, L * (0.4 if double else 0.8))
    hw = head * 0.48

    bx2, by2 = x2 - ux * head, y2 - uy * head
    tri2 = f"{x2:.1f},{y2:.1f} {bx2+px*hw:.1f},{by2+py*hw:.1f} {bx2-px*hw:.1f},{by2-py*hw:.1f}"

    if double:
        bx1, by1 = x1 + ux * head, y1 + uy * head
        tri1 = f"{x1:.1f},{y1:.1f} {bx1+px*hw:.1f},{by1+py*hw:.1f} {bx1-px*hw:.1f},{by1-py*hw:.1f}"
        return "\n".join([
            line_el(bx1, by1, bx2, by2, stroke=color, sw=sw, dash=dash),
            f'<polygon points="{tri1}" fill="{color}" stroke="none"/>',
            f'<polygon points="{tri2}" fill="{color}" stroke="none"/>',
        ])
    return "\n".join([
        line_el(x1, y1, bx2, by2, stroke=color, sw=sw, dash=dash),
        f'<polygon points="{tri2}" fill="{color}" stroke="none"/>',
    ])


def smooth_path(pts, stroke=STROKE_DARK, sw=1.15, fill="none", dash="", tension=0.26, close=False) -> str:
    if len(pts) < 2:
        return ""
    cmds = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    n = len(pts)
    if n == 2:
        cmds.append(f"L {pts[1][0]:.1f} {pts[1][1]:.1f}")
    else:
        for i in range(n - 1):
            p0 = pts[max(0, i - 1)]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[min(n - 1, i + 2)]
            c1x = p1[0] + (p2[0] - p0[0]) * tension
            c1y = p1[1] + (p2[1] - p0[1]) * tension
            c2x = p2[0] - (p3[0] - p1[0]) * tension
            c2y = p2[1] - (p3[1] - p1[1]) * tension
            cmds.append(f"C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    if close:
        cmds.append("Z")
    attrs = [
        f'd="{" ".join(cmds)}"',
        f'fill="{fill}"',
        f'stroke="{stroke}"',
        f'stroke-width="{sw:.2f}"',
        'stroke-linecap="round"',
        'stroke-linejoin="round"',
    ]
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    return f'<path {" ".join(attrs)}/>'


def rot_pt(x, y, cx, cy, deg):
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca


def curly_brace_h(x1, x2, y, h=15, stroke="#7B8794", sw=1.85) -> str:
    """Horizontal top curly brace pointing up at midpoint."""
    xm = (x1 + x2) / 2.0
    r = min(15.0, (x2 - x1) * 0.08)
    y_bot = y + h
    y_mid = y + h * 0.45
    d = (
        f"M {x1:.1f} {y_bot:.1f} "
        f"Q {x1:.1f} {y_mid:.1f} {x1+r:.1f} {y_mid:.1f} "
        f"L {xm-r:.1f} {y_mid:.1f} "
        f"Q {xm:.1f} {y_mid:.1f} {xm:.1f} {y:.1f} "
        f"Q {xm:.1f} {y_mid:.1f} {xm+r:.1f} {y_mid:.1f} "
        f"L {x2-r:.1f} {y_mid:.1f} "
        f"Q {x2:.1f} {y_mid:.1f} {x2:.1f} {y_bot:.1f}"
    )
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linecap="round"/>'


def gradient_wedge(x, y, w, h, grad_id=None, high_left=True, stroke=STROKE_DARK, sw=1.15, color="#D99F91") -> str:
    """Fade from the tall end, or reuse a gradient already defined by the caller."""
    defs = ""
    if not grad_id:
        grad_id = f"wedge_{x}_{y}_{w}_{h}"
        start, end = ("0%", "100%") if high_left else ("100%", "0%")
        defs = (
            f'<defs><linearGradient id="{grad_id}" x1="{start}" x2="{end}">'
            f'<stop offset="0%" stop-color="{color}"/>'
            '<stop offset="100%" stop-color="#FFF7EF"/></linearGradient></defs>'
        )
    if high_left:
        pts = f"{x:.1f},{y:.1f} {x+w:.1f},{y+h:.1f} {x:.1f},{y+h:.1f}"
    else:
        pts = f"{x:.1f},{y+h:.1f} {x+w:.1f},{y:.1f} {x+w:.1f},{y+h:.1f}"
    return defs + f'<polygon points="{pts}" fill="url(#{grad_id})" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'


def draw_matrigel_hook(cx, cy, scale=1.0, angle=0.0, sw=1.55) -> str:
    """White curved ECM hook mark representing Matrigel."""
    pts = [(-5.0, -3.5), (0.8, -1.5), (3.8, 3.0), (-1.5, 5.2)]
    rpts = [rot_pt(cx + px * scale, cy + py * scale, cx, cy, angle) for px, py in pts]
    return smooth_path(rpts, stroke="#FFFFFF", sw=sw * scale, tension=0.32)


def draw_amyloid_plaque(cx, cy, r=7.5, tint="coral", color=None) -> str:
    """Spiky, irregular spotted orange-red amyloid plaque cluster (distinct from smooth Dopamine spheres)."""
    out = []
    core_col = "#EC8E3B" if tint == "orange" else "#E26745"
    if tint == "coral":
        core_col = "#D78670"
    edge_col = "#A45748" if tint == "coral" else "#C84B28"
    # Irregular spiky silhouette (14 alternating radii)
    pts = []
    radii_mult = [1.28, 0.72, 1.15, 0.78, 1.32, 0.68, 1.18, 0.75, 1.25, 0.70, 1.16, 0.76, 1.22, 0.74]
    for k, rm in enumerate(radii_mult):
        ang = math.radians(k * (360.0 / len(radii_mult)) + 11)
        pts.append((cx + math.cos(ang) * r * rm, cy + math.sin(ang) * r * rm))
    pts.append(pts[0])
    out.append(smooth_path(pts, stroke=edge_col, sw=0.85, fill=color or core_col, tension=0.14, close=True))
    # Short radiating spiky fibril bristles around perimeter
    for ang_deg in (18, 72, 134, 195, 252, 312):
        rad = math.radians(ang_deg)
        x1, y1 = cx + math.cos(rad) * r * 0.85, cy + math.sin(rad) * r * 0.85
        x2, y2 = cx + math.cos(rad) * r * 1.48, cy + math.sin(rad) * r * 1.48
        out.append(line_el(x1, y1, x2, y2, stroke="#B83227", sw=0.8))
    # Internal darker red-orange granular spots
    for (ox, oy, rr) in [(-0.28, -0.22, 0.24), (0.32, -0.10, 0.22), (-0.06, 0.30, 0.24), (0.18, 0.24, 0.18), (-0.32, 0.18, 0.16)]:
        out.append(f'<circle cx="{cx+ox*r:.1f}" cy="{cy+oy*r:.1f}" r="{rr*r:.1f}" fill="#B83227" fill-opacity="0.82"/>')
    return "\n".join(out)


def draw_black_star_mark(cx, cy, r=5.2) -> str:
    """Small 5-ray irregular black star/asterisk marker (seen in Panel b bottom-right)."""
    out = []
    for ang_deg in (-85, -18, 52, 128, 200):
        rad = math.radians(ang_deg)
        out.append(line_el(cx, cy, cx + math.cos(rad) * r, cy + math.sin(rad) * r, stroke="#111827", sw=1.15))
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Organic Biological Entity Primitives (100% Native Editable Vector Paths)
# ---------------------------------------------------------------------------
def _tapered_branch(start, end, width, bend, fill, tip=0):
    """A filled, curved branch with independent basal and distal widths."""
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    length = math.hypot(dx, dy)
    if not length:
        return ""

    def pt(t, offset):
        return f"{x + dx*t - dy*offset/length:.2f},{y + dy*t + dx*offset/length:.2f}"

    a, b = width / 2, tip / 2
    near, far = .69*a + .31*b, .28*a + .72*b
    d = (f"M{pt(0, a)} C{pt(.32, bend+near)} {pt(.65, -bend*.45+far)} {pt(1, b)} "
         f"L{pt(1, -b)} C{pt(.65, -bend*.45-far)} {pt(.32, bend-near)} {pt(0, -a)} Z")
    return f'<path d="{d}" fill="{fill}"/>'


def _branched_neuron(cx, cy, scale, fill, stroke, angle, axon_len, axon_curve,
                     dendrite_style, axon_pts, seed, core_dot_color):
    """Build a dendritic fan with a clear sector at the axon hillock."""
    out = []
    direction = math.radians(angle + 90)

    def offset(origin, theta, distance):
        return (origin[0] + distance * math.cos(theta), origin[1] + distance * math.sin(theta))

    center = (cx, cy)
    s = scale
    if dendrite_style == "compact":
        s *= .77
    branches = [62, 115, 162, 205, 250, 305]
    if dendrite_style == "bushy":
        branches = [54, 91, 127, 165, 202, 238, 275, 311]
    for i, degrees in enumerate(branches):
        theta = direction + math.radians(degrees + (seed + i * 3) % 7 - 3)
        sign = 1 if i % 2 else -1
        fork = offset(center, theta, (10 + (seed + 2*i) % 4) * s)
        out.append(_tapered_branch(center, fork, 4*s, sign*1.7*s, fill, 1.25*s))
        out.append(f'<circle cx="{fork[0]:.2f}" cy="{fork[1]:.2f}" r="{.74*s:.2f}" fill="{fill}"/>')
        # Keep sister tips in distinct angular sectors, with one longer continuation.
        for side, reach in ((1, 10 + i % 3), (-1, 6.7 + i % 4)):
            branch_angle = theta + sign * side * (.28 if side == 1 else .64)
            tip = offset(fork, branch_angle, reach*s)
            out.append(_tapered_branch(fork, tip, 1.55*s, sign*side*1.45*s, fill))
        if dendrite_style != "compact" and i % 2 == 0:
            twig = offset(center, theta, 7*s)
            out.append(_tapered_branch(twig, offset(twig, theta - sign*.81, 6.6*s),
                                       1.12*s, -.75*sign*s, fill))

    if axon_pts is None and axon_len > 0:
        axon_pts = [offset(offset(center, direction, t*axon_len), direction + math.pi/2,
                           curve * min(axon_curve * scale, axon_len * .12))
                    for t, curve in [(0, 0), (.24, .48), (.53, -.31), (.8, .23), (1, 0)]]
    if axon_pts and len(axon_pts) >= 2:
        # A wider hillock narrows into the gently curved axon shaft.
        out.append(_tapered_branch(center, axon_pts[1], 4.2*scale, 0, fill, 1.1*scale))
        out.append(smooth_path(axon_pts, stroke=fill, sw=1.18*scale, tension=.19))
        end = axon_pts[-1]
        tangent = math.atan2(end[1]-axon_pts[-2][1], end[0]-axon_pts[-2][0])
        for side in (-1, 1):
            joint = offset(end, tangent+side*.58, (6+side)*scale)
            out.append(_tapered_branch(end, joint, 1.32*scale, -side*scale, fill, .84*scale))
            for turn in (.15, 1.0):
                tip = offset(joint, tangent+side*turn, (7-turn)*scale)
                out.append(_tapered_branch(joint, tip, .96*scale, side*scale, fill, .46*scale))
                out.append(f'<ellipse cx="{tip[0]:.2f}" cy="{tip[1]:.2f}" '
                           f'rx="{1.25*scale:.2f}" ry="{.95*scale:.2f}" fill="{fill}"/>')

    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{4.9*s:.2f}" ry="{4.55*s:.2f}" fill="{fill}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{2.75*s:.2f}" fill="{core_dot_color or "#E4EFF5"}" '
               f'stroke="{stroke}" stroke-width="{min(.36*s, 1.3):.2f}"/>')
    if not core_dot_color:
        out.append(f'<circle cx="{cx+.42*s:.2f}" cy="{cy-.3*s:.2f}" r="{1.05*s:.2f}" fill="{stroke}"/>')
    return "\n".join(out)


def draw_neuron(
    cx, cy,
    scale=1.0,
    fill=COL_NEURON_BLUE,
    stroke=COL_NEURON_BLUE_ST,
    angle=0.0,
    axon_len=38.0,
    axon_curve=5.5,
    dendrite_style="standard",
    axon_pts=None,
    seed=0,
    core_dot_color="",
    tapered=True,
) -> str:
    """Use tapered dendrites by default. Set tapered=False for the compact Fig. 2 artwork."""
    if tapered:
        return _branched_neuron(cx, cy, scale, fill, stroke, angle, axon_len, axon_curve,
                                dendrite_style, axon_pts, seed, core_dot_color)
    out = []
    soma_r = 6.0 * scale

    if dendrite_style == "bushy":
        dend_specs = [
            (-168, 13.5, 0.16), (-132, 16.5, -0.14), (-96, 15.0, 0.12),
            (-58, 17.0, -0.15), (-22, 14.5, 0.18), (18, 13.0, -0.12), (160, 12.5, 0.14),
        ]
    elif dendrite_style == "compact":
        dend_specs = [
            (-150, 11.5, 0.15), (-102, 13.0, -0.12), (-52, 12.5, 0.16), (-12, 10.5, -0.14), (155, 10.0, 0.12),
        ]
    else:
        dend_specs = [
            (-162, 15.5, 0.18), (-118, 19.0, -0.14), (-72, 17.5, 0.15),
            (-26, 16.0, -0.18), (152, 13.0, 0.12),
        ]

    for idx, (da, base_L, bend) in enumerate(dend_specs):
        jitter = ((seed * 17 + idx * 31) % 13) - 6
        ang = math.radians(da + angle + jitter)
        L1 = base_L * scale * (0.92 + ((seed + idx) % 3) * 0.08)
        x0 = cx + math.cos(ang) * soma_r * 0.55
        y0 = cy + math.sin(ang) * soma_r * 0.55
        xm = cx + math.cos(ang + bend) * L1 * 0.55
        ym = cy + math.sin(ang + bend) * L1 * 0.55
        x2 = cx + math.cos(ang - bend * 0.5) * L1
        y2 = cy + math.sin(ang - bend * 0.5) * L1
        out.append(smooth_path([(x0, y0), (xm, ym), (x2, y2)], stroke=fill, sw=1.65 * scale))
        for side, frac in [(-0.46, 0.48), (0.42, 0.42)]:
            bL = L1 * frac
            bx = xm + math.cos(ang + side) * bL
            by = ym + math.sin(ang + side) * bL
            bm_x = (xm + bx) / 2.0 + math.cos(ang + side + 0.5) * 1.4 * scale
            bm_y = (ym + by) / 2.0 + math.sin(ang + side + 0.5) * 1.4 * scale
            out.append(smooth_path([(xm, ym), (bm_x, bm_y), (bx, by)], stroke=fill, sw=1.05 * scale))
            if dendrite_style == "bushy":
                for sub in (-0.42, 0.42):
                    sx = bx + math.cos(ang + side + sub) * bL * 0.52
                    sy = by + math.sin(ang + side + sub) * bL * 0.52
                    out.append(line_el(bx, by, sx, sy, stroke=fill, sw=0.75 * scale))

    if axon_pts is not None:
        out.append(smooth_path(axon_pts, stroke=fill, sw=1.65 * scale))
        if len(axon_pts) >= 2:
            ex, ey = axon_pts[-1]
            px, py = axon_pts[-2]
            tang = math.atan2(ey - py, ex - px)
            for da, fl in [(-0.62, 7.5), (-0.18, 9.0), (0.25, 8.5), (0.68, 7.0)]:
                tx = ex + math.cos(tang + da) * fl * scale
                ty = ey + math.sin(tang + da) * fl * scale
                out.append(smooth_path([(ex, ey), ((ex + tx) / 2, (ey + ty) / 2), (tx, ty)], stroke=fill, sw=1.05 * scale))
    elif axon_len > 0:
        ang = math.radians(90 + angle)
        nx, ny = -math.sin(ang), math.cos(ang)
        p0 = (cx, cy)
        p1 = (cx + math.cos(ang) * axon_len * 0.34 + nx * axon_curve * scale,
              cy + math.sin(ang) * axon_len * 0.34 + ny * axon_curve * scale)
        p2 = (cx + math.cos(ang) * axon_len * 0.70 - nx * axon_curve * 0.85 * scale,
              cy + math.sin(ang) * axon_len * 0.70 - ny * axon_curve * 0.85 * scale)
        p3 = (cx + math.cos(ang) * axon_len + nx * axon_curve * 0.25 * scale,
              cy + math.sin(ang) * axon_len + ny * axon_curve * 0.25 * scale)
        out.append(smooth_path([p0, p1, p2, p3], stroke=fill, sw=1.75 * scale))
        for da, fl in [(-0.65, 8.5), (-0.18, 10.5), (0.28, 9.5), (0.72, 8.0)]:
            tx = p3[0] + math.cos(ang + da) * fl * scale
            ty = p3[1] + math.sin(ang + da) * fl * scale
            out.append(line_el(p3[0], p3[1], tx, ty, stroke=fill, sw=1.0 * scale))

    radii = [1.32, 0.74, 1.24, 0.78, 1.36, 0.72, 1.18, 0.80, 1.26, 0.76]
    pts = []
    for k, rm in enumerate(radii):
        a = math.radians(k * 36 + angle + (seed * 7 % 20))
        rr = soma_r * rm
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    pts.append(pts[0])
    out.append(smooth_path(pts, stroke=stroke, sw=0.8 * scale, fill=fill, tension=0.25, close=True))
    if core_dot_color:
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{2.9*scale:.1f}" fill="{core_dot_color}" stroke="none"/>')
    else:
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{2.7*scale:.1f}" fill="#FFFFFF" fill-opacity="0.62" stroke="{stroke}" stroke-width="{0.35*scale:.2f}"/>')
        out.append(f'<circle cx="{cx+0.5*scale:.1f}" cy="{cy-0.3*scale:.1f}" r="{1.1*scale:.1f}" fill="{stroke}" fill-opacity="0.65"/>')
    return "\n".join(out)


def draw_microglia(cx, cy, scale=1.0, color=COL_MICROGLIA, stroke=COL_MICROGLIA_ST, angle=0.0, tapered=True) -> str:
    """Organic ramified green microglia with plump soma and tapering curved processes."""
    out = []
    arm_specs = [
        (0, 14.5, 0.2), (52, 12.5, -0.18), (108, 15.5, 0.16),
        (162, 13.0, -0.22), (218, 14.5, 0.18), (275, 13.5, -0.15), (322, 12.0, 0.14),
    ]
    for da, base_L, bend in arm_specs:
        ang = math.radians(da + angle)
        L = base_L * scale
        if tapered:
            joint = (cx + math.cos(ang)*L*.56, cy + math.sin(ang)*L*.56)
            out.append(_tapered_branch((cx, cy), joint, 2.7*scale, bend*L*.55, color, 1.15*scale))
            for turn, reach in ((-.63, .43), (.07, .59), (.68, .36)):
                tip = (joint[0] + math.cos(ang+turn)*L*reach, joint[1] + math.sin(ang+turn)*L*reach)
                out.append(_tapered_branch(joint, tip, 1.45*scale, turn*scale, color))
            continue
        xm = cx + math.cos(ang + bend) * L * 0.56
        ym = cy + math.sin(ang + bend) * L * 0.56
        xe = cx + math.cos(ang - bend * 0.5) * L
        ye = cy + math.sin(ang - bend * 0.5) * L
        out.append(smooth_path([(cx, cy), (xm, ym), (xe, ye)], stroke=color, sw=1.55 * scale))
        for side in (-0.50, 0.48):
            bx = xm + math.cos(ang + side) * L * 0.48
            by = ym + math.sin(ang + side) * L * 0.48
            out.append(line_el(xm, ym, bx, by, stroke=color, sw=0.95 * scale))
    out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{5.0*scale:.1f}" ry="{3.9*scale:.1f}" fill="{color}" stroke="{stroke}" stroke-width="{0.75*scale:.2f}"/>')
    out.append(f'<ellipse cx="{cx-0.4*scale:.1f}" cy="{cy:.1f}" rx="{2.1*scale:.1f}" ry="{1.6*scale:.1f}" fill="#1E5631" fill-opacity="0.72"/>')
    return "\n".join(out)


def draw_astrocyte(cx, cy, scale=1.0, color="#CF9080", stroke="#88574E", angle=0.0, tapered=True) -> str:
    """Organic star-shaped astrocyte with irregular radiating branches."""
    out = []
    specs = [(0, 16), (48, 13), (92, 17), (144, 14), (195, 16), (242, 13), (294, 15), (332, 12)]
    for da, base_L in specs:
        ang = math.radians(da + angle)
        L = base_L * scale
        if tapered:
            tip = (cx + math.cos(ang)*L, cy + math.sin(ang)*L)
            out.append(_tapered_branch((cx, cy), tip, 4.6*scale, 1.8*scale, color))
            joint = (cx + math.cos(ang)*L*.52, cy + math.sin(ang)*L*.52)
            bud = (joint[0] + math.cos(ang+.63)*L*.4, joint[1] + math.sin(ang+.63)*L*.4)
            out.append(_tapered_branch(joint, bud, 1.5*scale, .9*scale, color))
            continue
        xm = cx + math.cos(ang + 0.14) * L * 0.55
        ym = cy + math.sin(ang + 0.14) * L * 0.55
        xe = cx + math.cos(ang - 0.06) * L
        ye = cy + math.sin(ang - 0.06) * L
        out.append(smooth_path([(cx, cy), (xm, ym), (xe, ye)], stroke=color, sw=1.45 * scale))
        bx = xm + math.cos(ang + 0.46) * L * 0.42
        by = ym + math.sin(ang + 0.46) * L * 0.42
        out.append(line_el(xm, ym, bx, by, stroke=color, sw=0.9 * scale))
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{4.3*scale:.1f}" fill="{color}" stroke="{stroke}" stroke-width="{0.7*scale:.2f}"/>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{1.8*scale:.1f}" fill="#64748B"/>')
    return "\n".join(out)


def draw_amyloid_beta(cx, cy, scale=1.0, angle=0.0, color=COL_ABETA) -> str:
    """Graceful twisted red Amyloid-beta fibril wisps."""
    curves = [
        [(-9, 5), (-4, -1), (2, -1), (5, -7), (2, -11)],
        [(-6, 9), (-4, 2), (2, 1), (8, 3)],
        [(-10, 2), (-3, 1), (4, -3), (7, -9)],
    ]
    out = []
    for idx, pts in enumerate(curves):
        rpts = [rot_pt(cx + px * scale, cy + py * scale, cx, cy, angle) for px, py in pts]
        sw = (1.55 if idx == 0 else 1.2) * scale
        out.append(smooth_path(rpts, stroke=color, sw=sw, tension=0.32))
    return "\n".join(out)


def draw_nft(cx, cy, scale=1.0, angle=0.0, color=COL_NFT) -> str:
    """Crossed beaded paired-helical brownish-red neurofibrillary tangle (NFT)."""
    strands = [
        [(-9, -9), (-3, -3), (3, 3), (9, 9)],
        [(-9, 9), (-3, 3), (3, -3), (9, -9)],
        [(-1.5, -10.5), (0, 0), (1.5, 10.5)],
    ]
    out = []
    for pts in strands:
        rpts = [rot_pt(cx + px * scale, cy + py * scale, cx, cy, angle) for px, py in pts]
        out.append(smooth_path(rpts, stroke=color, sw=1.65 * scale))
        for k in range(len(rpts) - 1):
            ax, ay = rpts[k]
            bx, by = rpts[k + 1]
            for t in (0.28, 0.72):
                px = ax + (bx - ax) * t
                py = ay + (by - ay) * t
                out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{1.55*scale:.1f}" fill="#D97A63" stroke="{color}" stroke-width="{0.45*scale:.2f}"/>')
    return "\n".join(out)


def draw_psyn(cx, cy, scale=1.0, angle=0.0, color=COL_PSYN) -> str:
    """Graceful twisted cobalt-blue phosphorylated alpha-synuclein fibril."""
    curves = [
        [(-9, 5), (-4, -1), (2, -1), (5, -7), (2, -11)],
        [(-6, 9), (-4, 2), (2, 1), (8, 3)],
        [(-10, 2), (-3, 1), (4, -3), (7, -9)],
    ]
    out = []
    for idx, pts in enumerate(curves):
        rpts = [rot_pt(cx + px * scale, cy + py * scale, cx, cy, angle) for px, py in pts]
        sw = (1.55 if idx == 0 else 1.2) * scale
        out.append(smooth_path(rpts, stroke=color, sw=sw, tension=0.32))
    return "\n".join(out)


def draw_spheroid(cx, cy, r=14.0, mode="lavender", color=None) -> str:
    """Organic lobulated 3D multicellular spheroid (irregular bumpy perimeter, dark nuclear dots)."""
    out = []
    if mode == "lavender":
        pal = ["#B099BD", "#BCAAC7", "#9D89AC", "#D8CCDE", "#AC9BB9"]
        st, nuc = "#756582", "#524264"
    elif mode == "purple":
        pal = ["#7D5B91", "#9371A8", "#6C4C7E", "#A181B5", "#866399"]
        st = "#4E335E"
        nuc = "#422752"
    else:
        pal = ["#EA8546", "#64B06A", "#F19F5E", "#529D5A", "#E3743D"]
        st = "#495446"
        nuc = "#2D5E32"

    offsets = [
        (-0.62, -0.22, 0.30), (0.64, -0.18, 0.30),
        (-0.34, -0.62, 0.29), (0.36, -0.58, 0.30),
        (-0.48, 0.48, 0.30), (0.50, 0.46, 0.29),
        (0.02, -0.68, 0.28), (0.04, 0.64, 0.30),
        (-0.68, 0.16, 0.28), (0.66, 0.18, 0.28),
        (-0.36, -0.26, 0.33), (0.34, -0.26, 0.33),
        (-0.32, 0.24, 0.32), (0.32, 0.26, 0.32),
        (0.0, -0.02, 0.36), (-0.12, -0.34, 0.29), (0.14, 0.34, 0.29),
    ]
    for idx, (ox, oy, rr) in enumerate(offsets):
        x = cx + ox * r
        y = cy + oy * r
        cr = rr * r
        col = color or pal[idx % len(pal)]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cr:.1f}" fill="{col}" stroke="{st}" stroke-width="0.48"/>')
        if idx % 2 == 0:
            out.append(f'<circle cx="{x+cr*0.12:.1f}" cy="{y+cr*0.12:.1f}" r="{cr*0.28:.1f}" fill="{nuc}" fill-opacity="0.65"/>')
    return "\n".join(out)


def draw_yeast(cx, cy, scale=1.0, angle=0.0, with_psyn=False, fill=COL_YEAST, psyn_color=COL_PSYN) -> str:
    """Budding teal-green yeast cell (mother + smaller daughter bud), optionally containing intracellular p-alpha-syn."""
    tr = f' transform="rotate({angle:.1f} {cx:.1f} {cy:.1f})"' if abs(angle) > 0.1 else ""
    out = [
        f'<g{tr}>',
        f'<ellipse cx="{cx-3.6*scale:.1f}" cy="{cy:.1f}" rx="{8.8*scale:.1f}" ry="{6.8*scale:.1f}" fill="{fill}" stroke="#265C56" stroke-width="{1.0*scale:.2f}"/>',
        f'<ellipse cx="{cx+6.4*scale:.1f}" cy="{cy-0.5*scale:.1f}" rx="{5.3*scale:.1f}" ry="{4.5*scale:.1f}" fill="{fill}" stroke="#265C56" stroke-width="{1.0*scale:.2f}"/>',
        f'<ellipse cx="{cx+2.1*scale:.1f}" cy="{cy-0.2*scale:.1f}" rx="{4.7*scale:.1f}" ry="{4.3*scale:.1f}" fill="{fill}" stroke="none"/>',
    ]
    if with_psyn:
        # Intracellular blue alpha-synuclein fibril aggregate inside mother yeast cell
        out.append(draw_psyn(cx - 2.6 * scale, cy + 0.2 * scale, scale=0.48 * scale, angle=15, color=psyn_color))
    out.append('</g>')
    return "\n".join(out)


def draw_cell_trap(cx, cy, scale=1.0, fill="#B8CBDD") -> str:
    """Wide-splayed double-lobe butterfly/heart microfluidic cell trap."""
    s = scale
    left_d = (
        f"M {cx:.1f} {cy+5.2*s:.1f} "
        f"C {cx-7.5*s:.1f} {cy+4.2*s:.1f} {cx-12.5*s:.1f} {cy-1.8*s:.1f} {cx-9.2*s:.1f} {cy-6.0*s:.1f} "
        f"C {cx-6.0*s:.1f} {cy-9.2*s:.1f} {cx-0.6*s:.1f} {cy-2.2*s:.1f} {cx:.1f} {cy+5.2*s:.1f} Z"
    )
    right_d = (
        f"M {cx:.1f} {cy+5.2*s:.1f} "
        f"C {cx+7.5*s:.1f} {cy+4.2*s:.1f} {cx+12.5*s:.1f} {cy-1.8*s:.1f} {cx+9.2*s:.1f} {cy-6.0*s:.1f} "
        f"C {cx+6.0*s:.1f} {cy-9.2*s:.1f} {cx+0.6*s:.1f} {cy-2.2*s:.1f} {cx:.1f} {cy+5.2*s:.1f} Z"
    )
    return (
        f'<path d="{left_d}" fill="{fill}" stroke="{STROKE_DARK}" stroke-width="{0.9*s:.2f}"/>\n'
        f'<path d="{right_d}" fill="{fill}" stroke="{STROKE_DARK}" stroke-width="{0.9*s:.2f}"/>'
    )


def draw_muscle_fiber(pts, sw=9.0, color=COL_MUSCLE, edge="#995F55", light=COL_MUSCLE_INNER, shade="#BC796C") -> str:
    """Plump wavy striated coral-orange muscle fiber bundle with internal myofibril striations."""
    outer = smooth_path(pts, stroke=edge, sw=sw + 1.5, fill="none")
    mid = smooth_path(pts, stroke=color, sw=sw, fill="none")
    hi1 = smooth_path([(x, y - sw * 0.20) for x, y in pts], stroke=light, sw=sw * 0.20, fill="none")
    hi2 = smooth_path([(x, y + sw * 0.16) for x, y in pts], stroke=shade, sw=sw * 0.16, fill="none")
    return "\n".join([outer, mid, hi1, hi2])


def draw_endothelial_cells(x, y, count, cw, ch, horizontal=True, fill="#EAC7AB", stroke="#956955", nuc="#A06152", damaged_indices=None, abeta_color=COL_ABETA) -> str:
    """Tightly packed cobblestone endothelial cells with oval nuclei (BBB wall), optional red A-beta leakage staining."""
    damaged = set(damaged_indices or [])
    out = []
    for k in range(count):
        if horizontal:
            ex = x + k * cw
            ey = y
            rx, ry = cw * 0.48, ch * 0.46
            cx, cy = ex + cw / 2.0, ey + ch / 2.0
        else:
            ex = x
            ey = y + k * ch
            rx, ry = cw * 0.46, ch * 0.48
            cx, cy = ex + cw / 2.0, ey + ch / 2.0
        out.append(
            f'<rect x="{ex+0.35:.1f}" y="{ey+0.35:.1f}" width="{cw-0.7:.1f}" height="{ch-0.7:.1f}" '
            f'rx="{min(cw,ch)*0.44:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="0.75"/>'
        )
        nrx = rx * (0.45 if horizontal else 0.42)
        nry = ry * (0.40 if horizontal else 0.50)
        out.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{nrx:.1f}" ry="{nry:.1f}" '
            f'fill="{nuc}" stroke="none"/>'
        )
        if k in damaged:
            # Red A-beta infiltration/damage stain on left BBB endothelial cell (indices 0, 3, 4 in panel c)
            out.append(f'<ellipse cx="{cx-1.2:.1f}" cy="{cy:.1f}" rx="{cw*0.36:.1f}" ry="{ch*0.34:.1f}" fill="#D62839" fill-opacity="0.72" stroke="none"/>')
            out.append(draw_amyloid_beta(cx, cy, scale=0.32, angle=k * 35, color=abeta_color))
    return "\n".join(out)


def draw_osmotic_pump(cx, cy, scale=1.0, fill="#BADADD") -> str:
    """Translucent teal-cyan 3D water bath cylinder with submerged osmotic pump capsule."""
    s = scale
    rx, ry = 54 * s, 19 * s
    ch = 33 * s
    wall_d = (
        f"M {cx-rx:.1f} {cy-ch*0.4:.1f} "
        f"L {cx-rx:.1f} {cy+ch*0.6:.1f} "
        f"C {cx-rx:.1f} {cy+ch*0.6+ry*1.25:.1f} {cx+rx:.1f} {cy+ch*0.6+ry*1.25:.1f} {cx+rx:.1f} {cy+ch*0.6:.1f} "
        f"L {cx+rx:.1f} {cy-ch*0.4:.1f} Z"
    )
    cap_w, cap_h = 28 * s, 30 * s
    cap_x, cap_y = cx - cap_w / 2.0, cy - cap_h * 0.35
    cap_d = (
        f"M {cap_x:.1f} {cap_y+cap_h:.1f} "
        f"L {cap_x:.1f} {cap_y+cap_h*0.35:.1f} "
        f"Q {cap_x:.1f} {cap_y:.1f} {cx:.1f} {cap_y:.1f} "
        f"Q {cap_x+cap_w:.1f} {cap_y:.1f} {cap_x+cap_w:.1f} {cap_y+cap_h*0.35:.1f} "
        f"L {cap_x+cap_w:.1f} {cap_y+cap_h:.1f} Z"
    )
    out = [
        f'<path d="{wall_d}" fill="{fill}" stroke="#2E757D" stroke-width="{1.1*s:.2f}"/>',
        f'<ellipse cx="{cx:.1f}" cy="{cy-ch*0.4:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#BDECEF" fill-opacity="0.72" stroke="#2E757D" stroke-width="{1.05*s:.2f}"/>',
        f'<ellipse cx="{cx:.1f}" cy="{cy-ch*0.18:.1f}" rx="{rx*0.88:.1f}" ry="{ry*0.76:.1f}" fill="#6AC3C6" fill-opacity="0.76" stroke="#2E757D" stroke-width="{0.85*s:.2f}"/>',
        f'<ellipse cx="{cx-rx*0.26:.1f}" cy="{cy-ch*0.22:.1f}" rx="{rx*0.34:.1f}" ry="{ry*0.22:.1f}" fill="#FFFFFF" fill-opacity="0.32" stroke="none"/>',
        f'<path d="{cap_d}" fill="#E3EFF8" stroke="{STROKE_DARK}" stroke-width="{1.0*s:.2f}"/>',
        f'<line x1="{cap_x+3*s:.1f}" y1="{cap_y+cap_h*0.84:.1f}" x2="{cap_x+cap_w-3*s:.1f}" y2="{cap_y+cap_h*0.84:.1f}" stroke="#6C94B2" stroke-width="{1.0*s:.2f}"/>',
    ]
    return "\n".join(out)


def draw_pentagon(cx, cy, r, fill=COL_PRMT6, stroke="#B24A2D") -> str:
    pts = []
    for k in range(5):
        a = math.radians(-90 + k * 72)
        pts.append(f"{cx+math.cos(a)*r:.1f},{cy+math.sin(a)*r:.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>'


def draw_triangle(cx, cy, r, fill=COL_BDNF, stroke="#B24A2D") -> str:
    pts = [
        f"{cx:.1f},{cy-r:.1f}",
        f"{cx+r*0.95:.1f},{cy+r*0.75:.1f}",
        f"{cx-r*0.95:.1f},{cy+r*0.75:.1f}",
    ]
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>'


def draw_vesicle(cx, cy, r=8.2, cargo="none", cargo_count=1, fill="#B7D9CD",
                 stroke="#427B70", cargo_fill=COL_BDNF, centered=True) -> str:
    out = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="0.65"/>']
    if cargo not in ("none", "bdnf", "prmt6") or (cargo == "prmt6" and cargo_count not in (1, 2, 3)):
        raise ValueError("Expected none, bdnf or prmt6 (1–3 markers)")
    if cargo == "bdnf":
        # The triangle vertices are at y offsets -1, +0.75, +0.75 radii.
        dx, dy = (0, -0.58 / 6) if centered else (0.08, -0.04)
        out.append(draw_triangle(cx + r * dx, cy + r * dy, r * 0.58, fill=cargo_fill))
    elif cargo == "prmt6":
        if cargo_count == 1:
            out.append(draw_pentagon(cx + r * 0.15, cy + r * 0.62, r * 0.44, fill=cargo_fill))
        elif cargo_count == 2:
            for ang in (-110, 48):
                rad = math.radians(ang)
                out.append(draw_pentagon(cx + math.cos(rad) * r * 0.78, cy + math.sin(rad) * r * 0.78, r * 0.40, fill=cargo_fill))
        else:  # 3 pentagons
            for ang in (-80, 45, 165):
                rad = math.radians(ang)
                out.append(draw_pentagon(cx + math.cos(rad) * r * 0.78, cy + math.sin(rad) * r * 0.78, r * 0.40, fill=cargo_fill))
    return "\n".join(out)


def draw_hv_bolt(x, y, scale=1.0, lbl_dx=-22.0, lbl_dy=4.0) -> str:
    """Yellow optogenetic lightning bolt pointing bottom-right + legible olive italic hv."""
    s = scale
    pts = [
        (x, y), (x + 8.5*s, y - 3*s), (x + 13*s, y + 9*s), (x + 18*s, y + 7*s),
        (x + 27*s, y + 29*s), (x + 12.5*s, y + 15*s), (x + 8.5*s, y + 17*s), (x + 4*s, y + 6.5*s)
    ]
    pstr = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    bolt = f'<polygon points="{pstr}" fill="#E6E13E" stroke="{STROKE_DARK}" stroke-width="{1.0*s:.2f}" stroke-linejoin="round"/>'
    lbl = text_el(x + lbl_dx * s, y + lbl_dy * s, "hν", size=24 * s, weight="600", fill="#4D661F", italic=True)
    return bolt + "\n" + lbl


def draw_port(cx, cy, r, label="", fill=COL_PORT_LIGHT, stroke=STROKE_DARK, text_fill=TEXT_MAIN, font_size=16) -> str:
    out = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.15"/>']
    if label:
        out.append(text_el(cx, cy, label, size=font_size, fill=text_fill, anchor="middle", baseline="central"))
    return "\n".join(out)
