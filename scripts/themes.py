"""Map the dark-theme SVG palette onto GitHub's light theme.

Every dark asset is authored once; its light twin is produced by swapping colours
in a single pass (so swaps never chain into each other).

    python scripts/themes.py            # regenerate assets/*-light.svg from assets/*-dark.svg
"""
from __future__ import annotations

import pathlib
import re

DARK_TO_LIGHT = {
    "#0d1117": "#ffffff",  # page background
    "#161b22": "#eff2f5",  # raised surface / empty heatmap cell
    "#21262d": "#e4e8ec",  # dot grid
    "#30363d": "#d0d7de",  # borders, level-1 cells
    "#484f58": "#afb8c1",  # traces
    "#6e7681": "#8c959f",
    "#7d8590": "#656d76",
    "#8a8f98": "#57606a",
    "#9198a1": "#59636e",
    "#9aa0a9": "#6e7781",
    "#c9ced6": "#57606a",  # primary accent
    "#dfe3e8": "#424a53",
    "#e6edf3": "#1f2328",  # main text
    "#f0f6fc": "#1f2328",
    "#ffffff": "#0d1117",  # highlights
}
_PATTERN = re.compile("|".join(re.escape(k) for k in DARK_TO_LIGHT), re.IGNORECASE)


def to_light(svg: str) -> str:
    return _PATTERN.sub(lambda m: DARK_TO_LIGHT[m.group(0).lower()], svg)


if __name__ == "__main__":
    assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
    for dark in sorted(assets.glob("*-dark.svg")):
        light = dark.with_name(dark.name.replace("-dark.svg", "-light.svg"))
        light.write_text(to_light(dark.read_text()))
        print(f"{dark.name} -> {light.name}")
