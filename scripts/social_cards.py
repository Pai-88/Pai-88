"""Social preview cards (1280 x 640) for each project repository, in the profile banner's style.

    python scripts/social_cards.py OUT_DIR     # writes <repo>.svg; render to PNG with any browser
GitHub: repository Settings > General > Social preview > Edit > Upload an image.
"""
from __future__ import annotations

import math
import pathlib
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fonts import SERIF, SANS, embed  # noqa: E402
import gears as G  # noqa: E402

W, H = 1280, 640
CX, CY = 975, 318                      # centre of the drawing on the right
G_, T_, V_ = "#34d399", "#2dd4bf", "#a78bfa"


def circ(x, y, r):
    return f"M {x + r:.1f} {y:.1f} A {r:.1f} {r:.1f} 0 1 1 {x + r:.1f} {y - .01:.2f} Z"


def art_drone():
    d = [f"M {-34} {-40} H 34 V 40 H -34 Z"]
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        mx, my = 120 * sx, 100 * sy
        d += [circ(mx, my, 66), circ(mx, my, 58), f"M {34 * sx} {40 * sy} L {mx - 58 * sx * .7:.0f} {my - 58 * sy * .7:.0f}", circ(mx, my, 10)]
        d.append(f"M {mx - 52} {my + 8} L {mx + 52} {my - 8}")
    return d, [circ(0, -24, 9)]


def art_gears():
    def path(pts):
        return "M " + " L ".join(f"{x * 1.75:.1f} {y * 1.75:.1f}" for x, y in pts) + " Z"
    rim = G.M * G.R / 2 + 1.25 * G.M + 6
    d = [path(G.outline(G.R, .0234, internal=True)), circ(0, 0, rim * 1.75)]
    for (cx, cy), ap in zip(G.planet_centres(), [.0693, .075, .075]):
        d += [path(G.outline(G.P, ap, cx=cx, cy=cy)), circ(cx * 1.75, cy * 1.75, 5)]
    d.append(f"M {rim * 1.75:.1f} 0 H {rim * 1.75 + 26:.1f} M {rim * 1.75 + 26:.1f} -9 V 9")
    return d, [path(G.outline(G.S, 0)), circ(0, 0, 5)]


def art_pallor():
    d, a = [], []
    for k in range(9):
        x, y = -190 + (k % 3) * 130, -190 + (k // 3) * 130
        d.append(f"M {x} {y} h 110 v 110 h -110 Z")
        d.append(f"M {x + 14} {y + 55} C {x + 34} {y + 28}, {x + 76} {y + 28}, {x + 96} {y + 55} C {x + 76} {y + 82}, {x + 34} {y + 82}, {x + 14} {y + 55} Z")
        (a if k in (1, 4, 5) else d).append(f"M {x + 28} {y + 64} C {x + 44} {y + 76}, {x + 66} {y + 76}, {x + 82} {y + 64}")
    a.append("M -80 -135 C -40 -175, 40 -175, 70 -135")                        # duplicates linked
    return d, a


def art_tt():
    d = ["M -230 150 L 230 150 L 150 10 L -150 10 Z", "M 0 150 L 0 10 M -190 80 L 190 80", "M -190 80 L -190 50 L 190 50 L 190 80"]
    a = ["M -205 125 C -130 -110, -20 -100, 60 70 C 95 -20, 150 -40, 205 -10", "M 60 70 L 120 18 M 104 18 H 120 V 34", "M 136 6 V 40 M 128 6 H 144 M 128 40 H 144"]
    return d, a


def art_watch():
    d = ["M -110 -170 h 220 a 40 40 0 0 1 40 40 v 260 a 40 40 0 0 1 -40 40 h -220 a 40 40 0 0 1 -40 -40 v -260 a 40 40 0 0 1 40 -40 Z",
         "M -70 -170 V -240 H 70 V -170 M -70 170 V 240 H 70 V 170", "M 150 -30 h 18 v 50 h -18"]
    band = "M -120 -10 C -60 -30, 0 -30, 120 -10 L 120 50 C 0 30, -60 30, -120 50 Z"
    line = "M -120 20 L -80 18 L -60 22 L -40 16 L -20 20 L 0 -40 L 20 -60 L 40 -30 L 60 -70 L 80 -50 L 120 -80"
    return d + [band], [line]


def art_emg():
    burst = "M -230 -120 " + " ".join(f"L {-230 + i * 9} {-120 + (((i * 37) % 11) - 5) * (6 if 10 < i < 38 else 1):.0f}" for i in range(52))
    pcb = ["M -150 30 h 300 v 170 h -300 Z", "M -110 70 h 60 v 50 h -60 Z", "M 20 60 h 90 v 90 h -90 Z",
           "M -50 95 H 20 M -50 80 H -10 L 5 70 H 20 M 110 100 H 150", circ(-125, 180, 6), circ(125, 50, 6)]
    return [burst] + pcb, ["M -230 -120 C -170 -120, -150 -170, -100 -170 C -40 -170, -20 -120, 238 -120"]


def art_gripper():
    d = ["M -200 200 H 0 M -150 200 V 170 H -50 V 200", "M -100 170 L -100 60", "M -100 60 L 40 -40", "M 40 -40 L 150 10",
         circ(-100, 60, 14), circ(40, -40, 14), circ(150, 10, 12), "M 150 10 L 200 -30 M 150 10 L 205 40"]
    hand = [circ(x, y, 4) for x, y in ((-230, -190), (-210, -215), (-180, -225), (-150, -215), (-130, -190), (-195, -160), (-165, -150), (-180, -110))]
    return d, hand + ["M -230 -190 L -180 -110 L -130 -190 M -210 -215 L -195 -160 L -180 -110 M -150 -215 L -165 -150 L -180 -110"]


def art_wave():
    wave = "M -240 -110 " + " ".join(f"L {-240 + i * 6} {-110 + 50 * math.sin(i * .21) + 22 * math.sin(i * .63 + 1) + 10 * math.sin(i * 1.3):.1f}" for i in range(81))
    bars = [f"M {-220 + k * 34} 200 V {200 - h}" for k, h in enumerate((30, 150, 40, 95, 25, 60, 18, 40, 12, 22, 8, 14, 6))]
    return [wave, "M -240 200 H 240"], bars


def art_recall():
    d = ["M -170 -150 h 300 a 18 18 0 0 1 18 18 v 200 a 18 18 0 0 1 -18 18 h -300 a 18 18 0 0 1 -18 -18 v -200 a 18 18 0 0 1 18 -18 Z",
         "M -130 -110 h 300 a 18 18 0 0 1 18 18 v 200 a 18 18 0 0 1 -18 18 h -300 a 18 18 0 0 1 -18 -18 v -200 a 18 18 0 0 1 18 -18 Z",
         "M -95 -50 H 120 M -95 -10 H 160 M -95 30 H 90"]
    return d, ["M -100 75 l 12 12 l 24 -28", "M -40 75 l 12 12 l 24 -28", "M 20 70 l 22 22 M 42 70 l -22 22"]


def art_peptide():
    helix = []
    for k in range(2):
        pts = [f"{-230 + i * 6} {-60 + 70 * math.sin(i * .19 + k * math.pi):.1f}" for i in range(80)]
        helix.append("M " + " L ".join(pts))
    rungs = [f"M {-230 + i * 6} {-60 + 70 * math.sin(i * .19):.1f} L {-230 + i * 6} {-60 - 70 * math.sin(i * .19):.1f}" for i in range(4, 80, 8)]
    bars = ["M -120 230 V 75", "M -40 230 V 132", "M 40 230 V 155", "M 120 230 V 158", "M -170 230 H 170"]
    return helix + rungs[:0] + bars[1:], rungs + [bars[0]]


CARDS = {
    "pursuit-drone": ("PURSUIT-1", "Indoor person-following quadcopter with the whole follow loop on board.",
                      ["128 g", "ESP32-S3 + MaixCAM", "OpenFOAM · CalculiX"], art_drone),
    "crank-charger": ("Crank Charger", "Hand-crank phone charger with a printed star-drive gearbox.",
                      ["91 : 17 = 5.35 : 1", "NEMA23 alternator", "≈10 W predicted"], art_gears),
    "pallor-hb": ("PallorHb", "Anaemia screening from eyelid photographs, and an audit of its benchmark.",
                  ["710 → 383 photos", "+0.176 AUROC", "Preprint"], art_pallor),
    "tt-scout": ("TT-Scout", "Table tennis match analysis from one phone video.",
                 ["3D shot speed ± error", "Points and winners", "Pose"], art_tt),
    "watch-sentinel": ("Watch Sentinel", "Illness early warning from Apple Watch data.",
                       ["HealthKit exporter", "Personal robust baseline", "SwiftUI"], art_watch),
    "emg-robotic-hand": ("EMG Front End", "Surface-EMG amplifier and RP2040 firmware for proportional grip.",
                         ["Own KiCad PCB", "Gain ≈ 330", "RP2040"], art_emg),
    "gripper": ("Gripper", "Control software for a 4-DOF arm: hand-tracking teleop and visual servoing.",
                ["Pi 5 + ESP32", "MediaPipe", "100 tests"], art_gripper),
    "wave-lab-analyzer": ("Wave Lab", "Real-time harmonic analyser that runs in the browser.",
                          ["Live FFT", "Resynthesis", "Web Audio"], art_wave),
    "as-cards": ("Recall", "Offline flashcards for AQA AS Biology and Chemistry, with on-device ML.",
                 ["1,208 cards", "Auto-marker", "FSRS scheduling"], art_recall),
    "peptide-hla-stability": ("Unseen Alleles", "Do protein foundation models help predict peptide–HLA stability?",
                              ["0.265 vs 0.164", "21 folds", "Team of 4"], art_peptide),
}


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def card(repo, title, tagline, chips, art):
    dim, acc = art()
    title_size = 92 if len(title) <= 10 else 76
    tag = "".join(f'<text class="tag" x="80" y="{318 + i * 46}">{escape(l)}</text>' for i, l in enumerate(wrap(tagline, 34)))
    chip_svg, x = [], 80
    for c in chips:
        w = 26 + len(c) * 12.2
        chip_svg.append(f'<rect class="chip" x="{x:.0f}" y="452" width="{w:.0f}" height="46" rx="23"/>'
                        f'<text class="chipT" x="{x + w / 2:.0f}" y="482" text-anchor="middle">{escape(c)}</text>')
        x += w + 14
    body = "".join(f'<path class="d" d="{p}"/>' for p in dim) + "".join(f'<path class="a" d="{p}"/>' for p in acc)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <radialGradient id="ag" cx="0.05" cy="0" r="0.7"><stop offset="0" stop-color="#10b981" stop-opacity=".2"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>
    <radialGradient id="av" cx="1" cy="1" r="0.7"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".24"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="80" y1="0" x2="640" y2="0"><stop offset="0" stop-color="{G_}"/><stop offset=".55" stop-color="#e6edf3"/><stop offset="1" stop-color="{V_}"/></linearGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{G_}"/><stop offset="1" stop-color="{V_}"/></linearGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#1c222b"/></pattern>
    <style>
      .eyebrow {{ font: 600 22px {SANS}; letter-spacing: 6px; fill: #7d8590; }}
      .title {{ font: 700 {title_size}px {SERIF}; fill: url(#nm); }}
      .tag {{ font: italic 400 34px {SERIF}; fill: #b1bac4; }}
      .chip {{ fill: #161b22; stroke: #30363d; }}
      .chipT {{ font: 600 21px {SANS}; fill: #c9d1d9; }}
      .foot {{ font: 600 20px {SANS}; letter-spacing: 3px; fill: #6e7681; }}
      .d {{ fill: none; stroke: {T_}; stroke-opacity: .55; stroke-width: 2.2; stroke-linejoin: round; stroke-linecap: round; }}
      .a {{ fill: none; stroke: {V_}; stroke-opacity: .9; stroke-width: 2.6; stroke-linejoin: round; stroke-linecap: round; }}
    </style>
  </defs>
  <rect width="{W}" height="{H}" fill="#0d1117"/>
  <rect width="{W}" height="{H}" fill="url(#grid)"/>
  <rect width="{W}" height="{H}" fill="url(#ag)"/>
  <rect width="{W}" height="{H}" fill="url(#av)"/>
  <circle cx="{CX}" cy="{CY}" r="262" fill="#0d1117" opacity=".55"/>
  <g transform="translate({CX} {CY})">{body}</g>
  <line x1="80" y1="102" x2="124" y2="102" stroke="url(#rule)" stroke-width="2"/>
  <text class="eyebrow" x="140" y="110">PAI-88 / {escape(repo.upper())}</text>
  <text class="title" x="76" y="{200 + (92 - title_size) // 2}">{escape(title)}</text>
  {tag}
  {"".join(chip_svg)}
  <text class="foot" x="80" y="582">PAINGHEINHTET.COM</text>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="none" stroke="#30363d"/>
</svg>
"""
    return embed(svg)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "social")
    out.mkdir(parents=True, exist_ok=True)
    for repo, (title, tagline, chips, art) in CARDS.items():
        (out / f"{repo}.svg").write_text(card(repo, title, tagline, chips, art))
        print("wrote", out / f"{repo}.svg")
