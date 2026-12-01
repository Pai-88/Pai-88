"""Generate assets/skills-dark.svg: six discipline tiles plus a languages line.

Content follows the skills list on paingheinhtet.com, grouped by discipline.
    python scripts/skills_card.py && python scripts/themes.py
"""
from __future__ import annotations

import pathlib
import textwrap
from xml.sax.saxutils import escape

W = 1200
COLS, ROWS = 3, 2
MARGIN, GAP = 48, 24
TILE_W = (W - 2 * MARGIN - (COLS - 1) * GAP) / COLS    # 352
TILE_H = 214
TOP = 128
H = TOP + ROWS * TILE_H + (ROWS - 1) * GAP + 92

SERIF = "Didot, 'Bodoni 72', 'Bodoni MT', 'Playfair Display', Georgia, serif"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"

# accent steps from green to violet across the six tiles
ACCENTS = ["#34d399", "#2fd0b0", "#2dd4bf", "#7dd3fc", "#a5b4fc", "#a78bfa"]

# icons on a 24-unit grid, drawn as strokes
ICONS = {
    "cube": "M12 2.5 L20.5 7.25 L20.5 16.75 L12 21.5 L3.5 16.75 L3.5 7.25 Z M3.5 7.25 L12 12 L20.5 7.25 M12 12 L12 21.5",
    "chip": "M7 7 H17 V17 H7 Z M10 10 H14 V14 H10 Z M9 7 V3.5 M12 7 V3.5 M15 7 V3.5 M9 17 V20.5 M12 17 V20.5 M15 17 V20.5 "
            "M7 9 H3.5 M7 12 H3.5 M7 15 H3.5 M17 9 H20.5 M17 12 H20.5 M17 15 H20.5",
    "code": "M8 7 L3 12 L8 17 M16 7 L21 12 L16 17 M14 4.5 L10 19.5",
    "net": "M4 7 L12 4.5 M4 7 L12 12 M4 7 L12 19.5 M4 17 L12 4.5 M4 17 L12 12 M4 17 L12 19.5 M12 4.5 L20 12 M12 12 L20 12 M12 19.5 L20 12",
    "pulse": "M2 12.5 H6.5 L8.5 8 L11.5 18 L14.5 5.5 L16.5 12.5 H22",
    "errbar": "M12 3.5 V20.5 M8.5 3.5 H15.5 M8.5 20.5 H15.5 M3 12 H6 M18 12 H21",
}
NODES = {"net": [(4, 7), (4, 17), (12, 4.5), (12, 12), (12, 19.5), (20, 12)], "errbar": [(12, 12)]}

TILES = [
    ("cube", "Mechanical and 3D design",
     "Printed gearboxes, cycloidal joints, robot arms, enclosures and airframes.",
     "Fusion 360 · SolidWorks · Blender · 3D printing on a Bambu P1S"),
    ("chip", "Electronics and PCB",
     "2- and 4-layer boards, analogue front ends and power stages.",
     "KiCad · SKiDL · LTspice · ngspice · SMD soldering"),
    ("code", "Embedded firmware",
     "Flight control, sensing and motor control on microcontrollers.",
     "C++ · ESP32-S3 · RP2040 · PlatformIO · FreeRTOS"),
    ("net", "Machine learning and vision",
     "Detection, tracking, uncertainty and out-of-distribution checks, RL.",
     "PyTorch · scikit-learn · OpenCV · ONNX Runtime · CoreML · MediaPipe"),
    ("pulse", "Biomedical signals and lab",
     "EMG, PPG and impedance signals, plus bench and wet-lab work.",
     "Aseptic technique · cell passaging · Instron tensile testing"),
    ("errbar", "Evaluation you can trust",
     "Every number reported with its uncertainty, and no leakage.",
     "Bootstrap CIs · DeLong · calibration · Bland–Altman · grouped CV"),
]
LANGUAGES = "Python · C · C++ · Swift · JavaScript · MATLAB · SQL"


def wrap_items(text, width, sep=" · "):
    """Wrap a dot-separated list without splitting an item or starting a line with a dot."""
    lines, cur = [], ""
    for item in text.split(sep):
        cand = item if not cur else cur + sep + item
        if cur and len(cand) > width:
            lines.append(cur)
            cur = item
        else:
            cur = cand
    return lines + [cur]


def wrap(text, width):
    return textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)


out: list[str] = []
add = out.append
add(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}" role="img" aria-label="Skills: mechanical and 3D design, electronics and PCB, embedded firmware, machine learning and vision, biomedical signals and lab, evaluation">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#11161f"/></linearGradient>
    <radialGradient id="auraG" cx="0.05" cy="0.0" r="0.55"><stop offset="0" stop-color="#10b981" stop-opacity="0.12"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>
    <radialGradient id="auraV" cx="0.98" cy="1" r="0.6"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0.15"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#34d399"/><stop offset="0.5" stop-color="#e6edf3"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.9"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
    <style>
      .frame {{ fill: none; stroke: #30363d; }}
      .eyebrow {{ font: 600 12px {SANS}; letter-spacing: 5px; fill: #7d8590; }}
      .head {{ font: 700 30px {SERIF}; fill: url(#title); }}
      .tile {{ fill: #161b22; stroke: #30363d; }}
      .tTitle {{ font: 700 20px {SERIF}; fill: #e6edf3; }}
      .tDesc {{ font: 400 13.5px {SANS}; fill: #9198a1; }}
      .tTools {{ font: 500 12.5px {SANS}; fill: #c9d1d9; letter-spacing: .2px; }}
      .rule {{ stroke: #30363d; stroke-width: 1; }}
      .langL {{ font: 600 11px {SANS}; letter-spacing: 4px; fill: #7d8590; }}
      .langV {{ font: 500 14px {SANS}; fill: #c9d1d9; letter-spacing: .5px; }}
      .rise {{ opacity: 0; animation: rise .9s cubic-bezier(.2,.8,.2,1) forwards; }}
      .icon {{ fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round;
               stroke-dasharray: 120; stroke-dashoffset: 120; animation: draw 1.4s ease-out forwards; }}
      .node {{ opacity: 0; animation: fade .4s ease-out forwards; }}
      .accent {{ stroke-width: 2; stroke-linecap: round; }}
      .sheen {{ opacity: 0; animation: sheen 6s ease-in-out infinite; }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(10px) }} to {{ opacity: 1; transform: none }} }}
      @keyframes draw {{ to {{ stroke-dashoffset: 0 }} }}
      @keyframes fade {{ to {{ opacity: 1 }} }}
      @keyframes sheen {{ 0% {{ opacity: 0; transform: translateX(0) }} 8% {{ opacity: .8 }} 22% {{ opacity: 0; transform: translateX(300px) }} 100% {{ opacity: 0; transform: translateX(300px) }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important }} .rise, .node {{ opacity: 1 }} .icon {{ stroke-dashoffset: 0 }} .sheen {{ opacity: 0 }} }}
    </style>
  </defs>
  <rect width="{W}" height="{H:.0f}" rx="12" fill="url(#bg)"/>
  <rect width="{W}" height="{H:.0f}" rx="12" fill="url(#auraG)"/>
  <rect width="{W}" height="{H:.0f}" rx="12" fill="url(#auraV)"/>
  <rect class="frame" x=".5" y=".5" width="{W - 1}" height="{H - 1:.0f}" rx="12"/>

  <g class="rise" style="animation-delay:.05s"><text class="eyebrow" x="{MARGIN}" y="52">SKILLS</text></g>
  <g class="rise" style="animation-delay:.15s"><text class="head" x="{MARGIN}" y="84">From the body to a result you can trust</text></g>
''')

for i, (icon, title, desc, tools) in enumerate(TILES):
    col, row = i % COLS, i // COLS
    x = MARGIN + col * (TILE_W + GAP)
    y = TOP + row * (TILE_H + GAP)
    acc = ACCENTS[i]
    d = .3 + i * .09
    ix, iy = x + 24, y + 26
    lines = [f'<text class="tTitle" x="{x + 24:.0f}" y="{y + 88}">{escape(title)}</text>']
    desc_lines = wrap(desc, 44)
    assert len(desc_lines) <= 2, (title, desc_lines)
    for k, ln in enumerate(desc_lines):
        lines.append(f'<text class="tDesc" x="{x + 24:.0f}" y="{y + 115 + k * 19}">{escape(ln)}</text>')
    lines.append(f'<line class="rule" x1="{x + 24:.0f}" y1="{y + 152}" x2="{x + TILE_W - 24:.0f}" y2="{y + 152}"/>')
    tool_lines = wrap_items(tools, 46)
    assert len(tool_lines) <= 2, (title, tool_lines)
    for k, ln in enumerate(tool_lines):
        lines.append(f'<text class="tTools" x="{x + 24:.0f}" y="{y + 176 + k * 19}">{escape(ln)}</text>')
    nodes = "".join(
        f'<circle class="node" cx="{ix + nx * 1.25:.1f}" cy="{iy + ny * 1.25:.1f}" r="2.3" fill="{acc}" style="animation-delay:{d + .9:.2f}s"/>'
        for nx, ny in NODES.get(icon, [])
    )
    add(f'''  <g class="rise" style="animation-delay:{d:.2f}s">
    <rect class="tile" x="{x:.0f}" y="{y}" width="{TILE_W:.0f}" height="{TILE_H}" rx="10"/>
    <line class="accent" x1="{x + 24:.0f}" y1="{y + .5}" x2="{x + 84:.0f}" y2="{y + .5}" stroke="{acc}"/>
    <g transform="translate({ix:.0f} {iy}) scale(1.25)"><path class="icon" d="{ICONS[icon]}" stroke="{acc}" style="animation-delay:{d + .2:.2f}s"/></g>
    {nodes}
    {"".join(lines)}
  </g>
''')

ly = H - 40
add(f'''  <g class="rise" style="animation-delay:.95s">
    <text class="langL" x="{MARGIN}" y="{ly:.0f}">LANGUAGES</text>
    <text class="langV" x="{MARGIN + 132}" y="{ly:.0f}">{escape(LANGUAGES)}</text>
  </g>
</svg>
''')

dest = pathlib.Path(__file__).resolve().parent.parent / "assets" / "skills-dark.svg"
dest.write_text("".join(out))
print(f"wrote {dest}")
