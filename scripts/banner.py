"""Generate assets/banner-dark.svg: one line that travels sense -> build -> learn -> measure.

The line starts as a raw muscle signal, settles into a heartbeat, becomes a digital
clock and a circuit trace, passes through a small neural network, and ends as a
fitted curve with a confidence band and an error bar. A pulse travels the whole
line; each stage lights up as the pulse reaches it. All timings are derived from
the real arc length of the path, so the light-ups stay in sync with the pulse.

    python scripts/banner.py && python scripts/themes.py
"""
from __future__ import annotations

import math
import pathlib

W, H = 1200, 380
BASE = 292          # baseline of the signal line
DRAW_S = 3.6        # time to draw the line in
LOOP_S = 5.2        # one pulse lap
START = DRAW_S + 0.4
ACCENT_G, ACCENT_T, ACCENT_V = "#34d399", "#2dd4bf", "#a78bfa"


# ── path built from straight and cubic segments, so arc length is exact enough ──
class Path:
    def __init__(self, x, y):
        self.cmds = [f"M {x:.1f} {y:.1f}"]
        self.pts = [(x, y)]          # dense samples for length / x lookup
        self.cur = (x, y)

    def L(self, x, y):
        self.cmds.append(f"L {x:.1f} {y:.1f}")
        x0, y0 = self.cur
        for i in range(1, 9):
            t = i / 8
            self.pts.append((x0 + (x - x0) * t, y0 + (y - y0) * t))
        self.cur = (x, y)
        return self

    def C(self, x1, y1, x2, y2, x, y):
        self.cmds.append(f"C {x1:.1f} {y1:.1f} {x2:.1f} {y2:.1f} {x:.1f} {y:.1f}")
        x0, y0 = self.cur
        for i in range(1, 41):
            t = i / 40
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            self.pts.append((a * x0 + b * x1 + c * x2 + d * x, a * y0 + b * y1 + c * y2 + d * y))
        self.cur = (x, y)
        return self

    @property
    def d(self):
        return " ".join(self.cmds)

    def cumulative(self):
        acc, out = 0.0, [0.0]
        for (x0, y0), (x1, y1) in zip(self.pts, self.pts[1:]):
            acc += math.hypot(x1 - x0, y1 - y0)
            out.append(acc)
        return out

    def frac_at_x(self, x):
        """Fraction of total arc length where the path first reaches horizontal position x."""
        cum = self.cumulative()
        for (px, _), c in zip(self.pts, cum):
            if px >= x:
                return c / cum[-1]
        return 1.0


p = Path(40, BASE)

# 01 SENSE: raw surface-EMG burst (deterministic jitter), then one clean heartbeat
emg = [0, 2, -3, 5, -4, 8, -9, 13, -11, 16, -14, 12, -17, 10, -8, 9, -6, 4, -3, 2, -1, 0]
for i, a in enumerate(emg):
    p.L(48 + i * 5, BASE - a)
p.L(172, BASE)
p.C(178, BASE, 180, BASE - 7, 186, BASE - 7).C(192, BASE - 7, 194, BASE, 200, BASE)   # P wave
p.L(208, BASE).L(212, BASE + 6).L(220, BASE - 52).L(228, BASE + 16).L(234, BASE)        # QRS
p.L(246, BASE).C(254, BASE, 258, BASE - 12, 266, BASE - 12).C(274, BASE - 12, 278, BASE, 286, BASE)  # T wave
p.L(310, BASE)

# 02 BUILD: a digital clock, then a routed copper trace with 45-degree bends
hi = BASE - 18
for x in (318, 338, 358, 378):
    p.L(x, BASE).L(x, hi).L(x + 10, hi).L(x + 10, BASE)
p.L(410, BASE).L(432, BASE).L(452, BASE - 20).L(496, BASE - 20).L(516, BASE).L(560, BASE)
VIAS = [(432, BASE), (496, BASE - 20)]

# 03 LEARN: through a small network (input -> hidden -> hidden -> output)
LAYERS = [
    (604, [BASE - 30, BASE, BASE + 30]),
    (672, [BASE - 45, BASE - 15, BASE + 15, BASE + 45]),
    (740, [BASE - 30, BASE, BASE + 30]),
    (802, [BASE]),
]
p.L(604, BASE).L(672, BASE - 15).L(740, BASE).L(802, BASE).L(850, BASE)

# 04 MEASURE: a fitted curve rising to the result, which carries an error bar
p.C(930, BASE, 980, BASE - 8, 1030, BASE - 30).C(1070, BASE - 46, 1100, BASE - 52, 1124, BASE - 54)
RESULT = (1124, BASE - 54)


def fx(x):  # curve height along the measure segment, used for band and scatter
    for (px, py) in p.pts:
        if px >= x:
            return py
    return RESULT[1]


band_top = [(x, fx(x) - (4 + (x - 850) * 0.045)) for x in range(850, 1125, 5)]
band_bot = [(x, fx(x) + (4 + (x - 850) * 0.045)) for x in range(850, 1125, 5)]
band = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in band_top + band_bot[::-1]) + " Z"
scatter_dx = [(868, 3), (884, -4), (902, 5), (921, -2), (940, 6), (957, -5), (975, 3), (994, -7),
              (1012, 5), (1031, -4), (1049, 8), (1068, -6), (1086, 5), (1104, -8)]
SCATTER = [(x, fx(x) + d) for x, d in scatter_dx]

# when does the pulse reach each feature? (fraction of the lap)
F = {
    "sense": p.frac_at_x(48), "beat": p.frac_at_x(212), "build": p.frac_at_x(318),
    "via0": p.frac_at_x(432), "via1": p.frac_at_x(496),
    "learn": p.frac_at_x(604), **{f"layer{i}": p.frac_at_x(x) for i, (x, _) in enumerate(LAYERS)},
    "measure": p.frac_at_x(850), "result": 1.0,
}


def at(frac):  # absolute animation-delay so a looping effect fires as the pulse passes
    return START + frac * LOOP_S


# ── SVG ─────────────────────────────────────────────────────────────────────────
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fonts import SERIF, SANS, embed  # noqa: E402

parts: list[str] = []
add = parts.append

add(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Paing Hein Htet, biomedical engineer: sense, build, learn, measure">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#11161f"/></linearGradient>
    <radialGradient id="auraG" cx="0.08" cy="0.05" r="0.6"><stop offset="0" stop-color="#10b981" stop-opacity="0.16"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>
    <radialGradient id="auraV" cx="0.95" cy="0.95" r="0.6"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0.2"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACCENT_G}"/><stop offset="0.55" stop-color="#e6edf3"/><stop offset="1" stop-color="{ACCENT_V}"/></linearGradient>
    <linearGradient id="line" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="1130" y2="0">
      <stop offset="0" stop-color="{ACCENT_G}"/><stop offset="0.5" stop-color="{ACCENT_T}"/><stop offset="1" stop-color="{ACCENT_V}"/></linearGradient>
    <linearGradient id="rule" gradientUnits="userSpaceOnUse" x1="56" y1="0" x2="96" y2="0"><stop offset="0" stop-color="{ACCENT_G}"/><stop offset="1" stop-color="{ACCENT_V}"/></linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.6"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="bloom" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
    <clipPath id="nameClip"><text x="56" y="140" font-family="{SERIF}" font-size="62" font-weight="700" letter-spacing="1">Paing Hein Htet</text></clipPath>
    <style>
      .frame {{ fill: none; stroke: #30363d; }}
      .rise {{ opacity: 0; animation: rise 1.1s cubic-bezier(.2,.8,.2,1) forwards; }}
      .eyebrow {{ font: 600 13.5px {SANS}; letter-spacing: 5px; fill: #7d8590; }}
      .name {{ font: 700 62px {SERIF}; letter-spacing: 1px; fill: url(#name); opacity: 0; animation: fadeTo 1.1s ease-out 2.1s forwards; }}
      .nameStroke {{ font: 700 62px {SERIF}; letter-spacing: 1px; fill: none; stroke: url(#name); stroke-width: 1.1;
                     stroke-dasharray: 520; stroke-dashoffset: 520;
                     animation: draw 2.5s cubic-bezier(.45,.05,.25,1) .2s forwards, strokeOut 1s ease-out 2.7s forwards; }}
      .tag {{ font: italic 400 22px {SERIF}; fill: #9198a1; }}
      .credV {{ font: 700 19px {SERIF}; fill: #e6edf3; }}
      .credL {{ font: 500 12px {SANS}; letter-spacing: 2.5px; fill: #7d8590; }}
      .dot {{ fill: {ACCENT_V}; }}
      .ghost {{ fill: none; stroke: #21262d; stroke-width: 1; }}
      .sig {{ fill: none; stroke: url(#line); stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round;
              stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: draw {DRAW_S}s cubic-bezier(.45,.05,.25,1) .5s forwards; }}
      .comet {{ fill: none; stroke: #f0f6fc; stroke-width: 2.4; stroke-linecap: round; filter: url(#glow);
                stroke-dasharray: 26 1000; stroke-dashoffset: 26; opacity: 0;
                animation: comet {LOOP_S}s linear {START}s infinite; }}
      .cometHalo {{ fill: none; stroke: {ACCENT_T}; stroke-width: 8; stroke-linecap: round; filter: url(#bloom);
                    stroke-dasharray: 40 1000; stroke-dashoffset: 40; opacity: 0;
                    animation: cometHalo {LOOP_S}s linear {START}s infinite; }}
      .edge {{ stroke: #30363d; stroke-width: 1; opacity: 0; animation: fadeTo .6s ease-out forwards; }}
      .edgeFire {{ stroke: {ACCENT_T}; stroke-width: 1.2; opacity: 0; animation: fire {LOOP_S}s ease-out infinite; }}
      .node {{ fill: #0d1117; stroke: #6e7681; stroke-width: 1.4; opacity: 0; transform-box: fill-box; transform-origin: center;
               animation: pop .5s cubic-bezier(.2,.8,.2,1.4) forwards; }}
      .nodeFire {{ fill: {ACCENT_T}; opacity: 0; filter: url(#glow); animation: fire {LOOP_S}s ease-out infinite; }}
      .via {{ fill: #0d1117; stroke: {ACCENT_G}; stroke-width: 1.4; opacity: 0; animation: fadeTo .5s ease-out forwards; }}
      .viaFire {{ fill: {ACCENT_G}; opacity: 0; filter: url(#glow); animation: fire {LOOP_S}s ease-out infinite; }}
      .band {{ fill: {ACCENT_V}; opacity: 0; animation: fadeBand 1.2s ease-out forwards; }}
      .pt {{ fill: #9198a1; opacity: 0; animation: fadeTo .5s ease-out forwards; }}
      .err {{ stroke: #e6edf3; stroke-width: 1.4; opacity: 0; animation: fadeTo .6s ease-out forwards; }}
      .res {{ fill: {ACCENT_V}; stroke: #e6edf3; stroke-width: 1.4; opacity: 0; transform-box: fill-box; transform-origin: center;
              animation: pop .6s cubic-bezier(.2,.8,.2,1.4) forwards, breathe 2.8s ease-in-out infinite; }}
      .resFire {{ fill: none; stroke: {ACCENT_V}; stroke-width: 1.5; opacity: 0; transform-box: fill-box; transform-origin: center;
                  animation: ring {LOOP_S}s ease-out infinite; }}
      .stage {{ font: 600 12.5px {SANS}; letter-spacing: 4px; fill: #6e7681; }}
      .num {{ font: italic 400 15px {SERIF}; fill: #9198a1; }}
      .stageFire {{ animation: lit {LOOP_S}s ease-out infinite; }}
      .tick {{ stroke: #30363d; stroke-width: 1; }}
      .glint {{ animation: glint 7s ease-in-out 3.3s infinite; transform: translateX(-300px); }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(12px) }} to {{ opacity: 1; transform: none }} }}
      @keyframes draw {{ to {{ stroke-dashoffset: 0 }} }}
      @keyframes comet {{ 0% {{ stroke-dashoffset: 26; opacity: 1 }} 96% {{ opacity: 1 }} 100% {{ stroke-dashoffset: -1000; opacity: 0 }} }}
      @keyframes cometHalo {{ 0% {{ stroke-dashoffset: 40; opacity: .55 }} 96% {{ opacity: .55 }} 100% {{ stroke-dashoffset: -1000; opacity: 0 }} }}
      @keyframes fadeTo {{ to {{ opacity: 1 }} }}
      @keyframes strokeOut {{ to {{ stroke-opacity: 0 }} }}
      @keyframes fadeBand {{ to {{ opacity: .14 }} }}
      @keyframes pop {{ from {{ opacity: 0; transform: scale(.2) }} to {{ opacity: 1; transform: scale(1) }} }}
      @keyframes fire {{ 0% {{ opacity: .95 }} 18% {{ opacity: 0 }} 100% {{ opacity: 0 }} }}
      @keyframes ring {{ 0% {{ opacity: .9; transform: scale(1) }} 22% {{ opacity: 0; transform: scale(3.2) }} 100% {{ opacity: 0; transform: scale(3.2) }} }}
      @keyframes breathe {{ 0%,100% {{ filter: none }} 50% {{ filter: url(#glow) }} }}
      @keyframes lit {{ 0% {{ fill: #e6edf3 }} 22% {{ fill: #6e7681 }} 100% {{ fill: #6e7681 }} }}
      @keyframes glint {{ 0% {{ transform: translateX(-300px) }} 30%,100% {{ transform: translateX(800px) }} }}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }}
        .rise, .edge, .node, .via, .pt, .err, .res, .name {{ opacity: 1 }} .band {{ opacity: .14 }} .nameStroke {{ opacity: 0 }}
        .sig {{ stroke-dashoffset: 0 }} .comet, .cometHalo, .edgeFire, .nodeFire, .viaFire, .resFire, .glint {{ opacity: 0 }}
      }}
    </style>
  </defs>

  <rect width="{W}" height="{H}" rx="12" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraG)"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraV)"/>
  <rect class="frame" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" stroke-width="1"/>
''')

# ── text: editorial, left-aligned ──
add(f'''  <g class="rise" style="animation-delay:.1s">
    <line x1="56" y1="66" x2="96" y2="66" stroke="url(#rule)" stroke-width="1.5"/>
    <text class="eyebrow" x="110" y="70">BIOMEDICAL ENGINEERING · UCL</text>
  </g>
  <text class="nameStroke" x="56" y="140">Paing Hein Htet</text>
  <text class="name" x="56" y="140">Paing Hein Htet</text>
  <g clip-path="url(#nameClip)"><rect class="glint" x="0" y="70" width="120" height="90" fill="url(#shine)"/></g>
  <g class="rise" style="animation-delay:1.9s">
    <text class="tag" x="58" y="182">I build the hardware that listens to the body,</text>
    <text class="tag" x="58" y="210">and the models that make honest sense of it.</text>
  </g>
''')

# ── credentials, right column ──
creds = [("Kaggle bronze", "TOP 5.4% OF 10,148 TEAMS"), ("Preprint, 2026", "DUPLICATE LEAKAGE AUDIT"), ("UCL MEng", "2025 – 2029")]
for i, (v, l) in enumerate(creds):
    y = 70 + i * 52
    add(f'''  <g class="rise" style="animation-delay:{2.1 + i * .15:.2f}s">
    <rect class="dot" x="{W - 56 - 4}" y="{y - 10}" width="6" height="6" transform="rotate(45 {W - 56 - 1} {y - 7})"/>
    <text class="credV" x="{W - 72}" y="{y - 2}" text-anchor="end">{v}</text>
    <text class="credL" x="{W - 72}" y="{y + 16}" text-anchor="end">{l}</text>
  </g>
''')

# ── the line: faint full-length ghost, the drawn signal, then the travelling pulse ──
add(f'  <path class="ghost" d="{p.d}"/>\n')

# network edges (static) and their firing copies
edges, fires = [], []
for li in range(len(LAYERS) - 1):
    (x0, ys0), (x1, ys1) = LAYERS[li], LAYERS[li + 1]
    for y0 in ys0:
        for y1 in ys1:
            edges.append(f'<line class="edge" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" style="animation-delay:{.5 + DRAW_S * F[f"layer{li}"]:.2f}s"/>')
            fires.append(f'<line class="edgeFire" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" style="animation-delay:{at(F[f"layer{li}"]):.2f}s"/>')
add("  " + "\n  ".join(edges) + "\n")
add("  " + "\n  ".join(fires) + "\n")

# confidence band and scatter (measure)
add(f'  <path class="band" d="{band}" style="animation-delay:{.5 + DRAW_S * F["measure"]:.2f}s"/>\n')
for i, (x, y) in enumerate(SCATTER):
    add(f'  <circle class="pt" cx="{x}" cy="{y:.1f}" r="1.8" style="animation-delay:{.5 + DRAW_S * p.frac_at_x(x) + .1:.2f}s"/>\n')

add(f'  <path class="sig" pathLength="1000" d="{p.d}"/>\n')
add(f'  <path class="cometHalo" pathLength="1000" d="{p.d}"/>\n')
add(f'  <path class="comet" pathLength="1000" d="{p.d}"/>\n')

# vias on the copper trace
for i, (x, y) in enumerate(VIAS):
    add(f'  <circle class="via" cx="{x}" cy="{y}" r="4" style="animation-delay:{.5 + DRAW_S * F[f"via{i}"]:.2f}s"/>\n')
    add(f'  <circle class="viaFire" cx="{x}" cy="{y}" r="2.6" style="animation-delay:{at(F[f"via{i}"]):.2f}s"/>\n')

# network nodes
for li, (x, ys) in enumerate(LAYERS):
    for y in ys:
        add(f'  <circle class="node" cx="{x}" cy="{y}" r="4.2" style="animation-delay:{.5 + DRAW_S * F[f"layer{li}"]:.2f}s"/>\n')
        add(f'  <circle class="nodeFire" cx="{x}" cy="{y}" r="2.8" style="animation-delay:{at(F[f"layer{li}"]):.2f}s"/>\n')

# result with error bar
rx, ry = RESULT
d_end = .5 + DRAW_S
add(f'''  <g class="err" style="animation-delay:{d_end:.2f}s">
    <line x1="{rx}" y1="{ry - 16}" x2="{rx}" y2="{ry + 16}"/>
    <line x1="{rx - 6}" y1="{ry - 16}" x2="{rx + 6}" y2="{ry - 16}"/>
    <line x1="{rx - 6}" y1="{ry + 16}" x2="{rx + 6}" y2="{ry + 16}"/>
  </g>
  <circle class="res" cx="{rx}" cy="{ry}" r="5" style="animation-delay:{d_end:.2f}s, {d_end + .6:.2f}s"/>
  <circle class="resFire" cx="{rx}" cy="{ry}" r="5" style="animation-delay:{at(F["result"]) - .05:.2f}s"/>
''')

# stage labels, each lighting up as the pulse arrives
stages = [("01", "SENSE", 40, 310, "sense"), ("02", "BUILD", 310, 560, "build"),
          ("03", "LEARN", 560, 850, "learn"), ("04", "MEASURE", 850, 1160, "measure")]
for num, label, x0, x1, key in stages:
    cx = (x0 + x1) / 2
    add(f'''  <g class="rise" style="animation-delay:{.5 + DRAW_S * F[key]:.2f}s">
    <text class="num" x="{cx - 4:.0f}" y="356" text-anchor="end">{num}</text>
    <text class="stage stageFire" x="{cx + 4:.0f}" y="356" style="animation-delay:{at(F[key]):.2f}s">{label}</text>
  </g>
''')
for x in (310, 560, 850):
    add(f'  <line class="tick rise" x1="{x}" y1="344" x2="{x}" y2="360" style="animation-delay:{.5 + DRAW_S * p.frac_at_x(x):.2f}s"/>\n')

add("</svg>\n")

out = pathlib.Path(__file__).resolve().parent.parent / "assets" / "banner-dark.svg"
out.write_text(embed("".join(parts)))
print(f"wrote {out}  ({len(''.join(parts)) // 1024} KB)")
