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
    # green and violet accents: deeper shades so they read on white
    "#34d399": "#059669",
    "#6ee7b7": "#047857",
    "#10b981": "#10b981",
    "#a78bfa": "#7c3aed",
    "#c4b5fd": "#6d28d9",
    "#8b5cf6": "#8b5cf6",
    "#1f5c47": "#a7dcc5",  # green traces
    "#4c3a85": "#cbbcf6",  # violet traces
    "#11161f": "#f6f8fa",
    "#0e4429": "#9be9a8",  # heatmap ramp (GitHub light greens)
    "#11744f": "#40c463",
    "#1a212b": "#f6f8fa",  # tile gradient
    "#141a22": "#eef1f4",
    "#c9d1d9": "#424a53",  # secondary text
    "#2dd4bf": "#0d9488",  # teal mid-accent
    "#2fd0b0": "#0f9b7a",
    "#7dd3fc": "#0284c7",
    "#a5b4fc": "#4f46e5",
}
_PATTERN = re.compile("|".join(re.escape(k) for k in DARK_TO_LIGHT), re.IGNORECASE)


def to_light(svg: str) -> str:
    return _PATTERN.sub(lambda m: DARK_TO_LIGHT[m.group(0).lower()], svg)


if __name__ == "__main__":
    assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
    same_in_both = {"website-button-dark.svg"}  # white-on-gradient pill reads on either background
    for dark in sorted(assets.glob("*-dark.svg")):
        light = dark.with_name(dark.name.replace("-dark.svg", "-light.svg"))
        text = dark.read_text()
        light.write_text(text if dark.name in same_in_both else to_light(text))
        print(f"{dark.name} -> {light.name}")
