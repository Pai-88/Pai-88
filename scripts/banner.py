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
import sys

PHONE = "--phone" in sys.argv
W, H = (600, 720) if PHONE else (1200, 380)
BASE = 292          # baseline of the signal line
DRAW_S = 3.6        # time to draw the line in
TRAVEL_S = 5.6      # the pulse takes this long to travel the line
LOOP_S = 9.0        # ...then rests until the lap restarts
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



# ── per-letter name layout (real glyph advances from the embedded Playfair face) ──
def _advances(text, size, tracking=1.0):
    from fontTools.ttLib import TTFont
    f = TTFont(pathlib.Path(__file__).resolve().parent / "fonts" / "playfair-display-latin-700-normal.woff2")
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    xs, x = [], 0.0
    for ch in text:
        xs.append(x)
        x += hmtx[cmap[ord(ch)]][0] * size / upm + tracking
    return xs


_letter_i = 0


def name_letters(text, x0, y):
    """One <text> per letter: fades in with the fill, hops once, then joins a soft periodic ripple."""
    global _letter_i
    out = []
    for ch, dx in zip(text, _advances(text, 74)):
        if ch != " ":
            i = _letter_i
            out.append(f'<text class="name ltr" x="{x0 + dx:.1f}" y="{y}" '
                       f'style="animation-delay:2.1s, {3.0 + i * .055:.2f}s, {9 + i * .07:.2f}s">{ch}</text>')
        _letter_i += 1
    return "\n  ".join(out)


def name_stroke(text, x0, y):
    """The outline that writes itself first, placed letter by letter to match the fill exactly."""
    return "".join(f'<text class="nameStroke" x="{x0 + dx:.1f}" y="{y}">{ch}</text>'
                   for ch, dx in zip(text, _advances(text, 74)) if ch != " ")

# ── engineering line-art lurking in the background (very faint, very slow) ──
def _gear(cx, cy, r, teeth, depth=5):
    pts = []
    for k in range(teeth * 4):
        a = 2 * math.pi * k / (teeth * 4)
        rr = r + (depth if k % 4 in (1, 2) else 0)
        pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}")
    hub = f"M {cx + r * .32:.1f} {cy} A {r * .32:.1f} {r * .32:.1f} 0 1 1 {cx + r * .32:.1f} {cy - .01:.2f} Z"
    spokes = " ".join(f"M {cx + r * .32 * math.cos(a):.1f} {cy + r * .32 * math.sin(a):.1f} L {cx + r * .8 * math.cos(a):.1f} {cy + r * .8 * math.sin(a):.1f}"
                      for a in [k * math.pi / 3 for k in range(6)])
    return "M " + " L ".join(pts) + " Z " + hub + " " + spokes


def lurk(anchor):
    """anchor: dict of positions for each sketch in this layout."""
    g = []
    gx, gy, gr = anchor["gear"]
    g2r = gr * 0.58
    teeth1, teeth2 = 14, 8                               # 14:8 mesh, so speeds keep the true ratio
    g2x, g2y = gx + (gr + g2r + 4) * math.cos(-.75), gy + (gr + g2r + 4) * math.sin(-.75)
    g.append(f'<path class="lk spin" style="animation-duration:56s" d="{_gear(gx, gy, gr, teeth1)}"/>')
    g.append(f'<path class="lk spin rev" style="animation-duration:{56 * teeth2 / teeth1:.1f}s" d="{_gear(g2x, g2y, g2r, teeth2, 4)}"/>')
    cx, cy, cs = anchor["cube"]
    h = cs * .866
    cube = (f"M {cx} {cy - cs} L {cx + h} {cy - cs / 2} L {cx + h} {cy + cs / 2} L {cx} {cy + cs} L {cx - h} {cy + cs / 2} L {cx - h} {cy - cs / 2} Z "
            f"M {cx - h} {cy - cs / 2} L {cx} {cy} L {cx + h} {cy - cs / 2} M {cx} {cy} L {cx} {cy + cs}")
    g.append(f'<path class="lk spin" style="animation-duration:70s" d="{cube}"/>')
    dx, dy, ds = anchor["drone"]
    arms = " ".join(f"M {dx} {dy} L {dx + ds * sx} {dy + ds * sy}" for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)))
    g.append(f'<path class="lk" d="M {dx - 7} {dy - 7} H {dx + 7} V {dy + 7} H {dx - 7} Z {arms}"/>')
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        px, py = dx + ds * sx, dy + ds * sy
        g.append(f'<circle class="lk" cx="{px}" cy="{py}" r="{ds * .55:.1f}"/>')
        g.append(f'<path class="lk spin" style="animation-duration:{9 if sx * sy > 0 else 11}s" d="M {px - ds * .5:.1f} {py} L {px + ds * .5:.1f} {py}"/>')
    ax, ay, aw = anchor["airfoil"]
    foil = f"M {ax} {ay} C {ax + aw * .1} {ay - aw * .16}, {ax + aw * .5} {ay - aw * .14}, {ax + aw} {ay} C {ax + aw * .5} {ay + aw * .05}, {ax + aw * .1} {ay + aw * .06}, {ax} {ay} Z"
    g.append(f'<path class="lk" d="{foil}"/>')
    for k, off in enumerate((-.34, -.2, .16, .3)):
        yy = ay + aw * off
        bend = -aw * .1 if off < 0 else aw * .04
        g.append(f'<path class="lk stream" style="animation-delay:{-k * 1.3:.1f}s" d="M {ax - aw * .35:.1f} {yy:.1f} C {ax + aw * .2:.1f} {yy + bend:.1f}, {ax + aw * .8:.1f} {yy + bend:.1f}, {ax + aw * 1.35:.1f} {yy:.1f}"/>')
    for k, tr in enumerate(anchor["traces"]):
        g.append(f'<path class="lk trace" style="animation-delay:{-k * 4:.0f}s" d="{tr}"/>')
    for vx, vy in anchor["vias"]:
        g.append(f'<circle class="lk" cx="{vx}" cy="{vy}" r="3"/>')
    ox, oy = anchor["opamp"]
    g.append(f'<path class="lk" d="M {ox} {oy - 14} V {oy + 14} L {ox + 24} {oy} Z M {ox - 10} {oy - 7} H {ox} M {ox - 10} {oy + 7} H {ox} M {ox + 24} {oy} H {ox + 34} '
             f'M {ox + 34} {oy} L {ox + 37} {oy - 5} L {ox + 42} {oy + 5} L {ox + 47} {oy - 5} L {ox + 52} {oy + 5} L {ox + 55} {oy} H {ox + 64}"/>')
    return '  <g class="lurk">\n    ' + "\n    ".join(g) + "\n  </g>\n"


if PHONE:
    LURK = lurk({"gear": (470, 150, 40), "cube": (520, 430, 24), "drone": (500, 300, 26), "airfoil": (430, 560, 110),
                 "traces": ["M 600 40 H 520 L 500 60 H 430", "M 600 236 H 560 L 540 256 H 470"], "vias": [(430, 60), (470, 256)],
                 "opamp": (420, 380)})
else:
    LURK = lurk({"gear": (720, 168, 44), "cube": (900, 64, 22), "drone": (640, 74, 22), "airfoil": (790, 228, 70),
                 "traces": ["M 600 18 H 700 L 716 34 H 860", "M 980 236 H 920 L 904 220 H 860", "M 560 236 H 600 L 616 252 H 660"],
                 "vias": [(860, 34), (860, 220), (660, 252)], "opamp": (900, 140)})

def at(frac):  # absolute animation-delay so a looping effect fires as the pulse passes
    return START + frac * TRAVEL_S


# ── SVG ─────────────────────────────────────────────────────────────────────────
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fonts import SERIF, SANS, embed  # noqa: E402

parts: list[str] = []
import random as _r
_r.seed(11)
MOTES = "".join(
    f'  <circle class="mote" cx="{_r.uniform(.04, .96) * W:.0f}" cy="{_r.uniform(.35, .98) * H:.0f}" r="{_r.uniform(1, 2.4):.1f}" '
    f'fill="{_r.choice([ACCENT_G, ACCENT_T, ACCENT_V])}" style="--o:{_r.uniform(.18, .4):.2f};animation-duration:{_r.uniform(16, 28):.1f}s;animation-delay:{-_r.uniform(0, 28):.1f}s"/>\n'
    for _ in range(12))
NX0, NX1, NSHIFT = (26, 400, 80) if PHONE else (54, 600, 120)
_clip = '<text x="{x}" y="{y}" font-family="{f}" font-size="74" font-weight="700" letter-spacing="1">{t}</text>'
NAME_CLIP = ("".join(_clip.format(x=26, y=y, f=SERIF, t=t) for t, y in [("Paing", 132), ("Hein Htet", 214)]) if PHONE
             else _clip.format(x=54, y=146, f=SERIF, t="Paing Hein Htet"))
add = parts.append

add(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Paing Hein Htet, biomedical engineer: sense, build, learn, measure">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#11161f"/></linearGradient>
    <radialGradient id="auraG" cx="0.08" cy="0.05" r="0.6"><stop offset="0" stop-color="#10b981" stop-opacity="0.16"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>
    <radialGradient id="auraV" cx="0.95" cy="0.95" r="0.6"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0.2"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <linearGradient id="name" gradientUnits="userSpaceOnUse" x1="{NX0}" y1="0" x2="{NX1}" y2="0" spreadMethod="reflect"><animateTransform attributeName="gradientTransform" type="translate" values="0 0; {NSHIFT} 0; 0 0" dur="18s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1; .45 0 .55 1"/><stop offset="0" stop-color="{ACCENT_G}"/><stop offset="0.55" stop-color="#e6edf3"/><stop offset="1" stop-color="{ACCENT_V}"/></linearGradient>
    <linearGradient id="line" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="1130" y2="0">
      <stop offset="0" stop-color="{ACCENT_G}"/><stop offset="0.5" stop-color="{ACCENT_T}"/><stop offset="1" stop-color="{ACCENT_V}"/></linearGradient>
    <linearGradient id="rule" gradientUnits="userSpaceOnUse" x1="56" y1="0" x2="96" y2="0"><stop offset="0" stop-color="{ACCENT_G}"/><stop offset="1" stop-color="{ACCENT_V}"/></linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.4"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="bloom" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
    <clipPath id="nameClip">{NAME_CLIP}</clipPath>
    <style>
      .frame {{ fill: none; stroke: #30363d; }}
      .rise {{ opacity: 0; animation: rise 1.1s cubic-bezier(.2,.8,.2,1) forwards; }}
      .eyebrow {{ font: 600 16px {SANS}; letter-spacing: 5px; fill: #7d8590; }}
      .name {{ font: 700 74px {SERIF}; fill: url(#name); opacity: 0; transform-box: fill-box; transform-origin: 50% 100%;
               animation: fadeTo 1.1s ease-out forwards, hop .9s cubic-bezier(.3,1.6,.5,1) both, ripple 14s ease-in-out infinite; }}
      .nameStroke {{ font: 700 74px {SERIF}; fill: none; stroke: url(#name); stroke-width: 1.1;
                     stroke-dasharray: 520; stroke-dashoffset: 520;
                     animation: draw 2.5s cubic-bezier(.45,.05,.25,1) .2s forwards, strokeOut .6s ease-out 2.2s forwards; }}
      .tag {{ font: italic 400 26px {SERIF}; fill: #9198a1; }}
      .credV {{ font: 700 23px {SERIF}; fill: #e6edf3; }}
      .pCredL {{ font: 500 15px {SANS}; letter-spacing: 2px; fill: #7d8590; }}
      .credL {{ font: 500 13.5px {SANS}; letter-spacing: 2.5px; fill: #7d8590; }}
      .dot {{ fill: {ACCENT_V}; transform-box: fill-box; transform-origin: center; animation: twinkle 9s ease-in-out infinite; }}
      .spark {{ fill: #e6edf3; opacity: 0; filter: url(#glow); animation: spark {LOOP_S}s cubic-bezier(.2,.7,.3,1) infinite; }}
      .beatRing {{ fill: none; stroke: {ACCENT_G}; stroke-width: 1.4; opacity: 0; transform-box: fill-box; transform-origin: center; animation: ring {LOOP_S}s ease-out infinite; }}
      .mote {{ opacity: 0; animation: mote linear infinite; }}
      .lurk {{ opacity: 0; animation: fadeTo 3s ease-out 1.2s forwards; }}
      .lk {{ fill: none; stroke: {ACCENT_T}; stroke-opacity: .13; stroke-width: 1.1; stroke-linecap: round; stroke-linejoin: round; }}
      .spin {{ transform-box: fill-box; transform-origin: center; animation: spin linear infinite; }}
      .rev {{ animation-direction: reverse; }}
      .stream {{ stroke-dasharray: 6 10; animation: stream 3.5s linear infinite; }}
      .lk.trace {{ stroke-dasharray: 220; stroke-dashoffset: 220; animation: traceLoop 16s ease-in-out infinite; }}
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
      .pStage {{ font: 600 17px {SANS}; letter-spacing: 3px; fill: #6e7681; }}
      .pNum {{ font: italic 400 19px {SERIF}; fill: #9198a1; }}
      .stage {{ font: 600 15.5px {SANS}; letter-spacing: 4px; fill: #6e7681; }}
      .num {{ font: italic 400 18px {SERIF}; fill: #9198a1; }}
      .stageFire {{ animation: lit {LOOP_S}s ease-out infinite; }}
      .tick {{ stroke: #30363d; stroke-width: 1; }}
      .glint {{ animation: glint 12s cubic-bezier(.45,0,.2,1) 3.3s infinite; transform: translateX(-300px); }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(12px) }} to {{ opacity: 1; transform: none }} }}
      @keyframes draw {{ to {{ stroke-dashoffset: 0 }} }}
      @keyframes comet {{ 0% {{ stroke-dashoffset: 26; opacity: 0 }} 3% {{ opacity: 1 }} {100 * TRAVEL_S / LOOP_S - 4:.1f}% {{ opacity: 1 }} {100 * TRAVEL_S / LOOP_S:.1f}% {{ stroke-dashoffset: -1000; opacity: 0 }} 100% {{ stroke-dashoffset: -1000; opacity: 0 }} }}
      @keyframes cometHalo {{ 0% {{ stroke-dashoffset: 40; opacity: 0 }} 3% {{ opacity: .4 }} {100 * TRAVEL_S / LOOP_S - 4:.1f}% {{ opacity: .4 }} {100 * TRAVEL_S / LOOP_S:.1f}% {{ stroke-dashoffset: -1000; opacity: 0 }} 100% {{ stroke-dashoffset: -1000; opacity: 0 }} }}
      @keyframes fadeTo {{ to {{ opacity: 1 }} }}
      @keyframes spin {{ to {{ transform: rotate(360deg) }} }}
      @keyframes stream {{ to {{ stroke-dashoffset: -32 }} }}
      @keyframes traceLoop {{ 0% {{ stroke-dashoffset: 220 }} 35%, 70% {{ stroke-dashoffset: 0 }} 100% {{ stroke-dashoffset: -220 }} }}
      @keyframes hop {{ 0% {{ transform: none }} 35% {{ transform: translateY(-9px) scale(1.04) }} 70% {{ transform: translateY(1px) }} 100% {{ transform: none }} }}
      @keyframes ripple {{ 0%, 6%, 100% {{ transform: none }} 3% {{ transform: translateY(-3px) }} }}
      @keyframes twinkle {{ 0%, 88%, 100% {{ transform: rotate(0) scale(1); opacity: 1 }} 93% {{ transform: rotate(90deg) scale(1.6); opacity: .7 }} }}
      @keyframes spark {{ 0% {{ offset-distance: 0%; opacity: 0 }} 1% {{ opacity: 1 }} 10% {{ offset-distance: 100%; opacity: 0 }} 100% {{ offset-distance: 100%; opacity: 0 }} }}
      @keyframes mote {{ 0% {{ transform: translateY(0); opacity: 0 }} 15% {{ opacity: var(--o) }} 85% {{ opacity: var(--o) }} 100% {{ transform: translateY(-90px); opacity: 0 }} }}
      @keyframes strokeOut {{ to {{ stroke-opacity: 0 }} }}
      @keyframes fadeBand {{ to {{ opacity: .14 }} }}
      @keyframes pop {{ from {{ opacity: 0; transform: scale(.2) }} to {{ opacity: 1; transform: scale(1) }} }}
      @keyframes fire {{ 0% {{ opacity: .95 }} 18% {{ opacity: 0 }} 100% {{ opacity: 0 }} }}
      @keyframes ring {{ 0% {{ opacity: .9; transform: scale(1) }} 22% {{ opacity: 0; transform: scale(3.2) }} 100% {{ opacity: 0; transform: scale(3.2) }} }}
      @keyframes breathe {{ 0%,100% {{ filter: none }} 50% {{ filter: url(#glow) }} }}
      @keyframes lit {{ 0% {{ fill: #e6edf3 }} 22% {{ fill: #6e7681 }} 100% {{ fill: #6e7681 }} }}
      @keyframes glint {{ 0% {{ transform: translateX(-300px) }} 22%,100% {{ transform: translateX(800px) }} }}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }}
        .rise, .edge, .node, .via, .pt, .err, .res, .name {{ opacity: 1 }} .spark, .beatRing, .mote {{ opacity: 0 }} .lurk {{ opacity: 1 }} .lk.trace {{ stroke-dashoffset: 0 }} .band {{ opacity: .14 }} .nameStroke {{ opacity: 0 }}
        .sig {{ stroke-dashoffset: 0 }} .comet, .cometHalo, .edgeFire, .nodeFire, .viaFire, .resFire, .glint {{ opacity: 0 }}
      }}
    </style>
  </defs>

  <rect width="{W}" height="{H}" rx="12" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraG)"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraV)"/>
  <rect class="frame" x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" stroke-width="1"/>
{LURK}{MOTES}''')

if PHONE:
    # ── phone: stacked text block ──
    NAME_LINES = [("Paing", 132), ("Hein Htet", 214)]
    add(f'''  <g class="rise" style="animation-delay:.1s">
        <line x1="30" y1="58" x2="64" y2="58" stroke="url(#rule)" stroke-width="1.5"/>
        <text class="eyebrow" x="76" y="63">BIOMEDICAL ENGINEERING · UCL</text>
      </g>
    ''' + "".join("  " + name_stroke(t, 26, y) + "\n  " + name_letters(t, 26, y) + "\n" for t, y in NAME_LINES) + f'''  <g clip-path="url(#nameClip)"><rect class="glint" x="0" y="60" width="120" height="180" fill="url(#shine)"/></g>
      <g class="rise" style="animation-delay:1.9s">
        <text class="tag" x="28" y="268">I build the hardware that listens</text>
        <text class="tag" x="28" y="302">to the body, and the models that</text>
        <text class="tag" x="28" y="336">make honest sense of it.</text>
      </g>
    ''')
    creds = [("Kaggle bronze", "TOP 5.4% OF 10,148 TEAMS"), ("Preprint, 2026", "DUPLICATE LEAKAGE AUDIT"), ("UCL MEng", "2025 – 2029")]
    for i, (v, l) in enumerate(creds):
        y = 398 + i * 56
        add(f'''  <g class="rise" style="animation-delay:{2.1 + i * .15:.2f}s">
        <g transform="rotate(45 31.5 {y - 7.5})"><rect class="dot" x="28" y="{y - 11}" width="7" height="7" style="animation-delay:{4 + i * 3:.1f}s"/></g>
        <text class="credV" x="48" y="{y}">{v}</text>
        <text class="credL pCredL" x="48" y="{y + 22}">{l}</text>
      </g>
    ''')

else:
    # ── text: editorial, left-aligned ──
    add(f'''  <g class="rise" style="animation-delay:.1s">
        <line x1="56" y1="66" x2="96" y2="66" stroke="url(#rule)" stroke-width="1.5"/>
        <text class="eyebrow" x="110" y="70">BIOMEDICAL ENGINEERING · UCL</text>
      </g>
      {name_stroke("Paing Hein Htet", 54, 146)}
      {name_letters("Paing Hein Htet", 54, 146)}
      <g clip-path="url(#nameClip)"><rect class="glint" x="0" y="70" width="120" height="90" fill="url(#shine)"/></g>
      <g class="rise" style="animation-delay:1.9s">
        <text class="tag" x="57" y="190">I build the hardware that listens to the body,</text>
        <text class="tag" x="57" y="222">and the models that make honest sense of it.</text>
      </g>
    ''')

    # ── credentials, right column ──
    creds = [("Kaggle bronze", "TOP 5.4% OF 10,148 TEAMS"), ("Preprint, 2026", "DUPLICATE LEAKAGE AUDIT"), ("UCL MEng", "2025 – 2029")]
    for i, (v, l) in enumerate(creds):
        y = 72 + i * 58
        add(f'''  <g class="rise" style="animation-delay:{2.1 + i * .15:.2f}s">
        <g transform="rotate(45 {W - 56 - 1} {y - 7})"><rect class="dot" x="{W - 56 - 4}" y="{y - 10}" width="6" height="6" style="animation-delay:{4 + i * 3:.1f}s"/></g>
        <text class="credV" x="{W - 72}" y="{y - 2}" text-anchor="end">{v}</text>
        <text class="credL" x="{W - 72}" y="{y + 18}" text-anchor="end">{l}</text>
      </g>
    ''')

# ── the line: faint full-length ghost, the drawn signal, then the travelling pulse ──
LINE_S, LINE_TX, LINE_TY = (0.5, 8, 455) if PHONE else (1, 0, 0)
add(f'  <g transform="translate({LINE_TX} {LINE_TY}) scale({LINE_S})">\n')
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
{"".join(f'  <circle class="spark" r="1.8" style="offset-path: path(\'M {rx} {ry} L {rx + 26 * math.cos(a):.1f} {ry + 26 * math.sin(a):.1f}\'); animation-delay:{at(F["result"]):.2f}s"/>\n' for a in [k * math.pi / 4 + .3 for k in range(8)])}
  <circle class="beatRing" cx="220" cy="{BASE - 52}" r="6" style="animation-delay:{at(F["beat"]) + .1:.2f}s"/>
''')

add("  </g>\n")
if PHONE:
    stages = [("01", "SENSE", 40, 310, "sense"), ("02", "BUILD", 310, 560, "build"),
              ("03", "LEARN", 560, 850, "learn"), ("04", "MEASURE", 850, 1160, "measure")]
    for num, label, x0, x1, key in stages:
        cx = LINE_TX + LINE_S * (x0 + x1) / 2
        add(f'''  <g class="rise" style="animation-delay:{.5 + DRAW_S * F[key]:.2f}s">
    <text class="num pNum" x="{cx:.0f}" y="666" text-anchor="middle">{num}</text>
    <text class="stage pStage stageFire" x="{cx:.0f}" y="690" text-anchor="middle" style="animation-delay:{at(F[key]):.2f}s">{label}</text>
  </g>
''')
    for x in (310, 560, 850):
        add(f'  <line class="tick rise" x1="{LINE_TX + LINE_S * x:.0f}" y1="650" x2="{LINE_TX + LINE_S * x:.0f}" y2="694" style="animation-delay:{.5 + DRAW_S * p.frac_at_x(x):.2f}s"/>\n')
else:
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

out = pathlib.Path(__file__).resolve().parent.parent / "assets" / ("banner-phone-dark.svg" if PHONE else "banner-dark.svg")
out.write_text(embed("".join(parts)))
print(f"wrote {out}  ({len(''.join(parts)) // 1024} KB)")
