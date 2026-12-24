#!/usr/bin/env python3
"""Keep the pure isometric 3D contribution tower and a number-free radar chart
(removing radar scale ticks 1/10/100/1K/10K, hover numeric <title> tags,
language donut, and numeric footer counters) inside a minimalist monochrome frame.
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


def _is_radar_group(elem: ET.Element) -> bool:
    if elem.tag != _tag("g"):
        return False
    return any(
        child.tag == _tag("polygon") and child.attrib.get("class") == "radar"
        for child in elem.iter()
    )


def _strip_radar_numbers(radar_group: ET.Element) -> None:
    for child in list(radar_group):
        if child.tag == _tag("text"):
            radar_group.remove(child)

    for parent in radar_group.iter():
        for child in list(parent):
            if child.tag == _tag("title"):
                parent.remove(child)


def clean_svg(path: Path, dark: bool = True) -> None:
    tree = ET.parse(path)
    root = tree.getroot()

    width = int(float(root.attrib.get("width", "1280")))
    height = int(float(root.attrib.get("height", "850")))

    for child in list(root):
        if child.tag != _tag("g"):
            continue
        if _is_tower_group(child):
            continue
        if _is_radar_group(child):
            _strip_radar_numbers(child)
            continue
        root.remove(child)

    border_color = "#242830" if dark else "#d4d4d8"
    grid_color = "#181b21" if dark else "#ececf0"
    tick_color = "#3f444e" if dark else "#a1a1aa"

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
