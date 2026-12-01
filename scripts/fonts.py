"""Embed subsetted web fonts into a generated SVG.

GitHub shows README images with <img>, which may not load outside fonts, so the
fonts travel inside the SVG as base64 WOFF2. Each face is cut down to the
characters the SVG actually draws, which keeps every file small.

Fonts: Playfair Display and Inter, both SIL Open Font License 1.1 (see fonts/OFL-*.txt).
Requires: fonttools, brotli.
"""
from __future__ import annotations

import base64
import html
import io
import pathlib
import re

from fontTools import subset
from fontTools.ttLib import TTFont

FONT_DIR = pathlib.Path(__file__).resolve().parent / "fonts"

SERIF = "'PHH Serif', 'Playfair Display', Didot, 'Bodoni 72', Georgia, serif"
SANS = "'PHH Sans', Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"

FACES = [  # (family, weight, style, file)
    ("PHH Serif", 700, "normal", "playfair-display-latin-700-normal.woff2"),
    ("PHH Serif", 400, "italic", "playfair-display-latin-400-italic.woff2"),
    ("PHH Sans", 500, "normal", "inter-latin-500-normal.woff2"),
    ("PHH Sans", 600, "normal", "inter-latin-600-normal.woff2"),
]


def _subset_b64(path: pathlib.Path, text: str) -> str:
    font = TTFont(path)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "lnum", "tnum"]
    opts.name_IDs = []
    opts.notdef_outline = True
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def used_text(svg: str, extra: str = "") -> str:
    chunks = re.findall(r"<text[^>]*>([^<]*)</text>", svg)
    return "".join(sorted(set(html.unescape("".join(chunks)) + extra + " ")))


def font_face_css(svg: str, extra: str = "") -> str:
    text = used_text(svg, extra)
    rules = []
    for family, weight, style, file in FACES:
        b64 = _subset_b64(FONT_DIR / file, text)
        rules.append(f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: {style}; "
                     f"src: url(data:font/woff2;base64,{b64}) format('woff2'); }}")
    return "\n      ".join(rules)


def embed(svg: str, extra: str = "") -> str:
    """Insert @font-face rules at the top of the first <style> block."""
    css = font_face_css(svg, extra)
    css += "\n      text { font-variant-numeric: lining-nums !important; font-feature-settings: \"lnum\" 1, \"kern\" 1 !important; }"
    # ambient motion shared by every card: the green and violet glows drift very slowly
    css += ("\n      .auraA { animation: auraA 22s ease-in-out infinite alternate; }"
            "\n      .auraB { animation: auraB 26s ease-in-out infinite alternate; }"
            "\n      @keyframes auraA { from { opacity: .55 } to { opacity: 1 } }"
            "\n      @keyframes auraB { from { opacity: 1 } to { opacity: .5 } }"
            "\n      @media (prefers-reduced-motion: reduce) { .auraA, .auraB { animation: none } }")
    svg = svg.replace('fill="url(#auraG)"', 'class="auraA" fill="url(#auraG)"').replace('fill="url(#auraV)"', 'class="auraB" fill="url(#auraV)"')
    return svg.replace("<style>", "<style>\n      " + css, 1)
