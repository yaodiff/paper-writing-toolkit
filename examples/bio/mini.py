"""Generate a parts index and an original schematic of axonal transport."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / "skill" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import bio_primitives as b

INK = "#20394D"
TEAL = "#24796F"


def label(x, y, text, size=17, color=INK, weight="400", anchor="middle"):
    return b.text_el(x, y, text, size=size, fill=color, weight=weight, anchor=anchor)


def overview():
    parts = [
        ("Neuron", lambda x, y: b.draw_neuron(x-24, y, 1.55, angle=-90, axon_len=43)),
        ("Microglia", lambda x, y: b.draw_microglia(x, y, 2)),
        ("Astrocyte", lambda x, y: b.draw_astrocyte(x, y, 2)),
        ("Endothelial layer", lambda x, y: b.draw_endothelial_cells(x-60, y-10, 4, 30, 20)),
        ("Spheroid", lambda x, y: b.draw_spheroid(x, y, 28)),
        ("Muscle fiber", lambda x, y: b.draw_muscle_fiber([(x-50, y+6), (x, y-6), (x+50, y)], 15)),
        ("Budding yeast", lambda x, y: b.draw_yeast(x, y, 2.5, -24)),
        ("BDNF vesicle", lambda x, y: b.draw_vesicle(x, y, 21, "bdnf")),
        ("Amyloid-β fibrils", lambda x, y: b.draw_amyloid_beta(x, y, 2.4)),
        ("Amyloid plaque", lambda x, y: b.draw_amyloid_plaque(x, y, 17)),
        ("Tau tangle", lambda x, y: b.draw_nft(x, y, 2)),
        ("Phospho-α-synuclein", lambda x, y: b.draw_psyn(x, y, 2.3)),
        ("Inlet port", lambda x, y: b.draw_port(x, y, 21, "i", font_size=22)),
        ("Gradient", lambda x, y: b.gradient_wedge(x-48, y-14, 96, 28)),
        ("Cell trap", lambda x, y: b.draw_cell_trap(x, y, 2)),
        ("Osmotic pump", lambda x, y: b.draw_osmotic_pump(x, y, 0.84)),
    ]
    yield label(30, 42, "Cells, proteins and chip components", 28, INK, "700", "start")
    for i, (name, draw) in enumerate(parts):
        x, y = 110 + 210 * (i % 4), 112 + 125 * (i // 4)
        if i % 4 == 0:
            yield b.line_el(30, y-50, 820, y-50, "#DBE6EA")
        yield f'<g id="part_{i+1}">{draw(x, y)}{label(x, y+55, name, 18)}</g>'


def microtubule(x, y, count=36, pitch=15):
    """Side view of a short lattice segment. Rows show visible protofilaments."""
    for row, colors in enumerate([("#8FA6C3", "#647F9F"), ("#B6C9DC", "#8FA6C3"),
                                  ("#849DBB", "#607E9E")]):
        for i in range(count):
            left = x + i*pitch + (row-1)*2.5
            yield (f'<rect x="{left}" y="{y+row*10}" width="{pitch-.5}" height="10" '
                   f'rx="4" fill="{colors[i%2]}"/>')


def kinesin(x, track):
    """Cargo-binding tail, paired stalk, neck linkers and two motor heads."""
    dark, light = "#725586", "#A28AB5"
    for side, color in [(-1, light), (1, dark)]:
        yield b.smooth_path([(x+side*8, track-51), (x, track-45),
                             (x+side*2, track-37), (x-side*1.5, track-29),
                             (x+side*2, track-22), (x+side*11, track-9)],
                            stroke=color, sw=3.6, tension=.16)
        yield (f'<ellipse cx="{x+side*11}" cy="{track-6}" rx="8.2" ry="6.4" '
               f'fill="{color}" stroke="{dark}" stroke-width="1"/>')
    yield f'<rect x="{x-11}" y="{track-54}" width="22" height="7" rx="3.5" fill="{dark}"/>'


def transport():
    yield label(350, 35, "Anterograde transport of BDNF vesicles", 26, INK, "700")
    yield '<g id="neuron">'
    yield b.draw_neuron(107, 124, 3.35, angle=-90,
                        axon_pts=[(107, 124), (157, 118), (241, 139), (335, 121),
                                  (450, 133), (523, 114), (573, 122)])
    yield label(80, 209, "Cell body", 19)
    yield label(603, 185, "Axon terminals", 19)
    yield label(350, 85, "Axon", 19)
    yield '</g><g id="magnification">'
    yield '<rect x="284" y="102" width="132" height="54" fill="none" stroke="#718BA1" stroke-width="1.4" stroke-dasharray="5 4"/>'
    for x, end in [(284, 26), (416, 674)]:
        yield b.line_el(x, 156, end, 251, "#718BA1", sw=1.4, dash="5 4")
    yield '<rect x="26" y="251" width="648" height="208" fill="#F3F8FB" stroke="#718BA1" stroke-width="1.4"/>'
    yield '</g><g id="microtubule">'
    yield from microtubule(80, 386)
    yield label(52, 409, "−", 27, INK, "700")
    yield label(648, 409, "+", 27, INK, "700")
    yield label(350, 443, "Microtubule", 19, INK, "600")
    yield '</g><g id="cargo_transport">'
    for x in (150, 350, 550):
        yield b.draw_vesicle(x, 306, 30, cargo="bdnf")
        yield from kinesin(x, 386)
    for x in (209, 409):
        yield b.small_arrow(x, 306, x+82, 306, TEAL, 3, head=13)
    yield '</g><g id="key">'
    yield b.draw_triangle(133, 489, 10)
    yield label(153, 498, "BDNF", 19, anchor="start")
    yield b.draw_vesicle(294, 491, 11)
    yield label(314, 498, "Vesicle", 19, anchor="start")
    yield '<g transform="translate(473 506) scale(0.57)">'
    yield from kinesin(0, 0)
    yield "</g>"
    yield label(494, 498, "Kinesin", 19, anchor="start")
    yield "</g>"


def save(name, w, h, content):
    svg = HERE / f"{name}.svg"
    body = "\n".join(content)
    credit = label(w/2, h-12, "Icons adapted from Amartumur et al. (2024), Fig. 2 · doi:10.1038/s41467-024-46554-8 · CC BY 4.0", 14, "#506577")
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
                   f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>\n{body}\n{credit}\n</svg>\n', encoding="utf-8")
    subprocess.run([sys.executable, SCRIPTS / "render_svg.py", svg, svg.with_suffix(".png")], check=True)


if __name__ == "__main__":
    save("overview", 850, 578, overview())
    save("transport", 700, 546, transport())
