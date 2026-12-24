#!/usr/bin/env python3
"""
Minimal CSS cascade for figure SVGs (pure stdlib), shared by svg_to_pptx.py and inspect_pptx.py.

Precedence, lowest to highest: inherited value < presentation attribute (fill="...")
< <style> rules (specificity, then order) < inline style="..." < !important.
So a class colour beats a fill attribute on the same element, exactly as browsers do.
Selectors: tag, .class, #id, * and compounds such as text.note, comma lists included.
Selectors with combinators or pseudo-classes are not applied; they are listed in Stylesheet.unsupported.
"""
import re

PRESENTATION_ATTRS = (
    "fill", "fill-opacity", "stroke", "stroke-width", "stroke-opacity", "stroke-dasharray",
    "opacity", "font-family", "font-size", "font-weight", "font-style", "text-anchor",
    "marker-end", "marker-start", "dominant-baseline", "baseline-shift",
)
NOT_INHERITED = ("opacity", "dominant-baseline", "baseline-shift")
SIMPLE_SELECTOR = re.compile(r"^(\*|[A-Za-z][\w-]*)?((?:[.#][\w-]+)*)$")


def local_name(tag) -> str:
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def to_float(val, default=1.0) -> float:
    m = re.match(r"\s*([-+]?[0-9]*\.?[0-9]+)\s*(%?)", str(val)) if val is not None else None
    if not m:
        return default
    return float(m.group(1)) / (100.0 if m.group(2) else 1.0)


def parse_declarations(body: str):
    out = []
    for item in body.split(";"):
        if ":" in item:
            k, v = item.split(":", 1)
            important = bool(re.search(r"!\s*important\s*$", v, re.I))
            out.append((k.strip().lower(), re.sub(r"!\s*important\s*$", "", v, flags=re.I).strip(), important))
    return out


class Stylesheet:
    def __init__(self, root):
        self.rules = []
        self.unsupported = []
        order = 0
        for el in root.iter():
            if local_name(el.tag) != "style":
                continue
            css = re.sub(r"/\*.*?\*/", "", "".join(el.itertext()), flags=re.S)
            for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
                decls = parse_declarations(m.group(2))
                for sel in m.group(1).split(","):
                    sel = sel.strip()
                    sm = SIMPLE_SELECTOR.match(sel)
                    if not sel or not sm:
                        self.unsupported.append(sel)
                        continue
                    tag = sm.group(1) if sm.group(1) not in (None, "*") else None
                    ids = re.findall(r"#([\w-]+)", sm.group(2))
                    classes = re.findall(r"\.([\w-]+)", sm.group(2))
                    order += 1
                    self.rules.append(((len(ids), len(classes), 1 if tag else 0), order, tag, ids, classes, decls))
        self.rules.sort(key=lambda r: (r[0], r[1]))

    def resolve(self, el, inherited):
        """Computed style of el. 'opacity' is accumulated down the tree (group opacity)."""
        own, strong = {}, {}
        for attr in PRESENTATION_ATTRS:
            if attr in el.attrib:
                own[attr] = el.attrib[attr].strip()
        tag, eid = local_name(el.tag), el.attrib.get("id")
        classes = set((el.attrib.get("class") or "").split())
        for _, _, r_tag, r_ids, r_classes, decls in self.rules:
            if (r_tag and r_tag != tag) or any(i != eid for i in r_ids) or not classes.issuperset(r_classes):
                continue
            for k, v, important in decls:
                (strong if important else own)[k] = v
        inline = parse_declarations(el.attrib.get("style", ""))
        for k, v, important in inline:
            if not important:
                own[k] = v
        own.update(strong)
        for k, v, important in inline:
            if important:
                own[k] = v
        st = {k: v for k, v in inherited.items() if k not in NOT_INHERITED}
        for k, v in own.items():
            if v.lower() != "inherit":
                st[k] = v
        op = to_float(inherited.get("opacity")) * to_float(own.get("opacity"))
        st["opacity"] = f"{max(0.0, min(1.0, op)):.4g}"
        return st
