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
BLUE = "#598BB6"


def label(x, y, text, size=17, color=INK, weight="400", anchor="middle"):
    return b.text_el(x, y, text, size=size, fill=color, weight=weight, anchor=anchor)


def overview():
    parts = [
        ("Neuron", lambda x, y: b.draw_neuron(x-24, y, 1.7, angle=-90, axon_len=43)),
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
    yield label(30, 42, "Cells, proteins and chip components", 26, INK, "700", "start")
    for i, (name, draw) in enumerate(parts):
        x, y = 110 + 210 * (i % 4), 112 + 125 * (i // 4)
        if i % 4 == 0:
            yield b.line_el(30, y-50, 820, y-50, "#DBE6EA")
        yield f'<g id="part_{i+1}">{draw(x, y)}{label(x, y+55, name)}</g>'


def transport():
    yield label(30, 39, "Anterograde transport of BDNF vesicles", 25, INK, "700", "start")
    yield '<g id="neuron">'
    yield b.draw_neuron(116, 131, 3.8, fill=BLUE, angle=-90,
                        axon_pts=[(116, 131), (221, 131), (460, 131), (595, 131)])
    yield label(82, 209, "Cell body")
    yield label(604, 184, "Axon terminals")
    yield label(352, 106, "Axon")
    yield '</g><g id="axon_detail">'
    yield '<rect x="281" y="116" width="142" height="30" rx="6" fill="none" stroke="#849DAD" stroke-dasharray="5 4"/>'
    for x, end in [(281, 54), (423, 646)]:
        yield b.line_el(x, 146, end, 255, "#849DAD", dash="5 4")
    yield '<rect x="54" y="255" width="592" height="80" rx="12" fill="#EDF5FA" stroke="#598BB6" stroke-width="1.4"/>'
    for x in (152, 350, 548):
        yield b.draw_vesicle(x, 295, 23, cargo="bdnf", fill="#ACDCCB")
    for x in (211, 409):
        yield b.small_arrow(x, 295, x+80, 295, TEAL, 3, head=13)
    yield b.draw_triangle(236, 369, 10)
    yield label(255, 375, "BDNF", anchor="start")
    yield b.draw_vesicle(383, 369, 10, fill="#ACDCCB")
    yield label(403, 375, "Vesicle", anchor="start")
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
    save("transport", 700, 426, transport())
