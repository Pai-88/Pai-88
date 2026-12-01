"""Generate assets/skills-dark.svg: six disciplines shown as logos and small drawings.

Logos come from scripts/icons.json (simple-icons, CC0). Where a skill has no logo
(lab work, statistics) it is drawn as a small line illustration instead.
Motion is calm: everything draws in once, then a soft highlight drifts slowly
from item to item.

    python scripts/skills_card.py && python scripts/themes.py
"""
from __future__ import annotations

import json
import pathlib
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).resolve().parent
ICONS = json.loads((HERE / "icons.json").read_text())["icons"]

W = 1200
MARGIN, GAP = 48, 24
COLS = 3
TILE_W = (W - 2 * MARGIN - (COLS - 1) * GAP) / COLS   # ~352
TILE_H = 170
TOP = 112
STRIP_Y = TOP + 2 * TILE_H + GAP + 40
H = STRIP_Y + 120

import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fonts import SERIF, SANS, embed  # noqa: E402
ACCENTS = ["#34d399", "#2fd0b0", "#2dd4bf", "#7dd3fc", "#a5b4fc", "#a78bfa"]
INK = "#9198a1"          # resting colour of every logo and drawing
LOOP = 24.0              # seconds for the highlight to visit every item once

# hand-drawn line glyphs on a 24-unit grid: (path, dots)
DRAW = {
    "cube":   ("M12 2.5 L20.5 7.25 L20.5 16.75 L12 21.5 L3.5 16.75 L3.5 7.25 Z M3.5 7.25 L12 12 L20.5 7.25 M12 12 L12 21.5", []),
    "chip":   ("M7 7 H17 V17 H7 Z M10 10 H14 V14 H10 Z M9 7 V3.5 M12 7 V3.5 M15 7 V3.5 M9 17 V20.5 M12 17 V20.5 M15 17 V20.5 "
               "M7 9 H3.5 M7 12 H3.5 M7 15 H3.5 M17 9 H20.5 M17 12 H20.5 M17 15 H20.5", []),
    "code":   ("M8 7 L3 12 L8 17 M16 7 L21 12 L16 17 M14 4.5 L10 19.5", []),
    "net":    ("M4 7 L12 4.5 M4 7 L12 12 M4 7 L12 19.5 M4 17 L12 4.5 M4 17 L12 12 M4 17 L12 19.5 M12 4.5 L20 12 M12 12 L20 12 M12 19.5 L20 12",
               [(4, 7), (4, 17), (12, 4.5), (12, 12), (12, 19.5), (20, 12)]),
    "pulse":  ("M2 12.5 H6.5 L8.5 8 L11.5 18 L14.5 5.5 L16.5 12.5 H22", []),
    "errbar": ("M12 3.5 V20.5 M8.5 3.5 H15.5 M8.5 20.5 H15.5 M3 12 H6 M18 12 H21", [(12, 12)]),
    # electronics
    "layers": ("M3 8 L12 3.5 L21 8 L12 12.5 Z M3 12 L12 16.5 L21 12 M3 16 L12 20.5 L21 16", []),
    "opamp":  ("M7 4.5 V19.5 L19.5 12 Z M2.5 9 H7 M2.5 15 H7 M19.5 12 H22 M9 9 H11.5 M9 15 H11.5 M10.25 7.75 V10.25", []),
    "iron":   ("M3.5 20.5 L8.5 15.5 M8.5 15.5 L17 7 L19.5 9.5 L11 18 Z M17 7 L20.5 3.5 M6 21 H11", []),
    # biomedical and lab
    "emg":    ("M2 12 H5.5 L6.5 9.5 L7.5 14.5 L8.5 6.5 L9.5 17.5 L10.5 8 L11.5 16 L12.5 10 L13.5 13.5 L14.5 11.5 H22", []),
    "ppg":    ("M2 16 C 5 16, 6 6, 9 6 C 11 6, 11 11, 13 11 C 14.5 11, 15 9, 16.5 9 C 18.5 9, 18.5 16, 22 16", []),
    "eit":    ("M12 4 A8 8 0 1 1 11.99 4 Z M9.5 11 C 9.5 9, 13.5 8.5, 14.5 10.5 C 15.5 12.5, 12.5 15.5, 10.5 14.5 C 9.5 14, 9.5 12.5, 9.5 11 Z",
               [(12, 4), (17.66, 6.34), (20, 12), (17.66, 17.66), (12, 20), (6.34, 17.66), (4, 12), (6.34, 6.34)]),
    "petri":  ("M2.5 11 A9.5 4 0 1 0 21.5 11 A9.5 4 0 1 0 2.5 11 Z M2.5 11 V14 A9.5 4 0 0 0 21.5 14 V11",
               [(8, 11), (11.5, 10), (14, 12), (16.5, 10.5), (10, 12.5)]),
    "dogbone": ("M3 7.5 H8.5 V10 H15.5 V7.5 H21 V16.5 H15.5 V14 H8.5 V16.5 H3 Z", []),
    # evaluation
    "boot":   ("M3.5 20.5 H20.5 M5 20.5 V15 H8 V20.5 M8 20.5 V10 H11 V20.5 M11 20.5 V6.5 H14 V20.5 M14 20.5 V11 H17 V20.5 M17 20.5 V16 H19.5 V20.5 "
               "M6.5 3 H18 M6.5 2 V4 M18 2 V4", []),
    "roc":    ("M3.5 20.5 V3.5 M3.5 20.5 H20.5 M3.5 20.5 C 5 10, 9 6, 20.5 4.5", [(3.5, 20.5), (20.5, 4.5)]),
    "calib":  ("M3.5 20.5 V3.5 M3.5 20.5 H20.5 M3.5 20.5 L20.5 3.5", [(6.5, 17), (10, 14.5), (13, 10.5), (16.5, 7.5), (19, 4.5)]),
    "bland":  ("M3.5 20.5 V3.5 M3.5 20.5 H20.5 M3.5 12 H20.5 M3.5 7 H6 M8 7 H10.5 M12.5 7 H15 M17 7 H19.5 M3.5 17 H6 M8 17 H10.5 M12.5 17 H15 M17 17 H19.5",
               [(6, 11), (9, 13.5), (12, 10), (14.5, 12.5), (17, 11), (19, 14)]),
}

# (title, header drawing, items); an item is ("logo", icon key, label) or ("draw", glyph key, label)
TILES = [
    ("Mechanical and 3D design", "cube",
     [("logo", "autodesk", "Fusion 360"), ("logo", "dassaultsystemes", "SolidWorks"),
      ("logo", "blender", "Blender"), ("logo", "bambulab", "Bambu P1S")]),
    ("Electronics and PCB", "chip",
     [("logo", "kicad", "KiCad"), ("logo", "ltspice", "LTspice"), ("draw", "layers", "4-layer"),
      ("draw", "opamp", "Analogue"), ("draw", "iron", "SMD")]),
    ("Embedded firmware", "code",
     [("logo", "cplusplus", "C++"), ("logo", "espressif", "ESP32-S3"), ("logo", "raspberrypi", "RP2040"),
      ("logo", "platformio", "PlatformIO"), ("logo", "arduino", "Arduino")]),
    ("Machine learning and vision", "net",
     [("logo", "pytorch", "PyTorch"), ("logo", "scikitlearn", "scikit-learn"), ("logo", "opencv", "OpenCV"),
      ("logo", "onnx", "ONNX"), ("logo", "mediapipe", "MediaPipe")]),
    ("Biomedical signals and lab", "pulse",
     [("draw", "emg", "EMG"), ("draw", "ppg", "PPG"), ("draw", "eit", "Impedance"),
      ("draw", "petri", "Culture"), ("draw", "dogbone", "Tensile")]),
    ("Evaluation you can trust", "errbar",
     [("draw", "boot", "Bootstrap"), ("draw", "roc", "ROC"), ("draw", "calib", "Calibration"),
      ("draw", "bland", "Bland–Altman")]),
]
STRIP = [("python", "Python"), ("c", "C"), ("cplusplus", "C++"), ("swift", "Swift"), ("javascript", "JavaScript"),
         ("numpy", "NumPy"), ("scipy", "SciPy"), ("pandas", "pandas"), ("jupyter", "Jupyter"), ("latex", "LaTeX"),
         ("docker", "Docker"), ("linux", "Linux"), ("git", "Git"), ("githubactions", "Actions")]

n_items = sum(len(t[2]) for t in TILES) + len(STRIP)
step = LOOP / n_items
counter = 0


def spot_delay():
    global counter
    d = 2.6 + counter * step
    counter += 1
    return d


def logo(key, x, y, size, delay, accent):
    s = size / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">'
            f'<path class="logo" d="{ICONS[key]["path"]}" style="--a:{accent};animation-delay:{delay:.2f}s, {spot_delay():.2f}s"/></g>')


def drawing(key, x, y, size, delay, accent):
    s = size / 24
    path, dots = DRAW[key]
    dots_svg = "".join(f'<circle cx="{dx}" cy="{dy}" r="1.25"/>' for dx, dy in dots)
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})" class="draw" style="--a:{accent};animation-delay:{delay:.2f}s, {spot_delay():.2f}s">'
            f'<path d="{path}"/><g class="dots">{dots_svg}</g></g>')


out: list[str] = []
add = out.append
add(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Skills: mechanical and 3D design, electronics and PCB, embedded firmware, machine learning and vision, biomedical signals and lab, evaluation, and languages">
  <defs>
    <radialGradient id="auraG" cx="0.04" cy="0" r="0.5"><stop offset="0" stop-color="#10b981" stop-opacity="0.07"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>
    <radialGradient id="auraV" cx="0.98" cy="1" r="0.55"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0.08"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#34d399"/><stop offset="0.5" stop-color="#e6edf3"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
    <linearGradient id="tileG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a212b"/><stop offset="1" stop-color="#141a22"/></linearGradient>
    <linearGradient id="hi" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.14"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
    <style>
      .frame {{ fill: none; stroke: #30363d; }}
      .eyebrow {{ font: 600 13.5px {SANS}; letter-spacing: 5px; fill: #7d8590; }}
      .head {{ font: 700 30px {SERIF}; fill: url(#title); }}
      .tile {{ fill: url(#tileG); stroke: #30363d; }}
      .tTitle {{ font: 700 19px {SERIF}; fill: #e6edf3; }}
      .lab {{ font: 500 12px {SANS}; fill: #7d8590; }}
      .stripL {{ font: 600 12.5px {SANS}; letter-spacing: 5px; fill: #7d8590; }}
      .rise {{ opacity: 0; animation: rise .9s cubic-bezier(.2,.8,.2,1) forwards; }}
      .head-ico path {{ fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round;
                        stroke-dasharray: 120; stroke-dashoffset: 120; animation: drawIn 1.4s ease-out forwards; animation-delay: inherit; }}
      .head-ico circle {{ opacity: 0; animation: fade .5s ease-out forwards; animation-delay: inherit; }}
      .logo {{ fill: {INK}; opacity: 0; animation: fade .7s ease-out forwards, glowFill {LOOP}s ease-in-out infinite; }}
      .draw {{ fill: none; stroke: {INK}; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round;
               stroke-dasharray: 140; stroke-dashoffset: 140; animation: drawIn 1.6s ease-out forwards, glowStroke {LOOP}s ease-in-out infinite; }}
      .draw .dots circle {{ fill: currentColor; stroke: none; }}
      .draw {{ color: {INK}; }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(10px) }} to {{ opacity: 1; transform: none }} }}
      @keyframes drawIn {{ to {{ stroke-dashoffset: 0 }} }}
      @keyframes fade {{ to {{ opacity: 1 }} }}
      @keyframes glowFill {{ 0%, 6%, 100% {{ fill: {INK} }} 2.5% {{ fill: var(--a) }} }}
      @keyframes glowStroke {{ 0%, 6%, 100% {{ stroke: {INK}; color: {INK} }} 2.5% {{ stroke: var(--a); color: var(--a) }} }}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important }} .rise, .logo, .head-ico circle {{ opacity: 1 }}
        .draw, .head-ico path {{ stroke-dashoffset: 0 }}
      }}
    </style>
  </defs>
  <rect width="{W}" height="{H}" rx="12" fill="#0d1117"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraG)"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraV)"/>
  <rect class="frame" x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12"/>

  <g class="rise" style="animation-delay:.05s"><text class="eyebrow" x="{MARGIN}" y="54">SKILLS</text></g>
  <g class="rise" style="animation-delay:.15s"><text class="head" x="{MARGIN}" y="88">From the body to a result you can trust</text></g>
''')

for i, (title, head, items) in enumerate(TILES):
    col, row = i % COLS, i // COLS
    x = MARGIN + col * (TILE_W + GAP)
    y = TOP + row * (TILE_H + GAP)
    acc = ACCENTS[i]
    d = .3 + i * .1
    hp, hdots = DRAW[head]
    head_svg = (f'<g class="head-ico" transform="translate({x + 22:.1f} {y + 22})" style="animation-delay:{d + .2:.2f}s">'
                f'<path d="{hp}" stroke="{acc}"/>'
                + "".join(f'<circle cx="{cx}" cy="{cy}" r="1.6" fill="{acc}"/>' for cx, cy in hdots) + "</g>")
    pitch = (TILE_W - 32) / len(items)
    cells = []
    for k, (kind, key, label) in enumerate(items):
        cx = x + 16 + pitch * (k + .5)
        idelay = d + .5 + k * .08
        size = 30
        if kind == "logo":
            cells.append(logo(key, cx - size / 2, y + 76, size, idelay, acc))
        else:
            cells.append(drawing(key, cx - size / 2, y + 76, size, idelay, acc))
        cells.append(f'<text class="lab" x="{cx:.1f}" y="{y + 132}" text-anchor="middle">{escape(label)}</text>')
    add(f'''  <g class="rise" style="animation-delay:{d:.2f}s">
    <rect class="tile" x="{x:.1f}" y="{y}" width="{TILE_W:.1f}" height="{TILE_H}" rx="10"/>
    <rect x="{x + 10:.1f}" y="{y + .5}" width="{TILE_W - 20:.1f}" height="1" fill="url(#hi)"/>
    <line x1="{x + 22:.1f}" y1="{y + .5}" x2="{x + 72:.1f}" y2="{y + .5}" stroke="{acc}" stroke-width="2" stroke-linecap="round"/>
    {head_svg}
    <text class="tTitle" x="{x + 58:.1f}" y="{y + 40}">{escape(title)}</text>
    {"".join(cells)}
  </g>
''')

# languages and everyday tooling, one quiet strip
add(f'  <g class="rise" style="animation-delay:1s"><text class="stripL" x="{MARGIN}" y="{STRIP_Y}">LANGUAGES AND TOOLING</text>\n')
pitch = (W - 2 * MARGIN) / len(STRIP)
for k, (key, label) in enumerate(STRIP):
    cx = MARGIN + pitch * (k + .5)
    acc = ACCENTS[min(len(ACCENTS) - 1, int(k / len(STRIP) * len(ACCENTS)))]
    add("    " + logo(key, cx - 13, STRIP_Y + 24, 26, 1.1 + k * .05, acc) + "\n")
    add(f'    <text class="lab" x="{cx:.1f}" y="{STRIP_Y + 78}" text-anchor="middle">{escape(label)}</text>\n')
add("  </g>\n</svg>\n")

dest = HERE.parent / "assets" / "skills-dark.svg"
dest.write_text(embed("".join(out)))
print(f"wrote {dest} ({dest.stat().st_size // 1024} KB, {n_items} items, highlight step {step:.2f}s)")
