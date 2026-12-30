#!/usr/bin/env python3
"""
Procedural vector generator for the Neurodegenerative Disease on-Chip overview figure.
Adapted from Amartumur et al., Nature Communications 15, 2219 (2024), Fig. 2
(DOI: 10.1038/s41467-024-46554-8), CC BY 4.0. Redrawn with modifications.

Generates:
  - redraw.svg  (100% native editable vector SVG, zero raster <image>, zero <clipPath>)
  - redraw.png  (high-DPI raster export, >= 2400 px wide)
  - redraw.pptx (100% native editable PowerPoint shapes & text)
"""
import argparse
import math
import subprocess
import sys
from functools import partial
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SCRIPTS = Path(__file__).resolve().parents[2] / "skill" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import bio_primitives as bio
from bio_primitives import (
    COL_ASTRO_PINK,
    COL_ASTRO_PINK_ST,
    COL_COLLAGEN,
    COL_MATRIGEL,
    COL_NEURON_ORANGE,
    COL_NEURON_ORANGE_ST,
    COL_NEURON_PURPLE,
    COL_NEURON_PURPLE_ST,
    COL_NEURON_TEAL,
    COL_NEURON_TEAL_ST,
    COL_PORT_BLUE,
    COL_VALVE,
    STROKE_DARK,
    STROKE_DIV,
    STROKE_SOFT,
    TEXT_MAIN,
    curly_brace_h,
    draw_amyloid_plaque,
    draw_black_star_mark,
    draw_hv_bolt,
    draw_matrigel_hook,
    draw_pentagon,
    draw_port,
    draw_spheroid,
    draw_triangle,
    gradient_wedge,
    line_el,
    rot_pt,
    small_arrow,
    smooth_path,
    text_el,
)

# Pin the published example's palette and compact geometry independently
# of the defaults used for new diagrams.
COL_ABETA = "#C6283B"
COL_MICROGLIA, COL_MICROGLIA_ST = "#5AA862", "#36733D"
COL_MUSCLE = "#EE7B54"
draw_neuron = partial(bio.draw_neuron, fill="#3585D4", stroke="#1E5B9A", tapered=False)
draw_microglia = partial(bio.draw_microglia, color=COL_MICROGLIA, stroke=COL_MICROGLIA_ST, tapered=False)
draw_astrocyte = partial(bio.draw_astrocyte, color="#EB8A44", stroke="#B85F20", tapered=False)
draw_amyloid_beta = partial(bio.draw_amyloid_beta, color=COL_ABETA)
draw_nft = partial(bio.draw_nft, color="#B5523D")
draw_psyn = partial(bio.draw_psyn, color="#1670B8")
draw_yeast = partial(bio.draw_yeast, fill="#74B8B0", psyn_color="#1670B8")
draw_endothelial_cells = partial(bio.draw_endothelial_cells, fill="#F4C78D", stroke="#A66A3E",
                                 nuc="#BD5338", abeta_color=COL_ABETA)
draw_muscle_fiber = partial(bio.draw_muscle_fiber, color=COL_MUSCLE, edge="#C45836",
                            light="#F7B79D", shade="#D66441")
draw_cell_trap = partial(bio.draw_cell_trap, fill="url(#grad_trap)")
draw_osmotic_pump = partial(bio.draw_osmotic_pump, fill="url(#grad_bath)")
draw_vesicle = partial(bio.draw_vesicle, fill="url(#grad_vesicle)",
                       stroke="#2F8E6E", cargo_fill="#E56E4C", centered=False)

# ---------------------------------------------------------------------------
# Canvas & Palette Constants
# ---------------------------------------------------------------------------
W, H = 2000, 1776

# Signature 5-color palette
COL_AD = "#EFA895"       # Alzheimer's Disease coral peach
COL_PD = "#A1C4DB"       # Parkinson's Disease muted sky blue
COL_ALS_PILL = "#B099BD" # ALS lavender pill
COL_ALS_BAND = "#D8CCDE" # ALS soft lavender band end
COL_HD = "#4FAD93"       # Huntington's Disease teal green
COL_HD_BAND = "#93C8B8"  # Soft tinted HD band end (derived from #4FAD93)

# ---------------------------------------------------------------------------
# Defs (Gradients)
# ---------------------------------------------------------------------------
def build_defs() -> str:
    return f"""<defs>
  <!-- 4 main horizontal disease band gradients -->
  <linearGradient id="band_ad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="12%" stop-color="#FCF6F4"/>
    <stop offset="48%" stop-color="#F6D5CA"/>
    <stop offset="100%" stop-color="{COL_AD}"/>
  </linearGradient>
  <linearGradient id="band_pd" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="10%" stop-color="#F2F7FA"/>
    <stop offset="45%" stop-color="#C8DEEC"/>
    <stop offset="100%" stop-color="{COL_PD}"/>
  </linearGradient>
  <linearGradient id="band_als" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="14%" stop-color="#F9F6FA"/>
    <stop offset="52%" stop-color="#E7DEEB"/>
    <stop offset="100%" stop-color="{COL_ALS_BAND}"/>
  </linearGradient>
  <linearGradient id="band_hd" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="12%" stop-color="#F2F9F6"/>
    <stop offset="50%" stop-color="#C2E2D8"/>
    <stop offset="100%" stop-color="{COL_HD_BAND}"/>
  </linearGradient>

  <!-- Panel internal gradients -->
  <linearGradient id="grad_a_chan" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#EBF2FA"/>
    <stop offset="48%" stop-color="#F4F2F6"/>
    <stop offset="68%" stop-color="#F5D3CA"/>
    <stop offset="100%" stop-color="#EC9F8E"/>
  </linearGradient>
  <linearGradient id="grad_a_top_fade" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#E37762" stop-opacity="0.72"/>
    <stop offset="65%" stop-color="#EE9C8A" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="#F5E6E2" stop-opacity="0.0"/>
  </linearGradient>
  <linearGradient id="grad_a_right_in" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#DF6A55"/>
    <stop offset="100%" stop-color="#F29E8B"/>
  </linearGradient>
  <radialGradient id="grad_b_outer" cx="50%" cy="50%" r="50%">
    <stop offset="50%" stop-color="#F4A867"/>
    <stop offset="78%" stop-color="#FAD9B8"/>
    <stop offset="100%" stop-color="#FFFFFF"/>
  </radialGradient>
  <radialGradient id="grad_b_inner" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#ECF4FA"/>
    <stop offset="70%" stop-color="#F5E4D6"/>
    <stop offset="100%" stop-color="#F5B278"/>
  </radialGradient>
  <linearGradient id="grad_orange_wedge" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#EC9449"/>
    <stop offset="100%" stop-color="#FFF9F2"/>
  </linearGradient>
  <linearGradient id="grad_coral_wedge" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#E58068"/>
    <stop offset="100%" stop-color="#F5F7FA"/>
  </linearGradient>
  <linearGradient id="grad_blue_coral_wedge" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#DCE8F5"/>
    <stop offset="50%" stop-color="#F2D7CE"/>
    <stop offset="100%" stop-color="#E57A60"/>
  </linearGradient>
  <linearGradient id="grad_d_chamber" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#99D3E9"/>
    <stop offset="55%" stop-color="#D7EBF4"/>
    <stop offset="100%" stop-color="#EEF5F9"/>
  </linearGradient>
  <linearGradient id="grad_bath" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#9FE0E4"/>
    <stop offset="100%" stop-color="#5BB3B9"/>
  </linearGradient>
  <linearGradient id="grad_f_snake" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#1A5C8D"/>
    <stop offset="55%" stop-color="#71ABD4"/>
    <stop offset="100%" stop-color="#EBF3FA"/>
  </linearGradient>
  <linearGradient id="grad_i_vert" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#E78E78"/>
    <stop offset="52%" stop-color="#F2CEC5"/>
    <stop offset="100%" stop-color="#E8EEF6"/>
  </linearGradient>
  <linearGradient id="grad_j_right" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#E9EFF7"/>
    <stop offset="55%" stop-color="#F3C7BA"/>
    <stop offset="100%" stop-color="#E6856C"/>
  </linearGradient>
  <linearGradient id="grad_trap" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="100%" stop-color="#CBD5E1"/>
  </linearGradient>
  <linearGradient id="grad_l_sidebg" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#EEF1F5"/>
    <stop offset="100%" stop-color="#FFFFFF"/>
  </linearGradient>
  <radialGradient id="grad_dopamine" cx="40%" cy="38%" r="60%">
    <stop offset="0%" stop-color="#FFF2E6"/>
    <stop offset="55%" stop-color="#F4A261"/>
    <stop offset="100%" stop-color="#D96B27"/>
  </radialGradient>
  <radialGradient id="grad_soluble" cx="40%" cy="38%" r="60%">
    <stop offset="0%" stop-color="#F2FAFF"/>
    <stop offset="55%" stop-color="#8ECAE6"/>
    <stop offset="100%" stop-color="#2A7FB8"/>
  </radialGradient>
  <radialGradient id="grad_vesicle" cx="40%" cy="38%" r="60%">
    <stop offset="0%" stop-color="#E8FFF5"/>
    <stop offset="52%" stop-color="#70C9A8"/>
    <stop offset="100%" stop-color="#359E7B"/>
  </radialGradient>
  <radialGradient id="grad_pillar" cx="35%" cy="35%" r="65%">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="100%" stop-color="#CBD5E1"/>
  </radialGradient>
</defs>"""


# ---------------------------------------------------------------------------
# Band Framing & Headers
# ---------------------------------------------------------------------------
def build_headers_and_bands() -> str:
    parts = ['<g id="headers_and_bands">']
    parts.append(text_el(848, 35, "Neurodegenerative disease on-chip", size=31, weight="700", anchor="middle"))
    parts.append(curly_brace_h(68, 1628, 49, h=15))
    parts.append(text_el(1816, 35, "Main pathogenesis", size=31, weight="700", anchor="middle"))
    parts.append(curly_brace_h(1650, 1982, 49, h=15))

    bands = [
        ("band_ad_bg", 80, 368, COL_AD, "band_ad", "Alzheimer's Disease", [466, 842, 1246], 30.5),
        ("band_pd_bg", 466, 376, COL_PD, "band_pd", "Parkinson's Disease", [466, 842, 1246], 30.5),
        ("band_als_bg", 860, 380, COL_ALS_PILL, "band_als", "Amyotrophic Lateral Sclerosis", [466, 842, 1246], 26.2),
        ("band_hd_bg", 1258, 378, COL_HD, "band_hd", "Huntington's Disease", [842], 30.5),
    ]
    for gid, y, h, pill_col, grad_id, title, divs, fs_pill in bands:
        parts.append(f'<rect x="4" y="{y}" width="60" height="{h}" rx="30" fill="{pill_col}" stroke="none"/>')
        cx_t = 34.0 + fs_pill * 0.34
        cy_t = y + h / 2.0
        parts.append(
            text_el(
                cx_t, cy_t, title,
                size=fs_pill, weight="500", fill=TEXT_MAIN,
                anchor="middle",
                transform=f"rotate(-90 {cx_t:.1f} {cy_t:.1f})",
            )
        )
        parts.append(f'<rect x="70" y="{y}" width="1560" height="{h}" rx="86" fill="url(#{grad_id})" stroke="none"/>')
        for dx in divs:
            parts.append(line_el(dx, y + 24, dx, y + h - 24, stroke=STROKE_DIV, sw=1.4, dash="8 6", opacity=0.78))
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Band 1: Alzheimer's Disease (Panels a, b, c, d)
# ---------------------------------------------------------------------------
def build_panel_a() -> str:
    """3 ports (2 i, 1 o), 2 blue neurons, 6 red A-beta, 3 arrows (up-right, up-left, down), osmotic pump."""
    p = ['<g id="panel_a_ad_osmotic_gradient">']
    p.append(text_el(102, 124, "a", size=29, weight="700"))

    left_arm = "M 142 204 L 246 95 L 250 99 L 146 208 Z"
    right_arm = "M 374 204 L 274 95 L 270 99 L 370 208 Z"
    chamber_d = (
        "M 248 97 L 260 124 L 272 97 "
        "L 286 132 L 286 306 L 260 326 L 234 306 L 234 132 Z"
    )
    p.append(f'<path d="{left_arm}" fill="#EBF2F8" stroke="{STROKE_DARK}" stroke-width="1.15" stroke-linejoin="round"/>')
    p.append(f'<path d="{right_arm}" fill="url(#grad_a_right_in)" stroke="{STROKE_DARK}" stroke-width="1.15" stroke-linejoin="round"/>')
    p.append(f'<path d="{chamber_d}" fill="url(#grad_a_chan)" stroke="{STROKE_DARK}" stroke-width="1.15" stroke-linejoin="round"/>')
    p.append('<polygon points="260,124 272,100 285,132 285,270 260,270" fill="url(#grad_a_top_fade)" stroke="none"/>')

    # 2 inlets (external labels)
    p.append(draw_port(140, 208, 7.5, fill="#EBF2F8"))
    p.append(text_el(133, 191, "i", size=21, anchor="middle"))
    p.append(draw_port(376, 208, 7.5, fill="#E8806E"))
    p.append(text_el(384, 191, "i", size=21, anchor="middle"))

    # 3 flow arrows
    p.append(small_arrow(176, 190, 206, 160, sw=1.2, head=5.5))
    p.append(small_arrow(342, 190, 312, 160, sw=1.2, head=5.5))
    p.append(small_arrow(258, 138, 258, 176, sw=1.2, head=5.5))

    # 2 blue neurons
    p.append(draw_neuron(255, 218, scale=0.84, angle=-145, axon_len=28, seed=1))
    p.append(draw_neuron(270, 268, scale=0.82, angle=150, axon_len=24, seed=2))

    # Exactly 6 red A-beta fibrils matching original distribution
    for (ax, ay, sc, ang) in [
        (274, 152, 0.72, 15),   # 1. top-right beside down arrow
        (275, 184, 0.74, -25),  # 2. upper-mid right
        (276, 216, 0.68, 40),   # 3. mid right of neuron 1
        (246, 256, 0.68, -15),  # 4. lower-mid left
        (271, 298, 0.66, 30),   # 5. bottom right below neuron 2
        (253, 312, 0.62, 5),    # 6. bottom-most left near funnel
    ]:
        p.append(draw_amyloid_beta(ax, ay, scale=sc, angle=ang))

    # 1 outlet o + wavy tube + osmotic pump
    p.append(draw_port(260, 336, 8.2, label="o", fill="#F4F6F8", font_size=15))
    tube_pts = [
        (268, 336), (282, 332), (294, 340), (306, 333), (318, 341), (330, 340), (338, 352), (338, 366)
    ]
    p.append(draw_osmotic_pump(338, 381, scale=0.88))
    p.append(smooth_path(tube_pts, stroke="#5B7E96", sw=4.0, fill="none"))
    p.append(smooth_path(tube_pts, stroke="#E6F2F8", sw=2.1, fill="none"))
    p.append(smooth_path(tube_pts, stroke="#7B9EB8", sw=1.1, fill="none", dash="3 3"))
    p.append(text_el(338, 439, "Osmotic pump", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


def build_panel_b() -> str:
    """12 radial trapezoid pillars, 7 outer green microglia (verified by 3x zoom + green-cluster pixel count),
    2 inner blue neurons, 2 inner purple neurons with red soma core, 6 free red A-beta, 1 black star mark,
    20 blue soluble factor dots (9 outer + 11 inner), ZERO orange dopamine dots, 4 centripetal arrows."""
    p = ['<g id="panel_b_ad_radial_migration">']
    p.append(text_el(496, 124, "b", size=29, weight="700"))

    cx, cy = 650.0, 222.0
    r_out, r_in = 114.0, 58.0

    p.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_out:.1f}" fill="url(#grad_b_outer)" stroke="{STROKE_DARK}" stroke-width="1.25"/>')
    p.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_in+20:.1f}" fill="url(#grad_b_inner)" stroke="none"/>')

    # Exactly 12 radially diverging trapezoid pillars (at clock 12:30, 1:30, ..., 11:30 -> angles k*30 - 75 deg)
    n_pillars = 12
    base_offset = -75.0
    for k in range(n_pillars):
        ang = math.radians(k * 30.0 + base_offset)
        da_in = math.radians(7.6)
        da_out = math.radians(9.0)
        r1, r2 = 57.0, 77.0
        pts = [
            (cx + math.cos(ang - da_in) * r1, cy + math.sin(ang - da_in) * r1),
            (cx + math.cos(ang + da_in) * r1, cy + math.sin(ang + da_in) * r1),
            (cx + math.cos(ang + da_out) * r2, cy + math.sin(ang + da_out) * r2),
            (cx + math.cos(ang - da_out) * r2, cy + math.sin(ang - da_out) * r2),
        ]
        pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        p.append(f'<polygon points="{pstr}" fill="#E6EAEF" stroke="{STROKE_DARK}" stroke-width="0.95" stroke-linejoin="round"/>')

    # Inner chamber: 2 blue neurons + 2 purple neurons (with red core dot) + 6 free red A-beta + 1 black star mark
    p.append(draw_neuron(cx - 10, cy - 22, scale=0.72, angle=20, axon_len=18, dendrite_style="compact", seed=3))
    p.append(draw_neuron(cx - 1, cy + 8, scale=0.76, angle=-50, axon_len=20, dendrite_style="compact", seed=4))
    p.append(draw_neuron(
        cx - 28, cy + 12, scale=0.66, fill=COL_NEURON_PURPLE, stroke=COL_NEURON_PURPLE_ST,
        angle=-42, axon_len=28, dendrite_style="compact", seed=5, core_dot_color=COL_ABETA
    ))
    p.append(draw_neuron(
        cx + 26, cy - 10, scale=0.68, fill=COL_NEURON_PURPLE, stroke=COL_NEURON_PURPLE_ST,
        angle=0, axon_len=32, dendrite_style="compact", seed=6, core_dot_color=COL_ABETA
    ))

    # Exactly 20 blue soluble factor dots (9 outer ring + 11 inner chamber), ZERO orange dopamine dots!
    outer_soluble_angles = [
        (-97, 94), (-32, 95), (56, 98), (74, 94), (118, 96),
        (154, 100), (168, 89), (-150, 88), (-142, 102),
    ]
    for ang_deg, rad_d in outer_soluble_angles:
        rad = math.radians(ang_deg)
        sx, sy = cx + math.cos(rad) * rad_d, cy + math.sin(rad) * rad_d
        p.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="3.2" fill="url(#grad_soluble)" stroke="#1E6091" stroke-width="0.6"/>')

    inner_soluble_pts = [
        (cx + 12, cy - 42), (cx + 22, cy - 30), (cx + 12, cy - 10),
        (cx - 24, cy - 10), (cx + 24, cy + 4), (cx + 8, cy + 20),
        (cx - 4, cy + 28), (cx - 18, cy + 32), (cx - 34, cy + 26),
        (cx + 2, cy + 44), (cx + 19, cy + 26),
    ]
    for sx, sy in inner_soluble_pts:
        p.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="3.0" fill="url(#grad_soluble)" stroke="#1E6091" stroke-width="0.6"/>')

    # Exactly 6 free red A-beta fibrils inside central chamber (drawn above neurons & clear of blue dots)
    for (ax, ay, sc, ang) in [
        (cx + 4, cy - 22, 0.48, 15),
        (cx - 15, cy - 2, 0.46, -20),
        (cx - 15, cy + 16, 0.46, 30),
        (cx + 14, cy + 9, 0.48, -35),
        (cx - 24, cy + 38, 0.45, 25),
        (cx + 6, cy + 35, 0.48, -10),
    ]:
        p.append(draw_amyloid_beta(ax, ay, scale=sc, angle=ang))

    # 1 black star/asterisk mark at ~5:30 inside central chamber
    p.append(draw_black_star_mark(cx + 18, cy + 38, r=5.0))

    # Outer ring green microglia: 7 cells matching original clock positions (11:00, 12:30, 3:00, 4:30, 6:00, 7:30, 9:00)
    microglia_angles = [-120, -76, 0, 40, 90, 138, 180]
    for ang_deg in microglia_angles:
        rad = math.radians(ang_deg)
        mx = cx + math.cos(rad) * 95.5
        my = cy + math.sin(rad) * 95.5
        p.append(draw_microglia(mx, my, scale=0.82, angle=ang_deg))

    # 4 centripetal arrows centered cleanly in pillar gaps (gaps are at k*30 - 60 deg: -120, -30, +60, +150)
    for gap_deg in (-120.0, -30.0, 60.0, 150.0):
        rad = math.radians(gap_deg)
        x1, y1 = cx + math.cos(rad) * 85.0, cy + math.sin(rad) * 85.0
        x2, y2 = cx + math.cos(rad) * 57.5, cy + math.sin(rad) * 57.5
        p.append(small_arrow(x1, y1, x2, y2, sw=1.25, head=5.4))

    p.append(gradient_wedge(536, 354, 228, 22, "grad_orange_wedge", high_left=True))
    p.append(text_el(650, 405, "Gradients of Aβ,", size=21.5, anchor="middle"))
    p.append(text_el(650, 431, "chemokines, cytokines", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


def build_panel_c() -> str:
    """5-channel AD-BBB chip; magnified view: 4 columns x 9 trapezoid pillars (36 total),
    2 blue neurons, 3 spiky/spotted amyloid plaques, 2 NFTs, 5 white Matrigel hooks,
    13 free red A-beta across 5 chambers (3+3+3+2+2), 14 BBB endothelial cells (7L with 3 damaged + 7R), 3 arrows."""
    p = ['<g id="panel_c_ad_bbb_chip">']
    p.append(text_el(884, 124, "c", size=29, weight="700"))

    # Top overview chip (4 large ports i/i/o/o + 6 small central ports)
    cx = 1054.0
    p.append(f'<path d="M {cx-34} 104 L {cx-15} 118 L {cx-15} 162 L {cx-34} 176" fill="none" stroke="{STROKE_DARK}" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="M {cx-34} 104 L {cx-15} 118 L {cx-15} 162 L {cx-34} 176" fill="none" stroke="#DDE4F1" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="M {cx+34} 104 L {cx+15} 118 L {cx+15} 162 L {cx+34} 176" fill="none" stroke="{STROKE_DARK}" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="M {cx+34} 104 L {cx+15} 118 L {cx+15} 162 L {cx+34} 176" fill="none" stroke="#E8EE9E" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')

    for dx, col in [(-8, COL_MATRIGEL), (0, "#FFFFFF"), (8, COL_COLLAGEN)]:
        p.append(f'<rect x="{cx+dx-2.6:.1f}" y="108" width="5.2" height="64" rx="1.6" fill="{col}" stroke="{STROKE_DARK}" stroke-width="0.9"/>')
        p.append(f'<circle cx="{cx+dx*1.35:.1f}" cy="102" r="3.2" fill="{col}" stroke="{STROKE_DARK}" stroke-width="0.85"/>')
        p.append(f'<circle cx="{cx+dx*1.35:.1f}" cy="178" r="3.2" fill="{col}" stroke="{STROKE_DARK}" stroke-width="0.85"/>')

    p.append(draw_port(cx - 35, 102, 10.0, label="i", fill="#DCE4F2", font_size=14))
    p.append(draw_port(cx + 35, 102, 10.0, label="i", fill="#E5EC9C", font_size=14))
    p.append(draw_port(cx - 35, 178, 10.0, label="o", fill="#DCE4F2", font_size=14))
    p.append(draw_port(cx + 35, 178, 10.0, label="o", fill="#E5EC9C", font_size=14))

    zx, zy, zw, zh = cx - 20, 126, 40, 28
    p.append(f'<rect x="{zx:.1f}" y="{zy:.1f}" width="{zw:.1f}" height="{zh:.1f}" fill="none" stroke="{STROKE_DARK}" stroke-width="1.25" stroke-dasharray="4 3"/>')
    bx, by, bw, bh = 944.0, 222.0, 228.0, 126.0
    p.append(line_el(zx, zy + zh, bx, by, stroke=STROKE_DARK, sw=1.25, dash="5 3"))
    p.append(line_el(zx + zw, zy + zh, bx + bw, by, stroke=STROKE_DARK, sw=1.25, dash="5 3"))

    # 5 vertical zones: [Media 42] | P1 | [AD Matrigel 60] | P2 | [Barrier 34] | P3 | [Collagen 44] | P4 | [BBB Vascular 48]
    zw_list = [42, 60, 34, 44, 48]
    z_fills = ["#EDF4FB", COL_MATRIGEL, "#EFA585", COL_COLLAGEN, "#EFF4F9"]
    cur_x = bx
    zone_xs = []
    for w_z, fl in zip(zw_list, z_fills):
        p.append(f'<rect x="{cur_x:.1f}" y="{by:.1f}" width="{w_z:.1f}" height="{bh:.1f}" fill="{fl}" stroke="none"/>')
        zone_xs.append((cur_x, cur_x + w_z))
        cur_x += w_z
    p.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="none" stroke="{STROKE_DARK}" stroke-width="1.5"/>')

    # Zone 5 (BBB vascular chamber): 7 left endothelial cells (cells 0, 3, 4 damaged/red-stained) + 7 right endothelial cells
    bbb_l, bbb_r = zone_xs[4]
    p.append(draw_endothelial_cells(bbb_l + 4.2, by + 2, 7, 9.0, 17.4, horizontal=False, fill="#F3C892", stroke="#8A5736", nuc="#BD4A32", damaged_indices=[0, 3, 4]))
    p.append(draw_endothelial_cells(bbb_r - 10.2, by + 2, 7, 9.0, 17.4, horizontal=False, fill="#F3C892", stroke="#8A5736", nuc="#BD4A32"))
    # 2 free red A-beta inside vascular lumen
    p.append(draw_amyloid_beta(bbb_l + 24, by + 56, scale=0.46, angle=15))
    p.append(draw_amyloid_beta(bbb_l + 25, by + 92, scale=0.46, angle=-30))

    # Exactly 4 columns x 9 trapezoidal micropillars = 36 pillars (col 1 & 3 wide-left, col 2 & 4 wide-right)
    pillar_specs = [(zone_xs[0][1], True), (zone_xs[1][1], False), (zone_xs[2][1], True), (zone_xs[3][1], False)]
    for px, wide_left in pillar_specs:
        for row in range(9):
            py_top = by + 1.5 + row * 14.5
            h_p = 7.4
            if wide_left:
                pts = f"{px-3.6:.1f},{py_top:.1f} {px+3.2:.1f},{py_top+1.3:.1f} {px+3.2:.1f},{py_top+h_p-1.3:.1f} {px-3.6:.1f},{py_top+h_p:.1f}"
            else:
                pts = f"{px-3.2:.1f},{py_top+1.3:.1f} {px+3.6:.1f},{py_top:.1f} {px+3.6:.1f},{py_top+h_p:.1f} {px-3.2:.1f},{py_top+h_p-1.3:.1f}"
            p.append(f'<polygon points="{pts}" fill="#FFFFFF" stroke="{STROKE_DARK}" stroke-width="0.8"/>')

    # Zone 1 (media): 3 free red A-beta
    for (ax, ay, ang) in [(bx + 26, by + 32, 15), (bx + 28, by + 84, -30), (bx + 16, by + 108, 45)]:
        p.append(draw_amyloid_beta(ax, ay, scale=0.50, angle=ang))

    # Zone 2 (AD cell chamber, Matrigel):
    # - 2 blue neurons (with dark red core deposition)
    p.append(draw_neuron(bx + 68, by + 48, scale=0.68, angle=-118, axon_len=24, dendrite_style="compact", seed=7, core_dot_color="#A82430"))
    p.append(draw_neuron(bx + 82, by + 90, scale=0.68, angle=150, axon_len=22, dendrite_style="compact", seed=8, core_dot_color="#A82430"))
    # - 5 white Matrigel hooks (clearly visible in open spaces)
    for (hx, hy, ang) in [
        (bx + 86, by + 11, 20), (bx + 54, by + 36, -35), (bx + 90, by + 64, 75),
        (bx + 74, by + 76, 130), (bx + 53, by + 96, -15),
    ]:
        p.append(draw_matrigel_hook(hx, hy, scale=0.84, angle=ang, sw=1.45))
    # - 3 spiky/spotted orange-red amyloid plaques (distinct from smooth Dopamine spheres!)
    p.append(draw_amyloid_plaque(bx + 84, by + 26, r=6.6, tint="red"))
    p.append(draw_amyloid_plaque(bx + 60, by + 78, r=6.8, tint="orange"))
    p.append(draw_amyloid_plaque(bx + 80, by + 116, r=6.2, tint="orange"))
    # - 2 brownish-red NFTs
    p.append(draw_nft(bx + 72, by + 65, scale=0.60, angle=15))
    p.append(draw_nft(bx + 56, by + 112, scale=0.60, angle=-20))
    # - 3 free red A-beta fibrils inside AD chamber
    for (ax, ay, ang) in [(bx + 54, by + 16, 20), (bx + 90, by + 46, -25), (bx + 60, by + 94, 35)]:
        p.append(draw_amyloid_beta(ax, ay, scale=0.48, angle=ang))

    # Zone 3 (Barrier): 3 free red A-beta
    for (ax, ay, ang) in [(bx + 118, by + 18, 10), (bx + 115, by + 66, -20), (bx + 123, by + 96, 35)]:
        p.append(draw_amyloid_beta(ax, ay, scale=0.48, angle=ang))

    # Zone 4 (Collagen): 2 free red A-beta
    for (ax, ay, ang) in [(bx + 152, by + 34, -20), (bx + 154, by + 84, 40)]:
        p.append(draw_amyloid_beta(ax, ay, scale=0.48, angle=ang))

    # 3 staggered rightward diffusion arrows
    p.append(small_arrow(bx + 98, by + 36, bx + 122, by + 36, sw=1.2, head=5.0))
    p.append(small_arrow(bx + 132, by + 66, bx + 156, by + 66, sw=1.2, head=5.0))
    p.append(small_arrow(bx + 152, by + 104, bx + 176, by + 104, sw=1.2, head=5.0))

    # Bottom brackets
    y_br = by + bh + 12
    p.append(line_el(944, y_br, 1046, y_br, sw=1.35))
    p.append(line_el(944, y_br - 4, 944, y_br + 4, sw=1.35))
    p.append(line_el(1046, y_br - 4, 1046, y_br + 4, sw=1.35))
    p.append(text_el(962, y_br + 26, "AD cell chamber", size=21, anchor="middle"))

    p.append(line_el(1063, y_br - 4, 1063, y_br + 38, sw=1.35))
    p.append(text_el(1063, y_br + 60, "Barrier channel", size=21, anchor="middle"))

    p.append(line_el(1080, y_br, 1172, y_br, sw=1.35))
    p.append(line_el(1080, y_br - 4, 1080, y_br + 4, sw=1.35))
    p.append(line_el(1172, y_br - 4, 1172, y_br + 4, sw=1.35))
    p.append(text_el(1160, y_br + 26, "BBB chamber", size=21, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


def build_panel_d() -> str:
    """Top view: 3x5=15 spheroids, 4 red A-beta, 2 arrows, E-fork inlet, L outlet.
    Side view: 5 concave spheroids, 5 red A-beta, 3 arrows, osmotic pump."""
    p = ['<g id="panel_d_ad_spheroid_array">']
    p.append(text_el(1280, 124, "d", size=29, weight="700"))

    tx, ty, tw, th = 1316.0, 122.0, 232.0, 86.0
    p.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th:.1f}" rx="42" fill="#F8FAFC" stroke="{STROKE_DARK}" stroke-width="1.25"/>')
    cx0, cy0, cw0, ch0 = tx + 38, ty + 8, 150, 70
    p.append(f'<rect x="{cx0:.1f}" y="{cy0:.1f}" width="{cw0:.1f}" height="{ch0:.1f}" fill="url(#grad_d_chamber)" stroke="{STROKE_DARK}" stroke-width="0.95"/>')

    # Left E-shaped 3-branch manifold from inlet i to chamber
    p.append(line_el(tx + 24, ty + th / 2, cx0, ty + th / 2, sw=1.15))
    p.append(f'<path d="M {tx+30:.1f} {cy0+14:.1f} L {cx0:.1f} {cy0+14:.1f} M {tx+30:.1f} {cy0+14:.1f} L {tx+30:.1f} {cy0+ch0-14:.1f} L {cx0:.1f} {cy0+ch0-14:.1f}" fill="none" stroke="{STROKE_DARK}" stroke-width="1.05"/>')
    # Right inverted-L single branch from chamber upper-right to outlet o
    p.append(f'<path d="M {cx0+cw0:.1f} {cy0+16:.1f} L {tx+tw-18:.1f} {cy0+16:.1f} L {tx+tw-18:.1f} {ty+th/2-9:.1f}" fill="none" stroke="{STROKE_DARK}" stroke-width="1.05"/>')

    p.append(draw_port(tx + 18, ty + th / 2, 9.8, label="i", fill=COL_PORT_BLUE, text_fill=TEXT_MAIN, font_size=15))
    p.append(draw_port(tx + tw - 18, ty + th / 2, 9.8, label="o", fill=COL_PORT_BLUE, text_fill=TEXT_MAIN, font_size=15))

    # 3x5 = 15 microwell spheroids
    for r in range(3):
        for c in range(5):
            wx = cx0 + 18 + c * 28.5
            wy = cy0 + 13.5 + r * 21.5
            p.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="9.0" fill="#DDEFF8" stroke="#6C849A" stroke-width="0.7"/>')
            p.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="7.2" fill="#FFFFFF" fill-opacity="0.82" stroke="#9BB3C7" stroke-width="0.5"/>')
            p.append(draw_spheroid(wx, wy, r=5.4, mode="purple"))

    # 2 rightward arrows + exactly 4 red A-beta matching original top view
    p.append(small_arrow(cx0 + 46, cy0 + 24, cx0 + 82, cy0 + 24, sw=1.1, head=4.6))
    p.append(small_arrow(cx0 + 22, cy0 + 46, cx0 + 58, cy0 + 46, sw=1.1, head=4.6))
    for (ax, ay) in [
        (cx0 + 111, cy0 + 18),  # 1. row 1 col 4 lower-right rim
        (cx0 + 104, cy0 + 35),  # 2. row 2 col 4 center
        (cx0 + 62, cy0 + 52),   # 3. row 3 col 2-3 gap
        (cx0 + 91, cy0 + 52),   # 4. row 3 col 3-4 gap
    ]:
        p.append(draw_amyloid_beta(ax, ay, scale=0.48, angle=ax))

    # Side cross-section
    sx, sy, sw_s, sh_s = 1292.0, 260.0, 280.0, 42.0
    p.append(line_el(tx + 24, ty + th + 2, sx + 4, sy - 6, stroke=STROKE_DARK, sw=1.2, dash="5 4"))
    p.append(line_el(tx + tw - 24, ty + th + 2, sx + sw_s - 4, sy - 6, stroke=STROKE_DARK, sw=1.2, dash="5 4"))

    p.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw_s:.1f}" height="{sh_s:.1f}" fill="#EBF0F5" stroke="{STROKE_DARK}" stroke-width="1.15"/>')
    well_xs = [sx + 50 + k * 45 for k in range(5)]
    d_cav = f"M {sx+12:.1f} {sy-8:.1f} L {sx+22:.1f} {sy-8:.1f} L {sx+22:.1f} {sy+8:.1f} L {sx+sw_s-22:.1f} {sy+8:.1f} L {sx+sw_s-22:.1f} {sy-8:.1f} L {sx+sw_s-12:.1f} {sy-8:.1f} L {sx+sw_s-12:.1f} {sy+24:.1f}"
    for wx in reversed(well_xs):
        d_cav += f" L {wx+14:.1f} {sy+24:.1f} C {wx+14:.1f} {sy+40:.1f} {wx-14:.1f} {sy+40:.1f} {wx-14:.1f} {sy+24:.1f}"
    d_cav += f" L {sx+12:.1f} {sy+24:.1f} Z"
    p.append(f'<path d="{d_cav}" fill="url(#grad_d_chamber)" stroke="{STROKE_DARK}" stroke-width="1.05"/>')

    p.append(f'<rect x="{sx+11:.1f}" y="{sy-16:.1f}" width="12" height="12" rx="2" fill="{COL_PORT_BLUE}" stroke="{STROKE_DARK}" stroke-width="0.85"/>')
    p.append(text_el(sx + 17, sy - 10, "i", size=13, fill=TEXT_MAIN, anchor="middle", baseline="central"))
    p.append(f'<rect x="{sx+sw_s-23:.1f}" y="{sy-16:.1f}" width="12" height="12" rx="2" fill="{COL_PORT_BLUE}" stroke="{STROKE_DARK}" stroke-width="0.85"/>')
    p.append(text_el(sx + sw_s - 17, sy - 10, "o", size=13, fill=TEXT_MAIN, anchor="middle", baseline="central"))

    # 5 spheroids in wells
    for wx in well_xs:
        p.append(draw_spheroid(wx, sy + 28.5, r=8.0, mode="purple"))
    # Exactly 3 rightward arrows (above well 1, well 3, well 5)
    for w_idx in (0, 2, 4):
        wx = well_xs[w_idx]
        p.append(small_arrow(wx - 10, sy + 14.5, wx + 14, sy + 14.5, sw=1.05, head=4.4))
    # Exactly 5 red A-beta along side channel (between i..well4-5, none above well 5)
    for (ax, ay, ang) in [
        (sx + 30, sy + 17, 15),
        (well_xs[0] + 24, sy + 16, -20),
        (well_xs[1] + 16, sy + 17, 30),
        (well_xs[2] + 22, sy + 16, -15),
        (well_xs[3] + 16, sy + 17, 25),
    ]:
        p.append(draw_amyloid_beta(ax, ay, scale=0.45, angle=ang))

    # Osmotic pump positioned cleanly inside band rounded corner
    pump_cx, pump_cy = 1510.0, 362.0
    p.append(draw_osmotic_pump(pump_cx, pump_cy, scale=0.86))
    tube2 = [
        (sx + sw_s - 17, sy - 16), (sx + sw_s - 10, sy - 27), (sx + sw_s + 9, sy - 18),
        (sx + sw_s + 12, sy + 10), (sx + sw_s + 2, sy + 38), (pump_cx + 24, pump_cy - 30),
        (pump_cx, pump_cy - 24), (pump_cx, pump_cy - 14),
    ]
    p.append(smooth_path(tube2, stroke="#5B7E96", sw=4.0, fill="none"))
    p.append(smooth_path(tube2, stroke="#E6F2F8", sw=2.1, fill="none"))
    p.append(smooth_path(tube2, stroke="#7B9EB8", sw=1.1, fill="none", dash="3 3"))
    p.append(text_el(pump_cx, 428, "Osmotic pump", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


# ---------------------------------------------------------------------------
# Band 2: Parkinson's Disease (Panels e, f, g, h)
# ---------------------------------------------------------------------------
def build_panel_e() -> str:
    """6 blue ports (3 i, 3 o), 10 pneumatic valves, 3 horizontal microchannels, 2 blue neurons, 7 p-alpha-syn, 3 arrows."""
    p = ['<g id="panel_e_pd_asyn_spreading">']
    p.append(text_el(102, 514, "e", size=29, weight="700"))

    chan_lines = [
        (160, 494, 196, 494), (196, 494, 196, 594), (160, 594, 196, 594),
        (160, 544, 356, 544),
        (264, 544, 264, 596), (264, 596, 228, 596),
        (288, 544, 288, 596), (288, 596, 324, 596),
    ]
    for x1, y1, x2, y2 in chan_lines:
        p.append(line_el(x1, y1, x2, y2, stroke=STROKE_DARK, sw=5.6))
        p.append(line_el(x1, y1, x2, y2, stroke="#B8C7D6", sw=3.1))

    # Exactly 10 pneumatic valves (drawn across channel as yellow crossbars protruding on both sides)
    def draw_valve_v(vx, vy, h=14.0):
        p.append(f'<rect x="{vx-2.4:.1f}" y="{vy-h/2:.1f}" width="4.8" height="{h:.1f}" fill="{COL_VALVE}" stroke="{STROKE_DARK}" stroke-width="0.7"/>')

    def draw_valve_h(vx, vy, w=14.0):
        p.append(f'<rect x="{vx-w/2:.1f}" y="{vy-2.4:.1f}" width="{w:.1f}" height="4.8" fill="{COL_VALVE}" stroke="{STROKE_DARK}" stroke-width="0.7"/>')

    # Left 3-inlet junction: 3 valves
    draw_valve_v(183, 544, 14)   # 1. mid inlet branch
    draw_valve_h(196, 534, 14)   # 2. upper vertical branch
    draw_valve_h(196, 554, 14)   # 3. lower vertical branch
    # Central twin-chamber region: 7 valves
    draw_valve_v(276, 544, 13)   # 4. main channel between chambers
    draw_valve_v(302, 544, 13)   # 5. main channel right of right chamber
    draw_valve_h(264, 552, 11)   # 6. top of left oval
    draw_valve_h(288, 552, 11)   # 7. top of right oval
    draw_valve_v(276, 566, 13)   # 8. bridge between two ovals
    draw_valve_h(264, 581, 11)   # 9. bottom of left oval
    draw_valve_h(288, 581, 11)   # 10. bottom of right oval

    p.append(f'<ellipse cx="264" cy="566" rx="7.5" ry="11.5" fill="#EDF3F9" stroke="{STROKE_DARK}" stroke-width="1.1"/>')
    p.append(f'<ellipse cx="288" cy="566" rx="7.5" ry="11.5" fill="#EDF3F9" stroke="{STROKE_DARK}" stroke-width="1.1"/>')
    for gy in (562, 566, 570):
        p.append(line_el(271.5, gy, 280.5, gy, sw=0.9))

    for (px, py, lb) in [(158, 494, "i"), (158, 544, "i"), (158, 594, "i"), (356, 544, "o"), (228, 596, "o"), (324, 596, "o")]:
        p.append(draw_port(px, py, 11.5, label=lb, fill=COL_PORT_BLUE, text_fill=TEXT_MAIN, font_size=15))

    p.append(f'<rect x="252" y="549" width="48" height="34" fill="none" stroke="{STROKE_DARK}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    p.append(line_el(252, 583, 152, 696, stroke=STROKE_DARK, sw=1.2, dash="5 4"))
    p.append(line_el(300, 583, 388, 696, stroke=STROKE_DARK, sw=1.2, dash="5 4"))

    # Bottom magnified twin-chamber alpha-syn spreading unit
    p.append(f'<rect x="152" y="696" width="90" height="120" rx="10" fill="#EDF4FA" stroke="{STROKE_DARK}" stroke-width="1.45"/>')
    p.append(f'<rect x="298" y="696" width="90" height="120" rx="10" fill="#EDF4FA" stroke="{STROKE_DARK}" stroke-width="1.45"/>')
    for my in (732, 750, 768):
        p.append(f'<rect x="240" y="{my}" width="60" height="10" fill="#EDF4FA" stroke="none"/>')
        p.append(line_el(242, my, 298, my, sw=1.1))
        p.append(line_el(242, my + 10, 298, my + 10, sw=1.1))

    # 2 organic multipolar blue neurons
    p.append(draw_neuron(184, 744, scale=1.10, angle=-10, axon_len=48, seed=11))
    p.append(draw_neuron(344, 738, scale=1.10, angle=14, axon_len=50, seed=12))

    # 3 staggered rightward arrows in the 3 microchannels
    p.append(small_arrow(248, 737, 278, 737, sw=1.1, head=4.8))
    p.append(small_arrow(256, 755, 286, 755, sw=1.1, head=4.8))
    p.append(small_arrow(238, 773, 270, 773, sw=1.1, head=4.8))

    # Exactly 7 blue p-alpha-syn fibrils (2 left chamber, 3 in/exiting grooves, 2 right chamber)
    for (px, py, sc) in [
        (206, 768, 0.58),  # 1. left chamber mid-low
        (212, 798, 0.62),  # 2. left chamber bottom
        (303, 735, 0.44),  # 3. groove 1 right exit
        (292, 755, 0.42),  # 4. groove 2 right end
        (281, 773, 0.42),  # 5. groove 3 mid-right
        (322, 774, 0.58),  # 6. right chamber lower-left
        (366, 776, 0.56),  # 7. right chamber lower-right
    ]:
        p.append(draw_psyn(px, py, scale=sc, angle=px))

    p.append("</g>")
    return "\n".join(p)


def build_panel_f() -> str:
    """5 ports (3 blue i, 1 white Cell inlet, 1 orange outlet), 6-stage tree (4..9 rows), 10 capture chambers,
    9-peak/9-trough serpentine Galactose gradient (1 arrow),
    6 staggered cell traps (3 occupied by yeast: top-left & bottom-left yeast WITH intracellular blue p-a-syn,
    bottom-center yeast empty; 3 traps empty), 2 free p-a-syn fibrils."""
    p = ['<g id="panel_f_pd_yeast_gradient">']
    p.append(text_el(496, 514, "f", size=29, weight="700"))

    # 6-stage gradient tree (4 -> 5 -> 6 -> 7 -> 8 -> 9 rows)
    stage_cols = ["#124E78", "#186497", "#217AB3", "#3690C8", "#5EAAD8", "#9EC8E5"]
    cy = 580.0
    for idx, col in enumerate(stage_cols):
        sx = 630.0 + idx * 17.0
        n_rows = 4 + idx
        sh = 34.0 + idx * 10.0
        top_y = cy - sh / 2.0
        p.append(f'<rect x="{sx:.1f}" y="{top_y:.1f}" width="14.5" height="{sh:.1f}" rx="1.5" fill="{col}" stroke="{STROKE_DARK}" stroke-width="0.85"/>')
        for r in range(1, n_rows):
            ry = top_y + r * (sh / n_rows)
            p.append(line_el(sx, ry, sx + 14.5, ry, stroke=STROKE_DARK, sw=0.55))

    # Thin vertical manifold strip between stage 6 and 10 capture chambers
    p.append(f'<rect x="734" y="{cy-47:.1f}" width="4.5" height="94" fill="#D5DEE8" stroke="{STROKE_DARK}" stroke-width="0.7"/>')

    # Exactly 10 parallel white capture chambers + converging orange triangular outlet manifold
    p.append(f'<polygon points="770,{cy-40:.1f} 800,{cy:.1f} 770,{cy+40:.1f}" fill="#F6DFC3" fill-opacity="0.7" stroke="none"/>')
    for k in range(10):
        ry = cy - 44.0 + k * 9.0
        p.append(f'<rect x="740" y="{ry:.1f}" width="29" height="7.4" rx="1.4" fill="#EDF4FA" stroke="{STROKE_DARK}" stroke-width="0.75"/>')
        p.append(line_el(769, ry + 3.7, 798, cy, stroke=STROKE_DARK, sw=0.65))
    p.append(line_el(798, cy, 811, cy, sw=1.1))
    p.append(draw_port(815, cy, 8.5, fill="#F5DFC2"))

    # Left inlet manifolds + oval cell-filter chamber
    p.append(smooth_path([(608, 548), (620, 560), (630, 566)], sw=1.1))
    p.append(smooth_path([(584, 576), (609, 576), (630, 578)], sw=1.1))
    p.append(f'<ellipse cx="603" cy="576" rx="7.0" ry="3.8" fill="#EDF4FA" stroke="{STROKE_DARK}" stroke-width="0.9"/>')
    p.append(smooth_path([(584, 608), (608, 594), (630, 588)], sw=1.1))
    p.append(smooth_path([(608, 622), (621, 602), (630, 594)], sw=1.1))

    p.append(line_el(608, 538, 608, 502, sw=1.15))
    p.append(text_el(608, 495, "Pump", size=21.5, anchor="middle"))
    p.append(line_el(579, 582, 536, 610, sw=1.15))
    p.append(text_el(536, 636, "Cell inlet", size=21.5, anchor="middle"))

    p.append(draw_port(608, 548, 8.2, label="i", fill="#195E91", text_fill="#FFFFFF", font_size=13))
    p.append(draw_port(584, 576, 8.5, fill="#F4F7FA"))
    p.append(draw_port(584, 608, 8.2, label="i", fill="#195E91", text_fill="#FFFFFF", font_size=13))
    p.append(draw_port(608, 622, 8.2, label="i", fill="#195E91", text_fill="#FFFFFF", font_size=13))

    # Bottom left zoom: Galactose gradient serpentine (9 peaks + 9 troughs = 18 turns, 1 rightward arrow)
    gx, gy, gw, gh = 512.0, 702.0, 120.0, 74.0
    p.append(line_el(686, 614, gx, gy, sw=1.05, dash="4 3"))
    p.append(line_el(704, 618, gx + gw, gy, sw=1.05, dash="4 3"))
    p.append(f'<rect x="{gx:.1f}" y="{gy:.1f}" width="{gw:.1f}" height="{gh:.1f}" fill="#F4F8FC" stroke="{STROKE_DARK}" stroke-width="1.05"/>')

    # Left dark vertical feed bar & right pale vertical exit bar
    p.append(line_el(gx + 5, gy + 10, gx + 5, gy + 54, stroke="#1A5C8D", sw=3.2))
    p.append(line_el(gx + gw - 5, gy + 10, gx + gw - 5, gy + 54, stroke="#B7D4E8", sw=1.8))
    spts = [(gx + 5, gy + 32)]
    n_cycles = 9
    dx_c = (gw - 14) / n_cycles
    for k in range(n_cycles):
        x0 = gx + 7 + k * dx_c
        xm = x0 + dx_c * 0.5
        x1 = x0 + dx_c
        spts.extend([(x0, gy + 11), (x0 + dx_c * 0.25, gy + 8), (xm, gy + 11),
                     (xm, gy + 49), (xm + dx_c * 0.25, gy + 52), (x1, gy + 49)])
    spts.append((gx + gw - 5, gy + 32))
    p.append(smooth_path(spts, stroke="url(#grad_f_snake)", sw=2.1, tension=0.14))
    p.append(small_arrow(gx + 34, gy + 64, gx + 84, gy + 64, sw=1.2, head=5.0))
    p.append(text_el(gx + gw / 2, gy + gh + 25, "Galactose", size=21.5, anchor="middle"))
    p.append(text_el(gx + gw / 2, gy + gh + 48, "gradient", size=21.5, anchor="middle"))

    # Bottom right zoom: EXACTLY 6 staggered cell traps (3 occupied by yeast, 3 empty)
    # Upper 2 yeasts (top-left, bottom-left) contain intracellular blue alpha-synuclein!
    tx, ty, tw, th = 708.0, 696.0, 102.0, 102.0
    p.append(line_el(742, 628, tx, ty, sw=1.05, dash="4 3"))
    p.append(line_el(768, 628, tx + tw, ty, sw=1.05, dash="4 3"))
    p.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th:.1f}" fill="#EDF4FA" stroke="{STROKE_DARK}" stroke-width="1.05"/>')

    # 4-row staggered array: (cx, cy, has_yeast, yeast_has_psyn, yeast_scale)
    traps = [
        (tx + 25, ty + 23, True,  True,  0.88),  # 1. top-left (yeast + blue a-syn inside)
        (tx + 77, ty + 23, False, False, 0.0),   # 2. top-right (empty)
        (tx + 51, ty + 47, False, False, 0.0),   # 3. center (empty)
        (tx + 25, ty + 68, True,  True,  0.88),  # 4. lower-left (yeast + blue a-syn inside)
        (tx + 77, ty + 68, False, False, 0.0),   # 5. lower-right (empty)
        (tx + 51, ty + 88, True,  False, 0.78),  # 6. bottom-center (yeast WITHOUT blue a-syn)
    ]
    for (cx_t, cy_t, has_y, has_a, ysc) in traps:
        p.append(draw_cell_trap(cx_t, cy_t, scale=1.10))
        if has_y:
            p.append(draw_yeast(cx_t, cy_t - 4.5, scale=ysc, with_psyn=has_a))

    # Exactly 2 free blue p-alpha-syn fibrils (top-center & mid-right)
    p.append(draw_psyn(tx + 51, ty + 18, scale=0.48, angle=10))
    p.append(draw_psyn(tx + 76, ty + 46, scale=0.48, angle=-25))

    p.append("</g>")
    return "\n".join(p)


def build_panel_g() -> str:
    """3 ports (i, empty, o), Matrigel zoom with 2 blue LRRK2- neurons + 7 white Matrigel hooks, 0 arrows."""
    p = ['<g id="panel_g_pd_lrrk2_neurons">']
    p.append(text_el(884, 514, "g", size=29, weight="700"))

    p.append(f'<rect x="944" y="544" width="12" height="164" fill="#E8EFF7" stroke="{STROKE_DARK}" stroke-width="1.15"/>')
    mat_d = (
        "M 956 566 L 962 566 L 962 686 L 990 714 L 990 760 L 966 786 "
        "L 958 780 L 981 756 L 981 718 L 956 692 Z"
    )
    p.append(f'<path d="{mat_d}" fill="{COL_MATRIGEL}" stroke="{STROKE_DARK}" stroke-width="1.15" stroke-linejoin="round"/>')
    p.append(line_el(956, 570, 956, 688, stroke="#FFFFFF", sw=1.1, dash="2 3"))
    p.append(draw_port(950, 524, 21, label="i", fill="#E8EFF7", font_size=21))
    p.append(draw_port(950, 726, 21, fill="#E8EFF7"))
    p.append(draw_port(950, 792, 21, label="o", fill="#E6837F", font_size=21))

    p.append(f'<rect x="938" y="612" width="28" height="34" fill="none" stroke="{STROKE_DARK}" stroke-width="1.15" stroke-dasharray="3 3"/>')
    mx, my, mw, mh = 1012.0, 558.0, 164.0, 128.0
    p.append(line_el(966, 612, mx, my, sw=1.15, dash="4 3"))
    p.append(line_el(966, 646, mx, my + mh, sw=1.15, dash="4 3"))

    p.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="48" height="{mh:.1f}" fill="#EBF1F8" stroke="none"/>')
    p.append(f'<rect x="{mx+48:.1f}" y="{my:.1f}" width="10" height="{mh:.1f}" fill="#C7CED6" stroke="none"/>')
    p.append(f'<rect x="{mx+58:.1f}" y="{my:.1f}" width="{mw-58:.1f}" height="{mh:.1f}" fill="{COL_MATRIGEL}" stroke="none"/>')
    p.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="{mw:.1f}" height="{mh:.1f}" fill="none" stroke="{STROKE_DARK}" stroke-width="1.25"/>')
    p.append(line_el(mx + 48, my, mx + 48, my + mh, sw=0.95))
    p.append(line_el(mx + 58, my, mx + 58, my + mh, sw=0.95))

    # Exactly 7 white Matrigel hooks matching original distribution
    for (wx, wy, ang) in [
        (mx + 96, my + 16, -20),
        (mx + 122, my + 24, 15),
        (mx + 144, my + 26, 45),
        (mx + 148, my + 58, -35),
        (mx + 144, my + 106, 40),
        (mx + 70, my + 106, 120),
        (mx + 94, my + 114, -15),
    ]:
        p.append(draw_matrigel_hook(wx, wy, scale=1.0, angle=ang, sw=1.6))

    p.append(draw_neuron(mx + 90, my + 48, scale=0.96, angle=25, axon_len=34, seed=14))
    p.append(draw_neuron(mx + 120, my + 86, scale=0.98, angle=-145, axon_len=32, seed=15))

    p.append(line_el(mx + 120, my + 88, mx + 120, my + mh + 26, sw=1.25))
    p.append(f'<circle cx="{mx+120:.1f}" cy="{my+mh+26:.1f}" r="2.8" fill="{STROKE_DARK}"/>')
    p.append(text_el(mx + 114, my + mh + 50, "LRRK2- neurons", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


def build_panel_h() -> str:
    """X-chip (4 ports); BBB cross-section:
    Brain channel: 2 green microglia, 2 orange astrocytes, 1 blue neuron, 3 pink pericytes,
                   4 blue soluble factors, 3 orange dopamine, 5 blue p-alpha-syn.
    Porous membrane: EXACTLY 3 downward black arrows.
    Vascular channel: 12 top + 12 bottom endothelial cells (24 total), 3 blue p-alpha-syn."""
    p = ['<g id="panel_h_pd_bbb_disruption">']
    p.append(text_el(1280, 514, "h", size=29, weight="700"))

    cx, cy = 1398.0, 540.0
    upper_d = f"M {cx-60} {cy-24} L {cx-32} {cy-3} L {cx+32} {cy-3} L {cx+60} {cy-24}"
    lower_d = f"M {cx-60} {cy+24} L {cx-32} {cy+3} L {cx+32} {cy+3} L {cx+60} {cy+24}"
    p.append(f'<path d="{upper_d}" fill="none" stroke="{STROKE_DARK}" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="{upper_d}" fill="none" stroke="#DEE7F0" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="{lower_d}" fill="none" stroke="{STROKE_DARK}" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="{lower_d}" fill="none" stroke="#F1C9D6" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round"/>')

    p.append(draw_port(cx - 62, cy - 24, 11.5, label="i", fill="#E4ECF4", font_size=15))
    p.append(draw_port(cx + 62, cy - 24, 11.5, label="o", fill="#E4ECF4", font_size=15))
    p.append(draw_port(cx - 62, cy + 24, 11.5, label="i", fill="#F1B6C7", font_size=15))
    p.append(draw_port(cx + 62, cy + 24, 11.5, label="o", fill="#F1B6C7", font_size=15))

    p.append(f'<rect x="{cx-16:.1f}" y="{cy-14:.1f}" width="32" height="28" fill="none" stroke="{STROKE_DARK}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    bx, by, bw, bh = 1276.0, 658.0, 238.0, 144.0
    p.append(line_el(cx - 16, cy + 14, bx, by, sw=1.2, dash="5 4"))
    p.append(line_el(cx + 16, cy + 14, bx + bw, by, sw=1.2, dash="5 4"))

    p.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="64" fill="#EBF3FA" stroke="{STROKE_DARK}" stroke-width="1.15"/>')
    p.append(f'<rect x="{bx:.1f}" y="{by+64:.1f}" width="{bw:.1f}" height="12" fill="#C4C9CE" stroke="{STROKE_DARK}" stroke-width="1.05"/>')
    for k in range(15):
        px_m = bx + 10 + k * 15.4
        p.append(line_el(px_m, by + 64.5, px_m, by + 75.5, stroke="#F8FAFC", sw=1.6))
    p.append(f'<rect x="{bx:.1f}" y="{by+76:.1f}" width="{bw:.1f}" height="68" fill="#F5F0AA" stroke="{STROKE_DARK}" stroke-width="1.15"/>')

    # Brain channel cells: 2 microglia, 2 astrocytes, 1 neuron, 3 pink pericytes
    p.append(draw_microglia(bx + 28, by + 30, scale=0.82, angle=15))
    p.append(draw_astrocyte(bx + 76, by + 34, scale=0.86, angle=10))
    p.append(draw_microglia(bx + 120, by + 30, scale=0.80, angle=-20))
    p.append(draw_astrocyte(bx + 166, by + 26, scale=0.86, angle=35))
    p.append(draw_neuron(bx + 212, by + 28, scale=0.76, angle=160, axon_len=20, dendrite_style="compact", seed=17))

    for px_p in (bx + 54, bx + 124, bx + 194):
        d_peri = (
            f"M {px_p-22:.1f} {by+63.5:.1f} "
            f"Q {px_p-10:.1f} {by+52:.1f} {px_p:.1f} {by+51:.1f} "
            f"Q {px_p+10:.1f} {by+52:.1f} {px_p+22:.1f} {by+63.5:.1f} Z"
        )
        p.append(f'<path d="{d_peri}" fill="{COL_ASTRO_PINK}" stroke="{COL_ASTRO_PINK_ST}" stroke-width="0.75"/>')
        p.append(f'<ellipse cx="{px_p:.1f}" cy="{by+58.5:.1f}" rx="5.5" ry="2.8" fill="#7D4C6E"/>')

    # Exactly 4 blue soluble factor dots inside brain channel
    for (sx, sy) in [
        (bx + 46, by + 13),   # 1. top-left
        (bx + 94, by + 35),   # 2. mid-left right of astrocyte 1
        (bx + 144, by + 32),  # 3. center-right
        (bx + 194, by + 44),  # 4. lower-right above pericyte 3
    ]:
        p.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="3.4" fill="url(#grad_soluble)" stroke="#1E6091" stroke-width="0.6"/>')

    # Exactly 3 orange dopamine dots inside brain channel
    for (dx, dy) in [
        (bx + 76, by + 15),   # 1. above astrocyte 1
        (bx + 96, by + 47),   # 2. lower mid-left
        (bx + 178, by + 42),  # 3. lower mid-right
    ]:
        p.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="3.4" fill="url(#grad_dopamine)" stroke="#C65D21" stroke-width="0.5"/>')

    # Exactly 5 blue p-alpha-syn fibrils inside brain channel
    for (ax, ay, ang) in [
        (bx + 48, by + 27, 15),
        (bx + 42, by + 51, -20),
        (bx + 102, by + 21, 30),
        (bx + 122, by + 11, -15),
        (bx + 186, by + 12, 25),
    ]:
        p.append(draw_psyn(ax, ay, scale=0.42, angle=ang))

    # EXACTLY 3 downward black arrows passing through porous membrane (left, mid-right, far-right)
    for ax in (bx + 22, bx + 152, bx + 222):
        p.append(small_arrow(ax, by + 50, ax, by + 77, sw=1.3, head=5.0))

    # Vascular channel: 12 top + 12 bottom endothelial cells + 3 blue p-alpha-syn
    p.append(draw_endothelial_cells(bx + 1, by + 77, 12, 19.6, 10.5, horizontal=True))
    p.append(draw_endothelial_cells(bx + 1, by + 132.5, 12, 19.6, 10.5, horizontal=True))
    for (vx, vy) in [(bx + 42, by + 109), (bx + 116, by + 107), (bx + 190, by + 105)]:
        p.append(draw_psyn(vx, vy, scale=0.48, angle=vx))

    rx = bx + bw + 9
    p.append(line_el(rx, by + 1, rx, by + 63, sw=1.35))
    p.append(line_el(rx - 4, by + 1, rx + 4, by + 1, sw=1.35))
    p.append(line_el(rx - 4, by + 63, rx + 4, by + 63, sw=1.35))
    p.append(text_el(rx + 10, by + 27, "Brain", size=21))
    p.append(text_el(rx + 10, by + 51, "channel", size=21))

    p.append(line_el(rx, by + 76, rx, by + 143, sw=1.35))
    p.append(line_el(rx - 4, by + 76, rx + 4, by + 76, sw=1.35))
    p.append(line_el(rx - 4, by + 143, rx + 4, by + 143, sw=1.35))
    p.append(text_el(rx + 10, by + 107, "Vascular", size=21))
    p.append(text_el(rx + 10, by + 131, "channel", size=21))

    p.append("</g>")
    return "\n".join(p)


# ---------------------------------------------------------------------------
# Band 3: Amyotrophic Lateral Sclerosis (Panels i, j, k, l)
# ---------------------------------------------------------------------------
def build_panel_i() -> str:
    """3-tier continuous open-comb chip: 7 white pillars forming 8 open vertical microgrooves top & bottom;
    4 top green cells (4 long axons through grooves 1, 4, 6, 8);
    3 bottom purple cells (3 wavy upward axons through grooves 1, 4, 7 branching near 'contact');
    left-high coral Glutamine gradient wedge."""
    p = ['<g id="panel_i_als_metabolic_contact">']
    p.append(text_el(102, 906, "i", size=29, weight="700"))

    x0, y0, cw = 166.0, 916.0, 184.0
    # 8 open vertical microgrooves (width 8.5) separated by 7 white pillars (width 11.5), inset 16px on left/right
    # Total span: 8*8.5 + 7*11.5 = 68 + 80.5 = 148.5 -> left margin = 17.75
    gx_list = [x0 + 18.0 + k * 20.0 for k in range(8)]  # 8 open channels, width 8.5 each

    p.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cw:.1f}" height="212" fill="url(#grad_i_vert)" stroke="none"/>')
    p.append(f'<rect x="{x0-1:.1f}" y="{y0+38:.1f}" width="{cw+2:.1f}" height="34" fill="#FBF8FC" stroke="none"/>')
    p.append(f'<rect x="{x0-1:.1f}" y="{y0+140:.1f}" width="{cw+2:.1f}" height="34" fill="#FBF8FC" stroke="none"/>')
    for gx in gx_list:
        p.append(f'<rect x="{gx:.1f}" y="{y0+36:.1f}" width="8.5" height="38" fill="#ECAC9A" stroke="none"/>')
        p.append(f'<rect x="{gx:.1f}" y="{y0+138:.1f}" width="8.5" height="38" fill="#EDEAF3" stroke="none"/>')

    def draw_comb_edges(y_top_ch, y_bot_ch):
        p.append(line_el(x0, y_top_ch, gx_list[0], y_top_ch, sw=1.15))
        p.append(line_el(x0, y_bot_ch, gx_list[0], y_bot_ch, sw=1.15))
        for idx, gx in enumerate(gx_list):
            p.append(line_el(gx, y_top_ch, gx, y_bot_ch, sw=1.0))
            p.append(line_el(gx + 8.5, y_top_ch, gx + 8.5, y_bot_ch, sw=1.0))
            if idx < len(gx_list) - 1:
                nx = gx_list[idx + 1]
                p.append(line_el(gx + 8.5, y_top_ch, nx, y_top_ch, sw=1.0))
                p.append(line_el(gx + 8.5, y_bot_ch, nx, y_bot_ch, sw=1.0))
        p.append(line_el(gx_list[-1] + 8.5, y_top_ch, x0 + cw, y_top_ch, sw=1.15))
        p.append(line_el(gx_list[-1] + 8.5, y_bot_ch, x0 + cw, y_bot_ch, sw=1.15))

    p.append(line_el(x0, y0, x0 + cw, y0, sw=1.15))
    p.append(line_el(x0, y0, x0, y0 + 38, sw=1.15))
    p.append(line_el(x0 + cw, y0, x0 + cw, y0 + 38, sw=1.15))
    draw_comb_edges(y0 + 38, y0 + 72)

    p.append(line_el(x0, y0 + 72, x0, y0 + 140, sw=1.15))
    p.append(line_el(x0 + cw, y0 + 72, x0 + cw, y0 + 140, sw=1.15))
    draw_comb_edges(y0 + 140, y0 + 174)

    p.append(line_el(x0, y0 + 174, x0, y0 + 212, sw=1.15))
    p.append(line_el(x0 + cw, y0 + 174, x0 + cw, y0 + 212, sw=1.15))
    p.append(line_el(x0, y0 + 212, x0 + cw, y0 + 212, sw=1.15))

    # 4 top green cells projecting down through grooves #1, #4, #6, #8 (outer 2 longer, mid 2 stop above 'Metabolic')
    green_specs = [
        (x0 + 32, gx_list[0] + 4.2, y0 + 106),
        (x0 + 78, gx_list[3] + 4.2, y0 + 82),
        (x0 + 122, gx_list[5] + 4.2, y0 + 82),
        (x0 + 158, gx_list[7] + 4.2, y0 + 106),
    ]
    for idx, (nx, gx, y_end) in enumerate(green_specs):
        p.append(draw_neuron(
            nx, y0 + 19, scale=0.64, fill=COL_MICROGLIA, stroke=COL_MICROGLIA_ST,
            angle=0, dendrite_style="compact", seed=20 + idx,
            axon_pts=[(nx, y0 + 22), (gx, y0 + 45), (gx + (1.2 if idx % 2 == 0 else -1.2), y_end)]
        ))

    # 3 bottom purple cells with 3 wavy upward axons through grooves #1, #4, #7 branching near 'contact'
    purple_specs = [
        (x0 + 44, gx_list[0] + 4.2, y0 + 122),
        (x0 + 96, gx_list[3] + 4.2, y0 + 132),
        (x0 + 144, gx_list[6] + 4.2, y0 + 124),
    ]
    for idx, (nx, gx, y_end) in enumerate(purple_specs):
        p.append(draw_neuron(
            nx, y0 + 196, scale=0.66, fill=COL_NEURON_PURPLE, stroke=COL_NEURON_PURPLE_ST,
            angle=180, dendrite_style="compact", seed=25 + idx,
            axon_pts=[(nx, y0 + 192), (gx, y0 + 166), (gx + (-1.5 if idx == 1 else 1.5), y_end)]
        ))

    p.append(text_el(x0 + cw / 2, y0 + 102, "Metabolic", size=21.5, anchor="middle"))
    p.append(text_el(x0 + cw / 2, y0 + 127, "contact", size=21.5, anchor="middle"))

    p.append(gradient_wedge(x0 + 8, y0 + 244, 182, 20, "grad_coral_wedge", high_left=True))
    p.append(text_el(x0 + cw / 2 + 2, y0 + 294, "Glutamine gradient", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


def build_panel_j() -> str:
    """4-reservoir H-chip; magnified view: 4 horizontal grey barrier walls (3 microgrooves),
    2 purple motor neurons crossing groove #1 & groove #3 (groove #2 empty) onto 1 vertical muscle fiber (2 NMJs)."""
    p = ['<g id="panel_j_als_nmj_gradients">']
    p.append(text_el(496, 906, "j", size=29, weight="700"))

    cx, cy = 588.0, 1020.0
    p.append(f'<path d="M {cx-44} {cy-50} L {cx-10} {cy-18} L {cx-10} {cy+18} L {cx-44} {cy+50}" fill="none" stroke="{STROKE_DARK}" stroke-width="11.5" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="M {cx-44} {cy-50} L {cx-10} {cy-18} L {cx-10} {cy+18} L {cx-44} {cy+50}" fill="none" stroke="#E8EFF7" stroke-width="8.8" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="M {cx+44} {cy-50} L {cx+10} {cy-18} L {cx+10} {cy+18} L {cx+44} {cy+50}" fill="none" stroke="{STROKE_DARK}" stroke-width="11.5" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<path d="M {cx+44} {cy-50} L {cx+10} {cy-18} L {cx+10} {cy+18} L {cx+44} {cy+50}" fill="none" stroke="url(#grad_j_right)" stroke-width="8.8" stroke-linecap="round" stroke-linejoin="round"/>')

    for gy in range(int(cy - 18), int(cy + 20), 3):
        p.append(line_el(cx - 10, gy, cx + 10, gy, stroke=STROKE_DARK, sw=0.85))

    p.append(f'<circle cx="{cx-46:.1f}" cy="{cy-54:.1f}" r="28" fill="#E8EFF7" stroke="{STROKE_DARK}" stroke-width="1.2"/>')
    p.append(f'<circle cx="{cx-46:.1f}" cy="{cy+54:.1f}" r="28" fill="#E8EFF7" stroke="{STROKE_DARK}" stroke-width="1.2"/>')
    p.append(f'<circle cx="{cx+46:.1f}" cy="{cy-54:.1f}" r="28" fill="url(#grad_j_right)" stroke="{STROKE_DARK}" stroke-width="1.2"/>')
    p.append(f'<circle cx="{cx+46:.1f}" cy="{cy+54:.1f}" r="28" fill="url(#grad_j_right)" stroke="{STROKE_DARK}" stroke-width="1.2"/>')

    p.append(f'<rect x="{cx-16:.1f}" y="{cy-22:.1f}" width="32" height="44" fill="none" stroke="{STROKE_DARK}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    mx, my, mw, mh = 694.0, 962.0, 122.0, 114.0
    p.append(line_el(cx + 16, cy - 22, mx, my, sw=1.2, dash="4 3"))
    p.append(line_el(cx + 16, cy + 22, mx, my + mh, sw=1.2, dash="4 3"))

    p.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="88" height="{mh:.1f}" fill="#EBF1F8" stroke="none"/>')
    p.append(f'<rect x="{mx+88:.1f}" y="{my:.1f}" width="34" height="{mh:.1f}" fill="{COL_COLLAGEN}" stroke="none"/>')
    p.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="{mw:.1f}" height="{mh:.1f}" fill="none" stroke="{STROKE_DARK}" stroke-width="1.3"/>')

    # Exactly 4 horizontal grey barrier walls forming 3 microgrooves
    wall_ys = [my + 12, my + 37, my + 62, my + 87]
    for wy in wall_ys:
        p.append(f'<rect x="{mx+32:.1f}" y="{wy:.1f}" width="52" height="11" fill="#DDE2EB" stroke="#8592A6" stroke-width="0.75"/>')

    # 1 vertical wavy striated muscle fiber in pink Collagen zone
    mpts = [(mx + 100, my + 8), (mx + 104, my + 34), (mx + 97, my + 64), (mx + 103, my + 90), (mx + 99, my + 107)]
    p.append(draw_muscle_fiber(mpts, sw=7.8))
    for (nx_m, ny_m) in [(mx + 102, my + 24), (mx + 100, my + 58), (mx + 102, my + 88)]:
        p.append(f'<ellipse cx="{nx_m:.1f}" cy="{ny_m:.1f}" rx="1.6" ry="3.2" fill="#8C331C" fill-opacity="0.65"/>')

    # 2 purple motor neurons: upper crosses groove #1 (y=my+30), groove #2 empty, lower crosses groove #3 (y=my+80)
    p.append(draw_neuron(
        mx + 16, my + 44, scale=0.76, fill=COL_NEURON_PURPLE, stroke=COL_NEURON_PURPLE_ST,
        angle=170, dendrite_style="compact", seed=31,
        axon_pts=[(mx + 16, my + 44), (mx + 34, my + 30), (mx + 62, my + 30), (mx + 86, my + 30), (mx + 98, my + 27)]
    ))
    p.append(draw_neuron(
        mx + 16, my + 82, scale=0.76, fill=COL_NEURON_PURPLE, stroke=COL_NEURON_PURPLE_ST,
        angle=-170, dendrite_style="compact", seed=32,
        axon_pts=[(mx + 16, my + 82), (mx + 36, my + 80), (mx + 64, my + 80), (mx + 86, my + 80), (mx + 98, my + 77)]
    ))
    for ty in (my + 27, my + 77):
        p.append(smooth_path([(mx + 94, ty), (mx + 101, ty - 7), (mx + 106, ty - 10)], stroke=COL_NEURON_PURPLE_ST, sw=1.15))
        p.append(smooth_path([(mx + 94, ty), (mx + 102, ty + 6), (mx + 107, ty + 9)], stroke=COL_NEURON_PURPLE_ST, sw=1.15))

    p.append(gradient_wedge(496, 1134, 178, 24, "grad_blue_coral_wedge", high_left=False))
    p.append(text_el(502, 1188, "Chemotactic &", size=21.5))
    p.append(text_el(502, 1213, "volumetric gradients", size=21.5))

    p.append("</g>")
    return "\n".join(p)


def build_panel_k() -> str:
    """10 upper + 10 lower grey microgrooves (7 upper axons in #1,2,3,5,7,9,10; 7 lower axons in #1,2,5,6,7,9,10);
    6 green-orange spheroids (3 top, 3 bottom); middle pink chamber with 2 white pillars & 8 muscle fiber segments;
    hv + lightning bolt cleanly above border; Open chamber callout lines with terminal black dots."""
    p = ['<g id="panel_k_als_optogenetic_nmj">']
    p.append(text_el(876, 906, "k", size=29, weight="700"))

    x0, cw = 910.0, 200.0
    # 10 grey vertical microgrooves (top & bottom aligned)
    gx_list = [x0 + 34 + k * 14.0 for k in range(10)]
    for gx in gx_list:
        p.append(f'<rect x="{gx:.1f}" y="990" width="6.5" height="36" fill="#A6ADB8" stroke="{STROKE_DARK}" stroke-width="0.7"/>')
        p.append(f'<rect x="{gx:.1f}" y="1086" width="6.5" height="36" fill="#A6ADB8" stroke="{STROKE_DARK}" stroke-width="0.7"/>')

    p.append(f'<rect x="{x0:.1f}" y="936" width="{cw:.1f}" height="54" fill="#EAF1F8" stroke="{STROKE_DARK}" stroke-width="1.25"/>')
    p.append(f'<rect x="{x0:.1f}" y="1026" width="{cw:.1f}" height="60" fill="{COL_COLLAGEN}" stroke="{STROKE_DARK}" stroke-width="1.25"/>')
    p.append(f'<rect x="{x0:.1f}" y="1122" width="{cw:.1f}" height="54" fill="#EAF1F8" stroke="{STROKE_DARK}" stroke-width="1.25"/>')

    # Middle pink chamber: 8 distinct wavy orange-red muscle fiber segments (2 top, 3 mid along pillars, 3 bottom) + 2 white pillars
    p1x, p2x, py_m = x0 + 56, x0 + 152, 1056
    # Upper row (2 segments)
    p.append(draw_muscle_fiber([(x0 + 24, 1041), (x0 + 62, 1035), (x0 + 104, 1042)], sw=6.8))
    p.append(draw_muscle_fiber([(x0 + 114, 1038), (x0 + 148, 1042), (x0 + 182, 1037)], sw=6.6))
    # Mid row along 2 white pillars (3 segments)
    p.append(draw_muscle_fiber([(x0 + 14, 1057), (x0 + 32, 1054), (p1x - 6, 1056)], sw=7.0))
    p.append(draw_muscle_fiber([(p1x + 6, 1055), (x0 + 88, 1050), (x0 + 118, 1056)], sw=7.2))
    p.append(draw_muscle_fiber([(x0 + 104, 1059), (x0 + 128, 1055), (p2x - 6, 1057)], sw=7.0))
    # Bottom row (3 segments)
    p.append(draw_muscle_fiber([(x0 + 22, 1074), (x0 + 48, 1069), (x0 + 74, 1074)], sw=6.8))
    p.append(draw_muscle_fiber([(x0 + 80, 1075), (x0 + 108, 1069), (x0 + 136, 1075)], sw=7.0))
    p.append(draw_muscle_fiber([(x0 + 144, 1074), (x0 + 164, 1070), (x0 + 186, 1074)], sw=6.6))

    # 2 white anchor pillars
    p.append(f'<circle cx="{p1x:.1f}" cy="{py_m:.1f}" r="5.0" fill="url(#grad_pillar)" stroke="{STROKE_DARK}" stroke-width="1.05"/>')
    p.append(f'<circle cx="{p2x:.1f}" cy="{py_m:.1f}" r="5.0" fill="url(#grad_pillar)" stroke="{STROKE_DARK}" stroke-width="1.05"/>')

    # Upper 7 orange axons through grooves #1,2,3,5,7,9,10 (0-based: 0,1,2,4,6,8,9)
    top_spheroids = [x0 + 54, x0 + 108, x0 + 162]
    upper_ax_map = [(0, 0), (1, 0), (2, 0), (4, 1), (6, 1), (8, 2), (9, 2)]
    for g_idx, s_idx in upper_ax_map:
        gx = gx_list[g_idx] + 3.25
        sx = top_spheroids[s_idx]
        p.append(smooth_path([(sx + (gx - sx) * 0.45, 974), (gx, 1006), (gx + 1.0, 1039)], stroke="#D97236", sw=1.3))
    for sx in top_spheroids:
        p.append(draw_spheroid(sx, 963, r=17.0, mode="green_orange"))

    # Lower 7 orange axons through grooves #1,2,5,6,7,9,10 (0-based: 0,1,4,5,6,8,9)
    bot_spheroids = [x0 + 52, x0 + 108, x0 + 162]
    lower_ax_map = [(0, 0), (1, 0), (4, 1), (5, 1), (6, 1), (8, 2), (9, 2)]
    for g_idx, s_idx in lower_ax_map:
        gx = gx_list[g_idx] + 3.25
        sx = bot_spheroids[s_idx]
        p.append(smooth_path([(sx + (gx - sx) * 0.45, 1138), (gx, 1106), (gx - 1.0, 1074)], stroke="#D97236", sw=1.3))
    for sx in bot_spheroids:
        p.append(draw_spheroid(sx, 1149, r=17.0, mode="green_orange"))

    # Crisp hv + lightning bolt cleanly clear of k, bolt teeth, and top border y=936
    p.append(draw_hv_bolt(x0 + 32, 915, scale=0.96, lbl_dx=-36.0, lbl_dy=11.0))

    # Open chamber callout lines with crisp terminal black dots matching original
    p.append(line_el(x0 + cw - 12, 968, x0 + cw + 38, 1056, sw=1.25))
    p.append(line_el(x0 + cw - 12, 1144, x0 + cw + 38, 1056, sw=1.25))
    p.append(f'<circle cx="{x0+cw-12:.1f}" cy="968" r="2.6" fill="{TEXT_MAIN}"/>')
    p.append(f'<circle cx="{x0+cw-12:.1f}" cy="1144" r="2.6" fill="{TEXT_MAIN}"/>')
    p.append(text_el(x0 + cw + 86, 1052, "Open", size=21.5, anchor="middle"))
    p.append(text_el(x0 + cw + 86, 1077, "chamber", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


def build_panel_l() -> str:
    """Dual pink medium reservoirs with horizontal connecting necks to central coral gel chambers;
    2 white D-pillars between left & right central chambers, 3 white D-pillars between right central chamber & right reservoir;
    3 white Matrigel hooks inside gel injection channels (1 left, 2 right); purple spheroid + 5 axons + 2 white pillars + fusiform muscle;
    O2 left arrow + subscript; side view: inverted-U grey housing on thick black base, 2 inward-deflected cantilever pillars
    with flat inverted-T end caps, dashed vertical undeflected reference silhouettes with caps, fusiform orange muscle, 0 arrows."""
    p = ['<g id="panel_l_als_pillar_displacement">']
    p.append(text_el(1280, 906, "l", size=29, weight="700"))

    cx, cy = 1446.0, 1004.0

    # Left & right pink circular medium reservoirs + distinct horizontal connecting necks
    p.append(f'<circle cx="{cx-76:.1f}" cy="{cy:.1f}" r="41" fill="{COL_COLLAGEN}" stroke="{STROKE_DARK}" stroke-width="1.15"/>')
    p.append(f'<circle cx="{cx+76:.1f}" cy="{cy:.1f}" r="41" fill="{COL_COLLAGEN}" stroke="{STROKE_DARK}" stroke-width="1.15"/>')

    # Horizontal connecting neck from left reservoir (3 o'clock) into left central gel chamber
    p.append(f'<rect x="{cx-46:.1f}" y="{cy-16:.1f}" width="22" height="32" fill="{COL_COLLAGEN}" stroke="none"/>')
    p.append(line_el(cx - 42, cy - 16, cx - 26, cy - 16, sw=1.1))
    p.append(line_el(cx - 42, cy + 16, cx - 26, cy + 16, sw=1.1))

    # Horizontal connecting neck from right reservoir (9 o'clock) into right central gel chamber
    p.append(f'<rect x="{cx+26:.1f}" y="{cy-18:.1f}" width="22" height="36" fill="{COL_COLLAGEN}" stroke="none"/>')
    p.append(line_el(cx + 28, cy - 18, cx + 44, cy - 18, sw=1.1))
    p.append(line_el(cx + 28, cy + 18, cx + 44, cy + 18, sw=1.1))

    # Wide 700 um horizontal connecting bridge between left & right central coral chambers
    p.append(f'<rect x="{cx-10:.1f}" y="{cy-14:.1f}" width="20" height="30" fill="{COL_MATRIGEL}" stroke="{STROKE_DARK}" stroke-width="1.05"/>')

    # Left gel injection channel (equal width straight down into central left chamber)
    p.append(f'<rect x="{cx-28:.1f}" y="{cy-46:.1f}" width="20" height="62" rx="4" fill="{COL_MATRIGEL}" stroke="{STROKE_DARK}" stroke-width="1.1"/>')
    p.append(draw_port(cx - 18, cy - 52, 14.0, label="i", fill=COL_MATRIGEL, font_size=17))
    # Remove interior seam between left gel chamber & horizontal bridge
    p.append(f'<rect x="{cx-12:.1f}" y="{cy-13:.1f}" width="8" height="28" fill="{COL_MATRIGEL}" stroke="none"/>')

    # Right gel injection channel (upper port i + vertical tube + short narrow neck entering central right capsule chamber)
    p.append(f'<rect x="{cx+11:.1f}" y="{cy-82:.1f}" width="16" height="44" rx="4" fill="{COL_MATRIGEL}" stroke="{STROKE_DARK}" stroke-width="1.1"/>')
    p.append(draw_port(cx + 19, cy - 84, 14.0, label="i", fill=COL_MATRIGEL, font_size=17))
    # Short narrow neck from right gel channel into central right chamber
    p.append(f'<rect x="{cx+16.5:.1f}" y="{cy-39:.1f}" width="5" height="12" fill="{COL_MATRIGEL}" stroke="{STROKE_DARK}" stroke-width="0.95"/>')
    # Central right rounded-capsule muscle chamber
    p.append(f'<rect x="{cx+7:.1f}" y="{cy-28:.1f}" width="24" height="66" rx="9" fill="{COL_MATRIGEL}" stroke="{STROKE_DARK}" stroke-width="1.1"/>')

    # 2 white D-shaped trapping pillars on LEFT edge of right central chamber (separating bridge into 3 gaps)
    for dy_p in (-7.5, 9.5):
        d_pil = f"M {cx+7:.1f} {cy+dy_p-4.5:.1f} Q {cx+12.5:.1f} {cy+dy_p:.1f} {cx+7:.1f} {cy+dy_p+4.5:.1f} Z"
        p.append(f'<path d="{d_pil}" fill="#FFFFFF" stroke="{STROKE_DARK}" stroke-width="0.85"/>')

    # 3 white D-shaped trapping pillars on RIGHT edge of right central chamber (separating right reservoir neck into 4 gaps)
    for dy_p in (-11.0, 2.0, 15.0):
        d_pil = f"M {cx+31:.1f} {cy+dy_p-4.2:.1f} Q {cx+25.8:.1f} {cy+dy_p:.1f} {cx+31:.1f} {cy+dy_p+4.2:.1f} Z"
        p.append(f'<path d="{d_pil}" fill="#FFFFFF" stroke="{STROKE_DARK}" stroke-width="0.85"/>')

    # Exactly 3 white Matrigel hooks inside gel injection channels (1 left channel, 2 right channel)
    p.append(draw_matrigel_hook(cx - 21, cy - 30, scale=0.82, angle=25, sw=1.5))   # left channel upper neck
    p.append(draw_matrigel_hook(cx + 12, cy - 82, scale=0.72, angle=-35, sw=1.4))  # right port i inner-left
    p.append(draw_matrigel_hook(cx + 19, cy - 52, scale=0.82, angle=15, sw=1.5))   # right channel lower-mid

    # Left central chamber: purple motor neuron spheroid + 5 wavy axons crossing 700 um bridge through D-pillar gaps
    p.append(draw_spheroid(cx - 18, cy + 2, r=10.5, mode="purple"))
    for dy in (-7, -3.5, 0, 3.5, 7):
        p.append(smooth_path([(cx - 9, cy + 2), (cx, cy + dy * 0.65), (cx + 15, cy + dy * 1.35)], stroke="#6E4B84", sw=1.1))

    # Right central chamber: fusiform vertical orange-red muscle strip anchored around 2 white pillars
    m_strip = (
        f"M {cx+19-5.5:.1f} {cy-15:.1f} C {cx+19-5.5:.1f} {cy-21:.1f} {cx+19+5.5:.1f} {cy-21:.1f} {cx+19+5.5:.1f} {cy-15:.1f} "
        f"C {cx+19+7.2:.1f} {cy+2:.1f} {cx+19+7.2:.1f} {cy+8:.1f} {cx+19+5.5:.1f} {cy+19:.1f} "
        f"C {cx+19+5.5:.1f} {cy+25:.1f} {cx+19-5.5:.1f} {cy+25:.1f} {cx+19-5.5:.1f} {cy+19:.1f} "
        f"C {cx+19-7.2:.1f} {cy+8:.1f} {cx+19-7.2:.1f} {cy+2:.1f} {cx+19-5.5:.1f} {cy-15:.1f} Z"
    )
    p.append(f'<path d="{m_strip}" fill="{COL_MUSCLE}" stroke="#B85334" stroke-width="0.9"/>')
    p.append(f'<circle cx="{cx+19:.1f}" cy="{cy-15:.1f}" r="3.8" fill="url(#grad_pillar)" stroke="{STROKE_DARK}" stroke-width="0.9"/>')
    p.append(f'<circle cx="{cx+19:.1f}" cy="{cy+20:.1f}" r="3.8" fill="url(#grad_pillar)" stroke="{STROKE_DARK}" stroke-width="0.9"/>')

    # Optogenetic hv + lightning bolt cleanly in open space
    p.append(draw_hv_bolt(cx - 56, cy - 64, scale=0.84, lbl_dx=-36.0, lbl_dy=-2.0))

    # Bottom narrow L-shaped O2 channel + left arrow + O2
    p.append(f'<path d="M {cx+19} {cy+38} L {cx+19} {cy+55} L {cx+39} {cy+55}" fill="none" stroke="{STROKE_DARK}" stroke-width="4.2" stroke-linejoin="round"/>')
    p.append(f'<path d="M {cx+19} {cy+38} L {cx+19} {cy+55} L {cx+39} {cy+55}" fill="none" stroke="#F4C7C3" stroke-width="2.2" stroke-linejoin="round"/>')
    p.append(small_arrow(cx + 42, cy + 67, cx + 26, cy + 67, sw=1.1, head=4.4))
    p.append(text_el(cx + 48, cy + 73, 'O<tspan baseline-shift="sub" font-size="70%">2</tspan>', size=20.5, italic=True, raw_content=True))

    # Top labels & pointer dots matching original
    p.append(text_el(cx - 2, 896, "Gel injection ports", size=21.5, anchor="middle"))
    p.append(line_el(cx - 12, 904, cx - 22, cy - 60, sw=1.15))
    p.append(f'<circle cx="{cx-22:.1f}" cy="{cy-60:.1f}" r="2.2" fill="{TEXT_MAIN}"/>')
    p.append(line_el(cx + 4, 904, cx + 15, cy - 90, sw=1.15))
    p.append(f'<circle cx="{cx+15:.1f}" cy="{cy-90:.1f}" r="2.2" fill="{TEXT_MAIN}"/>')

    p.append(line_el(cx - 8, cy - 20, cx + 6, cy - 20, sw=1.0))
    p.append(line_el(cx - 1, cy - 20, cx + 48, cy - 46, sw=1.1))
    p.append(f'<circle cx="{cx+48:.1f}" cy="{cy-46:.1f}" r="2.2" fill="{TEXT_MAIN}"/>')
    p.append(text_el(cx + 54, cy - 44, "700 μm", size=20.5))

    p.append(line_el(cx - 84, cy + 28, cx - 102, cy + 74, sw=1.15))
    p.append(f'<circle cx="{cx-102:.1f}" cy="{cy+74:.1f}" r="2.2" fill="{TEXT_MAIN}"/>')
    p.append(text_el(cx - 106, cy + 96, "Medium", size=21.5, anchor="middle"))
    p.append(text_el(cx - 106, cy + 121, "reservoir", size=21.5, anchor="middle"))

    # Bottom magnified side view: faithfully matches 3x original (inverted-U grey housing on thick black base,
    # 2 hanging inward-bent pillars with flat inverted-T end caps, dashed undeflected silhouettes with caps, fusiform muscle, 0 arrows)
    px, py, pw, ph = 1394.0, 1102.0, 146.0, 62.0
    p.append(line_el(cx + 19, cy + 24, px + 74, py, sw=1.15, dash="4 3"))
    p.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="url(#grad_l_sidebg)" stroke="{STROKE_DARK}" stroke-width="1.15"/>')

    # Thick black glass base plate line
    base_y = py + 54.0
    p.append(line_el(px + 6, base_y, px + pw - 6, base_y, stroke=TEXT_MAIN, sw=2.4))

    # Inverted-U light grey housing (top horizontal beam + left & right thick vertical walls)
    u_d = (
        f"M {px+12:.1f} {base_y:.1f} L {px+12:.1f} {py+8:.1f} L {px+pw-12:.1f} {py+8:.1f} "
        f"L {px+pw-12:.1f} {base_y:.1f} L {px+pw-24:.1f} {base_y:.1f} L {px+pw-24:.1f} {py+18:.1f} "
        f"L {px+24:.1f} {py+18:.1f} L {px+24:.1f} {base_y:.1f} Z"
    )
    p.append(f'<path d="{u_d}" fill="#D9DEE5" stroke="{STROKE_DARK}" stroke-width="1.0" stroke-linejoin="round"/>')

    # Dashed undeflected vertical reference silhouettes (shaft + flat bottom T-cap) on outer sides
    # Left reference
    p.append(f'<rect x="{px+33:.1f}" y="{py+18:.1f}" width="5.5" height="27" fill="none" stroke="#64748B" stroke-width="0.9" stroke-dasharray="2.5 2"/>')
    p.append(f'<rect x="{px+29:.1f}" y="{py+45:.1f}" width="13.5" height="4.2" fill="none" stroke="#64748B" stroke-width="0.9" stroke-dasharray="2.5 2"/>')
    # Right reference
    p.append(f'<rect x="{px+pw-38.5:.1f}" y="{py+18:.1f}" width="5.5" height="27" fill="none" stroke="#64748B" stroke-width="0.9" stroke-dasharray="2.5 2"/>')
    p.append(f'<rect x="{px+pw-42.5:.1f}" y="{py+45:.1f}" width="13.5" height="4.2" fill="none" stroke="#64748B" stroke-width="0.9" stroke-dasharray="2.5 2"/>')

    # Deflected solid hanging cantilever pillars curving inward + flat inverted-T end caps
    # Left deflected pillar shaft
    lp_d = f"M {px+34:.1f} {py+18:.1f} Q {px+36:.1f} {py+34:.1f} {px+44:.1f} {py+45:.1f} L {px+49:.1f} {py+43:.1f} Q {px+41:.1f} {py+33:.1f} {px+39:.1f} {py+18:.1f} Z"
    p.append(f'<path d="{lp_d}" fill="#CBD5E1" stroke="{STROKE_DARK}" stroke-width="0.95"/>')
    # Left inverted-T flat end cap (tilted slightly with pillar tip)
    lcap_pts = [rot_pt(px + 46.5 + dx, py + 45.5 + dy, px + 46.5, py + 45.5, -18) for dx, dy in [(-6.5, -2.0), (6.5, -2.0), (6.5, 2.2), (-6.5, 2.2)]]
    p.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in lcap_pts)}" fill="#EEF2F6" stroke="{STROKE_DARK}" stroke-width="0.9"/>')

    # Right deflected pillar shaft
    rp_d = f"M {px+pw-34:.1f} {py+18:.1f} Q {px+pw-36:.1f} {py+34:.1f} {px+pw-44:.1f} {py+45:.1f} L {px+pw-49:.1f} {py+43:.1f} Q {px+pw-41:.1f} {py+33:.1f} {px+pw-39:.1f} {py+18:.1f} Z"
    p.append(f'<path d="{rp_d}" fill="#CBD5E1" stroke="{STROKE_DARK}" stroke-width="0.95"/>')
    # Right inverted-T flat end cap
    rcap_pts = [rot_pt(px + pw - 46.5 + dx, py + 45.5 + dy, px + pw - 46.5, py + 45.5, 18) for dx, dy in [(-6.5, -2.0), (6.5, -2.0), (6.5, 2.2), (-6.5, 2.2)]]
    p.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in rcap_pts)}" fill="#EEF2F6" stroke="{STROKE_DARK}" stroke-width="0.9"/>')

    # Horizontal fusiform orange-red muscle strip suspended between deflected pillars just above T-caps
    m_flat = (
        f"M {px+42:.1f} {py+38:.1f} Q {px+pw/2:.1f} {py+30:.1f} {px+pw-42:.1f} {py+38:.1f} "
        f"Q {px+pw/2:.1f} {py+45.5:.1f} {px+42:.1f} {py+38:.1f} Z"
    )
    p.append(f'<path d="{m_flat}" fill="{COL_MUSCLE}" stroke="#B85334" stroke-width="0.85"/>')

    p.append(text_el(px + pw / 2, py + ph + 24, "Pillar displacement", size=21.5, anchor="middle"))
    p.append(text_el(px + pw / 2, py + ph + 49, "1500 μm", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


# ---------------------------------------------------------------------------
# Band 4: Huntington's Disease (Panels m, n)
# ---------------------------------------------------------------------------
def draw_dogbone_channel(x1, x2, y, h, port_dy, r_port, left_lbl="i", right_lbl="o") -> str:
    """Clean horizontal dog-bone microfluidic channel with circular ports angled outward."""
    d_bar = f'<rect x="{x1:.1f}" y="{y:.1f}" width="{x2-x1:.1f}" height="{h:.1f}" fill="#F4F7FA" stroke="{STROKE_DARK}" stroke-width="1.25"/>'
    lx, ly = x1 - 24, y + h / 2.0 + port_dy
    rx, ry = x2 + 24, y + h / 2.0 + port_dy
    out = [
        line_el(x1 + 6, y + h / 2.0, lx, ly, stroke=STROKE_DARK, sw=h * 0.94),
        line_el(x2 - 6, y + h / 2.0, rx, ry, stroke=STROKE_DARK, sw=h * 0.94),
        d_bar,
        line_el(x1 + 6, y + h / 2.0, lx, ly, stroke="#F4F7FA", sw=h * 0.80),
        line_el(x2 - 6, y + h / 2.0, rx, ry, stroke="#F4F7FA", sw=h * 0.80),
        f'<rect x="{x1+1:.1f}" y="{y+1:.1f}" width="{x2-x1-2:.1f}" height="{h-2:.1f}" fill="#F4F7FA" stroke="none"/>',
        draw_port(lx, ly, r_port, label=left_lbl, fill="#F4F7FA", font_size=21),
        draw_port(rx, ry, r_port, label=right_lbl, fill="#F4F7FA", font_size=21),
    ]
    return "\n".join(out)


def build_panel_m() -> str:
    """12 grey vertical microgrooves (occupied at #4, #7, #11: 3 empty - ax - 2 empty - ax - 3 empty - ax - 1 empty);
    3 orange cortical neurons + 3 teal striatal neurons; BDNF transport zoom with 3 green vesicles + 3 BDNF triangles."""
    p = ['<g id="panel_m_hd_bdnf_transport">']
    p.append(text_el(102, 1306, "m", size=29, weight="700"))

    x1, x2 = 304.0, 456.0
    y_top, y_bot, ch = 1368.0, 1498.0, 28.0

    gx_list = [x1 + 6 + k * 12.6 for k in range(12)]
    for gx in gx_list:
        p.append(f'<rect x="{gx:.1f}" y="{y_top+ch-1:.1f}" width="6.2" height="{y_bot-(y_top+ch)+2:.1f}" fill="#9AA5B1" stroke="{STROKE_DARK}" stroke-width="0.65"/>')

    p.append(draw_dogbone_channel(x1, x2, y_top, ch, -26, 24, "i", "o"))
    p.append(draw_dogbone_channel(x1, x2, y_bot, ch, +26, 24, "i", "o"))

    # Occupied grooves #4 (idx 3), #7 (idx 6), #11 (idx 10)
    occ = [3, 6, 10]
    for idx, g_idx in enumerate(occ):
        gx = gx_list[g_idx] + 3.1
        nx_top = gx - 8.0
        p.append(draw_neuron(
            nx_top, y_top + 14, scale=0.66, fill=COL_NEURON_ORANGE, stroke=COL_NEURON_ORANGE_ST,
            angle=idx * 8 - 8, dendrite_style="compact", seed=40 + idx,
            axon_pts=[(nx_top, y_top + 16), (gx, y_top + 36), (gx, y_bot - 26)]
        ))
        p.append(draw_neuron(
            gx, y_bot + 16, scale=0.72, fill=COL_NEURON_TEAL, stroke=COL_NEURON_TEAL_ST,
            angle=180 + idx * 6 - 6, dendrite_style="bushy", seed=45 + idx,
            axon_pts=[(gx, y_bot + 12), (gx, y_bot - 24)]
        ))

    # Zoom box on groove #11 (idx 10)
    z_x = gx_list[10] - 4.0
    p.append(f'<rect x="{z_x:.1f}" y="1414" width="14" height="58" fill="none" stroke="{STROKE_DARK}" stroke-width="1.2" stroke-dasharray="3 3"/>')
    mx, my, mw, mh = 528.0, 1348.0, 80.0, 146.0
    p.append(line_el(z_x + 14, 1414, mx, my, sw=1.15, dash="4 3"))
    p.append(line_el(z_x + 14, 1472, mx, my + mh, sw=1.15, dash="4 3"))

    p.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="{mw:.1f}" height="{mh:.1f}" fill="#E6E9F2" stroke="{STROKE_DARK}" stroke-width="1.2"/>')
    p.append(draw_vesicle(mx + 40, my + 34, r=8.2, cargo="bdnf"))
    p.append(draw_vesicle(mx + 26, my + 74, r=8.2, cargo="bdnf"))
    p.append(draw_vesicle(mx + 44, my + 114, r=8.2, cargo="bdnf"))

    p.append(text_el(mx + mw / 2, my + mh + 26, "BDNF", size=21.5, anchor="middle"))
    p.append(text_el(mx + mw / 2, my + mh + 50, "transport", size=21.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


def build_panel_n() -> str:
    """12 vertical microgrooves (occupied at #4, #7, #11) split by green horizontal synaptic channel;
    dashed callout lines fan cleanly ABOVE and BELOW the right green port 'o' (ZERO crossing!);
    I-shaped end-cap rulers for 500 um & 75 um; Synaptic zone lifted cleanly away from band bottom with 0 spurious dots;
    Anterograde vesicles transport: upper-left 2 vesicles (1 PRMT6 each) + dashed arrow;
    lower-right 4 vesicles (3, 2, 2, 3 PRMT6 pentagons = 10 total, 0 BDNF) + solid arrow."""
    p = ['<g id="panel_n_hd_trafficking">']
    p.append(text_el(884, 1306, "n", size=29, weight="700"))

    # Lifted slightly (~18px higher) so 'Synaptic zone' sits comfortably inside the HD band bottom edge
    x1, x2 = 1098.0, 1250.0
    y_top, y_bot, ch = 1316.0, 1472.0, 26.0
    y_syn = 1436.0

    gx_list = [x1 + 6 + k * 12.6 for k in range(12)]
    for gx in gx_list:
        p.append(f'<rect x="{gx:.1f}" y="{y_top+ch-1:.1f}" width="6.2" height="{y_bot-(y_top+ch)+2:.1f}" fill="#9AA5B1" stroke="{STROKE_DARK}" stroke-width="0.65"/>')

    p.append(draw_dogbone_channel(x1, x2, y_top, ch, -24, 21, "i", "o"))
    p.append(draw_dogbone_channel(x1, x2, y_bot, ch, +24, 21, "i", "o"))

    # Horizontal synaptic channel + left green i/hex-loop + right green port o
    p.append(f'<rect x="{x1-16:.1f}" y="{y_syn-4:.1f}" width="{x2-x1+44:.1f}" height="8" fill="#B6CDC5" stroke="{STROKE_DARK}" stroke-width="1.05"/>')
    lx0 = x1 - 56
    p.append(
        f'<polygon points="{lx0},{y_syn} {lx0+14},{y_syn-14} {lx0+32},{y_syn-14} {lx0+44},{y_syn} {lx0+32},{y_syn+14} {lx0+14},{y_syn+14}" '
        f'fill="none" stroke="{STROKE_DARK}" stroke-width="1.15"/>'
    )
    p.append(draw_port(lx0, y_syn, 10.5, label="i", fill=COL_HD, text_fill=TEXT_MAIN, font_size=15))
    p.append(f'<circle cx="{lx0+24:.1f}" cy="{y_syn:.1f}" r="10.5" fill="{COL_HD}" stroke="{STROKE_DARK}" stroke-width="1.05"/>')
    # Right green port 'o' positioned cleanly INSIDE the wide-open V of the dashed callout lines
    port_o_x, port_o_y = x2 + 34, y_syn
    p.append(draw_port(port_o_x, port_o_y, 11.2, label="o", fill=COL_HD, text_fill=TEXT_MAIN, font_size=15))

    # 3 orange cortical + 3 teal striatal neurons along grooves #4 (idx 3), #7 (idx 6), #11 (idx 10)
    occ = [3, 6, 10]
    for idx, g_idx in enumerate(occ):
        gx = gx_list[g_idx] + 3.1
        nx_top = gx - 8.0
        p.append(draw_neuron(
            nx_top, y_top + 13, scale=0.64, fill=COL_NEURON_ORANGE, stroke=COL_NEURON_ORANGE_ST,
            angle=idx * 7 - 7, dendrite_style="compact", seed=50 + idx,
            axon_pts=[(nx_top, y_top + 15), (gx, y_top + 34), (gx, y_syn)]
        ))
        p.append(draw_neuron(
            gx, y_bot + 14, scale=0.68, fill=COL_NEURON_TEAL, stroke=COL_NEURON_TEAL_ST,
            angle=180 + idx * 6 - 6, dendrite_style="bushy", seed=55 + idx,
            axon_pts=[(gx, y_bot + 10), (gx, y_syn + 2)]
        ))

    # I-shaped end-cap rulers (non-arrow) + leader line with black dot at text end (matching 3x original)
    # 500 um
    p.append(line_el(x1 - 7, y_top + ch + 2, x1 - 7, y_syn - 5, sw=1.15))
    p.append(line_el(x1 - 11, y_top + ch + 2, x1 - 3, y_top + ch + 2, sw=1.15))
    p.append(line_el(x1 - 11, y_syn - 5, x1 - 3, y_syn - 5, sw=1.15))
    p.append(line_el(x1 - 11, y_top + 66, x1 - 35, y_top + 52, sw=1.15))
    p.append(f'<circle cx="{x1-35:.1f}" cy="{y_top+52:.1f}" r="2.2" fill="{TEXT_MAIN}"/>')
    p.append(text_el(x1 - 74, y_top + 40, "500 μm", size=20.5, anchor="middle", transform=f"rotate(24 {x1-74:.1f} {y_top+40:.1f})"))

    # 75 um
    p.append(line_el(x1 - 7, y_syn + 5, x1 - 7, y_bot - 2, sw=1.15))
    p.append(line_el(x1 - 11, y_syn + 5, x1 - 3, y_syn + 5, sw=1.15))
    p.append(line_el(x1 - 11, y_bot - 2, x1 - 3, y_bot - 2, sw=1.15))
    p.append(line_el(x1 - 11, y_syn + 19, x1 - 43, y_syn + 34, sw=1.15))
    p.append(f'<circle cx="{x1-43:.1f}" cy="{y_syn+34:.1f}" r="2.2" fill="{TEXT_MAIN}"/>')
    p.append(text_el(x1 - 80, y_syn + 47, "75 μm", size=20.5, anchor="middle", transform=f"rotate(-22 {x1-80:.1f} {y_syn+47:.1f})"))

    # Bottom zoom: Synaptic zone (lifted cleanly above HD band bottom edge y=1636, 0 extra dots inside box!)
    syn_gx = gx_list[3] + 3.1
    p.append(f'<rect x="{syn_gx-11:.1f}" y="{y_syn-9:.1f}" width="22" height="18" fill="none" stroke="{STROKE_DARK}" stroke-width="1.15" stroke-dasharray="3 2"/>')
    sx, sy, sw_z, sh_z = 1134.0, 1508.0, 74.0, 62.0
    p.append(line_el(syn_gx - 11, y_syn + 9, sx, sy, sw=1.1, dash="3 3"))
    p.append(line_el(syn_gx + 11, y_syn + 9, sx + sw_z, sy, sw=1.1, dash="3 3"))
    p.append(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw_z:.1f}" height="{sh_z:.1f}" fill="#E6E9F2" stroke="{STROKE_DARK}" stroke-width="1.15"/>')

    # Rich arborized orange axon terminals & teal dendritic branches contacting cleanly (0 dots matching original)
    p.append(smooth_path([(sx + 36, sy + 2), (sx + 34, sy + 18), (sx + 20, sy + 34)], stroke=COL_NEURON_ORANGE, sw=1.9))
    p.append(smooth_path([(sx + 34, sy + 18), (sx + 46, sy + 29), (sx + 60, sy + 36)], stroke=COL_NEURON_ORANGE, sw=1.8))
    p.append(smooth_path([(sx + 27, sy + 25), (sx + 10, sy + 30)], stroke=COL_NEURON_ORANGE, sw=1.35))
    p.append(smooth_path([(sx + 20, sy + 34), (sx + 13, sy + 43)], stroke=COL_NEURON_ORANGE, sw=1.25))
    p.append(smooth_path([(sx + 20, sy + 34), (sx + 27, sy + 44)], stroke=COL_NEURON_ORANGE, sw=1.2))
    p.append(smooth_path([(sx + 46, sy + 29), (sx + 41, sy + 43)], stroke=COL_NEURON_ORANGE, sw=1.35))
    p.append(smooth_path([(sx + 54, sy + 33), (sx + 64, sy + 28)], stroke=COL_NEURON_ORANGE, sw=1.2))

    p.append(smooth_path([(sx + 44, sy + sh_z - 2), (sx + 42, sy + 47), (sx + 28, sy + 37)], stroke=COL_NEURON_TEAL, sw=1.9))
    p.append(smooth_path([(sx + 42, sy + 47), (sx + 55, sy + 39)], stroke=COL_NEURON_TEAL, sw=1.7))
    p.append(smooth_path([(sx + 28, sy + 37), (sx + 19, sy + 40)], stroke=COL_NEURON_TEAL, sw=1.25))
    p.append(smooth_path([(sx + 48, sy + 43), (sx + 58, sy + 46)], stroke=COL_NEURON_TEAL, sw=1.2))

    # Positioned cleanly at y=1590 & y=1612 (24px clear breathing room above band bottom y=1636!)
    p.append(text_el(sx + sw_z / 2, sy + sh_z + 20, "Synaptic", size=20.5, anchor="middle"))
    p.append(text_el(sx + sw_z / 2, sy + sh_z + 42, "zone", size=20.5, anchor="middle"))

    # Right zoom: Anterograde vesicles transport
    # Source box on groove #11 upper segment (y=y_top+ch+4 .. y_syn-4),
    # Upper dashed line goes UP-RIGHT above green 'o'; lower dashed line goes DOWN-RIGHT cleanly BELOW green 'o' (y_syn+11.2 = 1447.2)!
    z_nx = gx_list[10] - 4.0
    z_ny1, z_ny2 = y_top + ch + 4, y_syn - 2
    p.append(f'<rect x="{z_nx:.1f}" y="{z_ny1:.1f}" width="14" height="{z_ny2-z_ny1:.1f}" fill="none" stroke="{STROKE_DARK}" stroke-width="1.2" stroke-dasharray="3 3"/>')

    vx, vy, vw, vh = 1354.0, 1298.0, 88.0, 210.0
    # Verify geometry: lower dashed line from (z_nx+14=1240, z_ny2=1434) to (vx=1354, vy+vh=1508)
    # At x = port_o_x = 1284: t = (1284-1240)/(1354-1240) = 44/114 = 0.386 -> y = 1434 + 0.386*74 = 1462.6!
    # Green port 'o' bottom edge is at y_syn + 11.2 = 1447.2 -> 15.4px CLEAR GAP below green 'o' (ZERO crossing!)
    p.append(line_el(z_nx + 14, z_ny1, vx, vy, sw=1.15, dash="4 3"))
    p.append(line_el(z_nx + 14, z_ny2, vx, vy + vh, sw=1.15, dash="4 3"))

    p.append(f'<rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="#E6E9F2" stroke="{STROKE_DARK}" stroke-width="1.2"/>')
    p.append(line_el(vx, vy + vh, vx + vw, vy, stroke=STROKE_DARK, sw=1.05))

    # Upper-left half: dashed arrow + 2 vesicles with 1 PRMT6 pentagon each
    p.append(small_arrow(vx + 11, vy + 24, vx + 11, vy + 124, sw=1.35, head=5.6, dash="5 4"))
    p.append(draw_vesicle(vx + 45, vy + 36, r=7.6, cargo="prmt6", cargo_count=1))
    p.append(draw_vesicle(vx + 29, vy + 86, r=7.6, cargo="prmt6", cargo_count=1))

    # Lower-right half: solid arrow + 4 vesicles with (3, 2, 2, 3) PRMT6 pentagons (10 total, 0 BDNF triangles!)
    p.append(small_arrow(vx + vw - 10, vy + 62, vx + vw - 10, vy + 170, sw=1.35, head=5.6))
    p.append(draw_vesicle(vx + 64, vy + 94,  r=7.6, cargo="prmt6", cargo_count=3))  # 1. top-right (3 PRMT6)
    p.append(draw_vesicle(vx + 46, vy + 134, r=7.6, cargo="prmt6", cargo_count=2))  # 2. middle (2 PRMT6)
    p.append(draw_vesicle(vx + 29, vy + 184, r=7.6, cargo="prmt6", cargo_count=2))  # 3. bottom-left (2 PRMT6)
    p.append(draw_vesicle(vx + 64, vy + 186, r=7.6, cargo="prmt6", cargo_count=3))  # 4. bottom-right (3 PRMT6)

    p.append(text_el(vx + vw / 2, vy + vh + 24, "Anterograde", size=20.5, anchor="middle"))
    p.append(text_el(vx + vw / 2, vy + vh + 47, "vesicles", size=20.5, anchor="middle"))
    p.append(text_el(vx + vw / 2, vy + vh + 70, "transport", size=20.5, anchor="middle"))

    p.append("</g>")
    return "\n".join(p)


# ---------------------------------------------------------------------------
# Right Column: Main Pathogenesis Bullet Lists
# ---------------------------------------------------------------------------
def build_pathogenesis() -> str:
    p = ['<g id="main_pathogenesis_lists">']
    bx = 1650.0
    ix = 1668.0
    fs = 22.5

    def bullet_lines(items):
        for y, txt, is_wrap in items:
            if is_wrap:
                p.append(text_el(ix, y, txt, size=fs, fill=TEXT_MAIN))
            else:
                p.append(text_el(bx, y, "• " + txt, size=fs, fill=TEXT_MAIN))

    # Band 1: AD
    bullet_lines([
        (134, "Aβ oligomers toxicity", False),
        (192, "Neuroinflammation", False),
        (225, "Aβ, pTau aggregation", False),
        (284, "Amyloid plaques deposition", False),
        (316, "NFT formation", False),
        (348, "Tauopathy accumulation", False),
        (406, "Aβ neurotoxicity", False),
    ])

    # Band 2: PD
    bullet_lines([
        (534, "α-syn spreading", False),
        (594, "α-syn toxicity", False),
        (652, "Dopaminergic neuron", False),
        (680, "degeneration", True),
        (716, "Mitochondrial abnormalities", False),
        (776, "BBB disruption", False),
    ])

    # Band 3: ALS
    bullet_lines([
        (898, "Impact of astrocyte on", False),
        (926, "neuronal death", True),
        (984, "Motor neuron degradation", False),
        (1042, "Neuron degeneration in", False),
        (1070, "presence of astrocytes", True),
        (1105, "Reduced muscle contraction", False),
        (1162, "Synaptic loss", False),
        (1192, "Muscle apoptosis", False),
        (1222, "Motor unit dysfunction", False),
    ])

    # Band 4: HD
    bullet_lines([
        (1352, "Altered anterograde", False),
        (1380, "BDNF transport", True),
        (1414, "Striatal neuron damage", False),
        (1476, "Impaired anterograde axonal", False),
        (1504, "HTT-mediated trafficking", True),
        (1538, "Striatal neuron damage", False),
    ])

    p.append("</g>")
    return "\n".join(p)


# ---------------------------------------------------------------------------
# Bottom Legend (18 Items across 2 Rows) + CC BY 4.0 Attribution
# ---------------------------------------------------------------------------
def build_legend_and_credit() -> str:
    p = ['<g id="bottom_legend">']
    y1 = 1672.0
    y2 = 1722.0
    fs = 21.0

    # Row 1 (10 items)
    p.append(text_el(60, y1 + 1, "i", size=26, weight="700", anchor="middle", baseline="central"))
    p.append(text_el(76, y1, "Inlet", size=fs, baseline="central"))

    p.append(text_el(172, y1 + 1, "O", size=26, weight="700", anchor="middle", baseline="central"))
    p.append(text_el(196, y1, "Outlet", size=fs, baseline="central"))

    p.append(f'<circle cx="294" cy="{y1:.1f}" r="9.0" fill="url(#grad_pillar)" stroke="{STROKE_DARK}" stroke-width="1.3"/>')
    p.append(text_el(314, y1, "Anchor / pillar", size=fs, baseline="central"))

    p.append(draw_cell_trap(496, y1, scale=1.50))
    p.append(text_el(524, y1, "Cell trap", size=fs, baseline="central"))

    p.append(f'<rect x="652" y="{y1-6:.1f}" width="46" height="12" fill="{COL_VALVE}" stroke="{STROKE_DARK}" stroke-width="1.15"/>')
    p.append(text_el(710, y1, "Pneumatic valve", size=fs, baseline="central"))

    p.append(f'<rect x="936" y="{y1-14:.1f}" width="32" height="28" fill="{COL_MATRIGEL}" stroke="{STROKE_DARK}" stroke-width="1.15"/>')
    p.append(smooth_path([(946, y1 - 8), (956, y1 - 1), (952, y1 + 8), (942, y1 + 5)], stroke="#FFFFFF", sw=1.6))
    p.append(text_el(980, y1, "Matrigel", size=fs, baseline="central"))

    p.append(f'<rect x="1126" y="{y1-14:.1f}" width="32" height="28" fill="{COL_COLLAGEN}" stroke="{STROKE_DARK}" stroke-width="1.15"/>')
    p.append(text_el(1170, y1, "Collagen", size=fs, baseline="central"))

    p.append(draw_amyloid_beta(1338, y1 + 1, scale=1.45))
    p.append(text_el(1366, y1, "Amyloid-β", size=fs, baseline="central"))

    p.append(draw_nft(1552, y1, scale=1.45))
    p.append(text_el(1580, y1 - 11, "Neurofibrillary", size=fs, baseline="central"))
    p.append(text_el(1580, y1 + 12, "tangles", size=fs, baseline="central"))

    p.append(draw_psyn(1782, y1 + 1, scale=1.45))
    p.append(text_el(1810, y1 - 11, "Phosphorylated", size=fs, baseline="central"))
    p.append(text_el(1810, y1 + 12, "α-synuclein", size=fs, baseline="central"))

    # Row 2 (8 items)
    p.append(f'<circle cx="70" cy="{y2:.1f}" r="9.5" fill="url(#grad_dopamine)" stroke="#C65D21" stroke-width="0.95"/>')
    p.append(text_el(92, y2, "Dopamine", size=fs, baseline="central"))

    p.append(f'<circle cx="268" cy="{y2:.1f}" r="9.5" fill="url(#grad_soluble)" stroke="{STROKE_DARK}" stroke-width="1.05"/>')
    p.append(text_el(290, y2, "Soluble factors", size=fs, baseline="central"))

    p.append(draw_spheroid(496, y2, r=16.5, mode="purple"))
    p.append(text_el(524, y2, "Spheroid", size=fs, baseline="central"))

    p.append(draw_yeast(706, y2, scale=2.15))
    p.append(text_el(744, y2, "Yeast cell", size=fs, baseline="central"))

    p.append(draw_muscle_fiber([(932, y2 + 5), (964, y2 - 4), (998, y2 + 1)], sw=9.8))
    p.append(text_el(1014, y2, "Muscle fiber", size=fs, baseline="central"))

    p.append(f'<circle cx="1264" cy="{y2:.1f}" r="12.5" fill="url(#grad_vesicle)" stroke="#2F8E6E" stroke-width="0.85"/>')
    p.append(text_el(1288, y2, "HTT-mediated vesicles", size=fs, baseline="central"))

    p.append(draw_pentagon(1568, y2, 13.0, fill="#E56E4C"))
    p.append(text_el(1594, y2, "PRMT6", size=fs, baseline="central"))

    p.append(draw_triangle(1786, y2 + 2, 13.5, fill="#E56E4C"))
    p.append(text_el(1816, y2, "BDNF", size=fs, baseline="central"))

    p.append("</g>")

    # CC BY 4.0 attribution line
    p.append('<g id="ccby_attribution">')
    p.append(
        text_el(
            W / 2, H - 10,
            "Adapted from Amartumur et al., Nature Communications 15, 2219 (2024), Fig. 2 "
            "(DOI: 10.1038/s41467-024-46554-8), CC BY 4.0. Redrawn in editable vector format with modifications.",
            size=13.5, fill=STROKE_SOFT, anchor="middle",
        )
    )
    p.append("</g>")
    return "\n".join(p)


# ---------------------------------------------------------------------------
# Assemble SVG & Run Post-Processing Pipeline
# ---------------------------------------------------------------------------
def build_svg() -> str:
    sections = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        build_defs(),
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#FFFFFF"/>',
        build_headers_and_bands(),
        build_panel_a(),
        build_panel_b(),
        build_panel_c(),
        build_panel_d(),
        build_panel_e(),
        build_panel_f(),
        build_panel_g(),
        build_panel_h(),
        build_panel_i(),
        build_panel_j(),
        build_panel_k(),
        build_panel_l(),
        build_panel_m(),
        build_panel_n(),
        build_pathogenesis(),
        build_legend_and_credit(),
        "</svg>",
    ]
    return "\n".join(sections)


def main():
    ap = argparse.ArgumentParser(description="Generate redraw.svg, redraw.png (>=2400px), and redraw.pptx.")
    ap.add_argument("--out-dir", default=Path(__file__).resolve().parent, help="Output directory (default: script directory)")
    ap.add_argument("--scale", type=float, default=1.5, help="PNG render scale (1.5 -> 3000px wide)")
    ap.add_argument("--svg-only", action="store_true", help="Only write redraw.svg")
    args = ap.parse_args()

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "redraw.svg"
    png_path = out_dir / "redraw.png"
    pptx_path = out_dir / "redraw.pptx"

    svg_text = build_svg()
    for letter in "abcdefghijklmn":
        assert f'id="panel_{letter}_' in svg_text, f"Missing panel {letter}"
    assert "<image" not in svg_text.lower(), "Raster <image> tag is strictly forbidden"
    assert "<clippath" not in svg_text.lower(), "<clipPath> tag is strictly forbidden"

    svg_path.write_text(svg_text, encoding="utf-8")
    print(f"[OK] Wrote {svg_path.name} ({svg_path.stat().st_size // 1024} KB, viewBox={W}x{H})")

    if args.svg_only:
        return

    for script, target, extra in [
        ("render_svg.py", png_path, ["--scale", str(args.scale)]),
        ("svg_to_pptx.py", pptx_path, []),
    ]:
        subprocess.run([sys.executable, str(SCRIPTS / script), str(svg_path), str(target), *extra], check=True)

    # Keep the checked-in example reproducible across runs (fixed ZIP timestamps).
    archive = BytesIO()
    with ZipFile(pptx_path) as source, ZipFile(archive, "w") as target:
        for name in source.namelist():
            target.writestr(ZipInfo(name), source.read(name), compress_type=ZIP_DEFLATED, compresslevel=9)
    pptx_path.write_bytes(archive.getvalue())


if __name__ == "__main__":
    main()
