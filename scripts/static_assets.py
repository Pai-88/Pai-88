"""Build hand-drawn assets from scripts/templates/, embedding the fonts.

    python scripts/static_assets.py && python scripts/themes.py
"""
from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fonts import SERIF, SANS, embed  # noqa: E402

for src in sorted((HERE / "templates").glob("*.svg")):
    svg = src.read_text().replace("__SERIF__", SERIF).replace("__SANS__", SANS)
    dest = HERE.parent / "assets" / src.name.replace(".svg", "-dark.svg")
    dest.write_text(embed(svg))
    print(f"wrote {dest}")
