#!/usr/bin/env python3
"""Strip radar chart, language donut, and numeric counters from github-profile-3d-contrib SVGs,
leaving only the pure isometric 3D contribution tower inside a matching minimalist monochrome frame.
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


def _tag(name: str) -> str:
    return f"{{{SVG_NS}}}{name}"


def _is_tower_group(elem: ET.Element) -> bool:
    if elem.tag != _tag("g"):
        return False
    has_tower_rect = any(
        child.tag == _tag("rect") and child.attrib.get("class", "").startswith("cont-top-")
        for child in elem.iter()
    )
    has_text = any(child.tag == _tag("text") for child in elem.iter())
    return has_tower_rect and not has_text


def clean_svg(path: Path, dark: bool = True) -> None:
    tree = ET.parse(path)
    root = tree.getroot()

    width = int(float(root.attrib.get("width", "1280")))
    height = int(float(root.attrib.get("height", "850")))

    # Remove all top-level <g> elements except the pure isometric 3D tower group
    for child in list(root):
        if child.tag == _tag("g") and not _is_tower_group(child):
            root.remove(child)

    border_color = "#242830" if dark else "#d4d4d8"
    grid_color = "#181b21" if dark else "#ececf0"
    tick_color = "#3f444e" if dark else "#a1a1aa"

    # Add subtle architectural grid pattern matching assets/hero-mono.svg
    defs = ET.Element(_tag("defs"))
    pat = ET.SubElement(
        defs,
        _tag("pattern"),
        {"id": "mono-grid", "width": "40", "height": "40", "patternUnits": "userSpaceOnUse"},
    )
    ET.SubElement(
        pat,
        _tag("path"),
        {"d": "M 40 0 L 0 0 0 40", "fill": "none", "stroke": grid_color, "stroke-width": "0.75"},
    )
    root.insert(0, defs)

    # Style background rect with matching subtle rounded border and insert grid overlay behind tower
    bg_index = None
    for idx, child in enumerate(list(root)):
        if child.tag == _tag("rect") and child.attrib.get("class") == "fill-bg":
            child.set("x", "1")
            child.set("y", "1")
            child.set("width", str(width - 2))
            child.set("height", str(height - 2))
            child.set("rx", "12")
            child.set("stroke", border_color)
            child.set("stroke-width", "1.4")
            bg_index = idx
            break

    if bg_index is not None:
        grid_rect = ET.Element(
            _tag("rect"),
            {
                "x": "2",
                "y": "2",
                "width": str(width - 4),
                "height": str(height - 4),
                "rx": "11",
                "fill": "url(#mono-grid)",
                "opacity": "0.5",
            },
        )
        root.insert(bg_index + 1, grid_rect)

    # Add subtle architectural corner ticks matching assets/hero-mono.svg
    m = 22
    t = 16
    ticks = ET.Element(_tag("g"), {"fill": "none", "stroke": tick_color, "stroke-width": "1.3"})
    for d in (
        f"M {m} {m + t} L {m} {m} L {m + t} {m}",
        f"M {width - m - t} {m} L {width - m} {m} L {width - m} {m + t}",
        f"M {m} {height - m - t} L {m} {height - m} L {m + t} {height - m}",
        f"M {width - m - t} {height - m} L {width - m} {height - m} L {width - m} {height - m - t}",
    ):
        ET.SubElement(ticks, _tag("path"), {"d": d})
    root.append(ticks)

    tree.write(path, encoding="utf-8", xml_declaration=False)


def main(argv: list[str]) -> int:
    for arg in argv[1:]:
        p = Path(arg)
        if not p.is_file():
            print(f"Skip missing file: {p}", file=sys.stderr)
            continue
        is_dark = "light" not in p.name.lower()
        clean_svg(p, dark=is_dark)
        print(f"Cleaned {p} (dark={is_dark})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
