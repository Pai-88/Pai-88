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
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fonts import SERIF, SANS, embed  # noqa: E402

ICONS = json.loads((HERE / "icons.json").read_text())["icons"]

PHONE = "--phone" in sys.argv     # tall single-column layout for narrow screens
if PHONE:
    W, MARGIN, GAP, COLS, ROWS = 600, 24, 20, 1, 9
    CELL_H, HEAD_H, TOP, ICON = 140, 88, 196, 58
    F_EYEBROW, F_HEAD, F_TITLE, F_LAB, F_SUB = 18, 44, 30, 21, 16
    HI_X, HI_Y, HI_S, T_X, T_Y, SUB_DY = 26, 30, 1.5, 80, 58, 22
    HEAD_LINES = ["From the body to a", "result you can trust"]
else:
    W, MARGIN, GAP, COLS, ROWS = 1200, 40, 20, 3, 3
    CELL_H, HEAD_H, TOP, ICON = 116, 76, 132, 46
    F_EYEBROW, F_HEAD, F_TITLE, F_LAB, F_SUB = 16, 40, 24, 16, 13
    HI_X, HI_Y, HI_S, T_X, T_Y, SUB_DY = 22, 24, 1.15, 64, 46, 19
    HEAD_LINES = ["From the body to a result you can trust"]
TILE_W = (W - 2 * MARGIN - (COLS - 1) * GAP) / COLS
PER_ROW = 3                                             # logos per row inside a tile
CELL_W = (TILE_W - 24) / PER_ROW

ACCENTS = ["#34d399", "#2fd0b0", "#2dd4bf", "#38c8d8", "#7dd3fc", "#93a8fb", "#a5b4fc", "#a596fb", "#a78bfa"]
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
    # mechanical
    "gear":   ("M12 8.5 A3.5 3.5 0 1 1 11.99 8.5 Z M12 2.5 V5 M12 19 V21.5 M2.5 12 H5 M19 12 H21.5 M5.3 5.3 L7 7 M17 17 L18.7 18.7 M5.3 18.7 L7 17 M17 7 L18.7 5.3 "
               "M12 5 A7 7 0 1 1 11.99 5 Z", []),
    "fea":    ("M3 19 L8 5 L14 9 L21 6 L19 19 Z M8 5 L10 19 M14 9 L10 19 M14 9 L19 19 M3 19 L14 9 M21 6 L14 9", []),
    "mesh":   ("M3 3.5 H21 V20.5 H3 Z M3 9.5 H21 M3 15 H21 M9 3.5 V20.5 M15 3.5 V20.5 M3 9.5 L9 3.5 M9 15 L15 9.5 M15 20.5 L21 15", []),
    # electronics
    "sim":    ("M3 5 H21 V19 H3 Z M5 12 C 7 7, 9 7, 11 12 C 13 17, 15 17, 17 12 C 18 10, 18.5 9.5, 19 9.5", []),
    "skidl":  ("M3 6 H11 M3 10 H8.5 M3 14 H11 M3 18 H7 M14 12 H16 M16 8.5 H21 V15.5 H16 Z M18.5 6.5 V8.5 M18.5 15.5 V17.5", []),
    "power":  ("M2 12 H5 C 5 8, 9 8, 9 12 C 9 8, 13 8, 13 12 C 13 8, 17 8, 17 12 H22 M8 17 H16", []),
    # embedded
    "rtos":   ("M3 4 H10 V9 H3 Z M9 11 H16 V16 H9 Z M14 18 H21 V21.5 H14 Z M10 6.5 H12.5 V11 M16 13.5 H17.5 V18", []),
    # ml
    "detect": ("M4 8 V4 H8 M16 4 H20 V8 M20 16 V20 H16 M8 20 H4 V16 M9 9 H15 V15 H9 Z", []),
    "rl":     ("M19.5 12 A7.5 7.5 0 1 1 15.75 5.5 M15.75 2 V5.5 H19.25", [(12, 12)]),
    # biomedical
    "wifi":   ("M3 9 C 8 4, 16 4, 21 9 M6 12.5 C 9.5 9.5, 14.5 9.5, 18 12.5 M9 16 C 11 14.5, 13 14.5, 15 16", [(12, 19)]),
    "eye":    ("M2 12 C 6 6, 18 6, 22 12 C 18 18, 6 18, 2 12 Z M12 9 A3 3 0 1 1 11.99 9 Z", []),
    "helix":  ("M7 3 C 7 9, 17 9, 17 15 C 17 18.5, 12 20, 12 21 M17 3 C 17 9, 7 9, 7 15 C 7 18.5, 12 20, 12 21 M8.5 5.5 H15.5 M8.5 12.5 H15.5", []),
    "flask":  ("M9 3 H15 M10 3 V9.5 L4.5 19 C 4 20.2, 4.8 21, 6 21 H18 C 19.2 21, 20 20.2, 19.5 19 L14 9.5 V3 M7 15.5 H17", []),
    "pipette": ("M16 2.5 L21.5 8 M18.75 5.25 L8 16 L5.5 18.5 L3.5 20.5 M8 16 L11 19 M13 11 L16 14", []),
    # evaluation
    "hl":     ("M3 20.5 H21 M5 20.5 V15.5 M7 20.5 V14.5 M10 20.5 V11.5 M12 20.5 V10.5 M15 20.5 V7.5 M17 20.5 V6.5 M4 16 L18 6", []),
    "dca":    ("M3.5 20.5 V3.5 M3.5 20.5 H20.5 M3.5 6 C 9 8, 13 14, 20.5 18.5 M3.5 9 L20.5 20.5", []),
    "folds":  ("M3 4 H21 V8 H3 Z M3 10 H21 V14 H3 Z M3 16 H21 V20 H3 Z M9 4 V8 M15 10 V14 M9 16 V20 M15 16 V20", []),
    "leak":   ("M3 5 H13 V15 H3 Z M9 9 H19 V19 H9 Z M5 12.5 L7.5 9 L10 12.5", []),
    "epist":  ("M2 19 C 6 19, 8 5, 12 5 C 16 5, 18 19, 22 19 M6 19 C 8.5 19, 9.5 9, 12 9 C 14.5 9, 15.5 19, 18 19", []),
    # languages, data, web
    "matlab": ("M2.5 18 L8.5 6.5 L12.5 13.5 L15.5 9 L21.5 18 M8.5 6.5 L10.5 18", []),
    "sql":    ("M4 6 C 4 3.5, 20 3.5, 20 6 C 20 8.5, 4 8.5, 4 6 Z M4 6 V18 C 4 20.5, 20 20.5, 20 18 V6 M4 12 C 4 14.5, 20 14.5, 20 12", []),
    "plot":   ("M3.5 20.5 V3.5 M3.5 20.5 H20.5 M5.5 16.5 L9.5 10.5 L13 13.5 L19 6", [(9.5, 10.5), (13, 13.5), (19, 6)]),
    "audio":  ("M3.5 9 H7.5 L12.5 5 V19 L7.5 15 H3.5 Z M15.5 9 C 17 10.5, 17 13.5, 15.5 15 M18 6.5 C 21 9.5, 21 14.5, 18 17.5", []),
    # simulation and bench tools
    "flow":   ("M2 12.5 C 5 7.5, 14 6.5, 22 11 C 14 13.5, 6 14.5, 2 12.5 Z M2 6 C 8 3.5, 15 3.5, 22 6 M2 18.5 C 8 21, 15 21, 22 18", []),
    "airfoil": ("M2 13 C 4 8, 13 7.5, 22 11.5 C 13 13, 5 14.5, 2 13 Z M2 13 L22 11.5", []),
    "thermo": ("M10 4 A2 2 0 0 1 14 4 V14.5 A4 4 0 1 1 10 14.5 Z M12 9 V17 M17 6 H20 M17 9.5 H20 M17 13 H20", [(12, 17.5)]),
    "quad":   ("M9 9 H15 V15 H9 Z M9 9 L5.5 5.5 M15 9 L18.5 5.5 M9 15 L5.5 18.5 M15 15 L18.5 18.5 "
               "M2.5 5.5 H8.5 M15.5 5.5 H21.5 M2.5 18.5 H8.5 M15.5 18.5 H21.5", []),
    "scope":  ("M2.5 4 H21.5 V17 H2.5 Z M5 13 C 7 6, 9 6, 11 10.5 C 13 15, 15 15, 19 8 M7 20.5 H17 M12 17 V20.5", []),
    "logic":  ("M2 6 H6 V3.5 H10 V6 H14 V3.5 H22 M2 13 H4 V10.5 H9 V13 H12 V10.5 H15 V13 H22 M2 20 H8 V17.5 H11 V20 H18 V17.5 H22", []),
    "spool":  ("M12 3 A9 9 0 1 1 11.99 3 Z M12 8.5 A3.5 3.5 0 1 1 11.99 8.5 Z M12 3 C 16 6, 16 9, 12 8.5 M20.5 9 H23", []),
    "pid":    ("M2 12 H5.5 M8.5 12 H10 M10 8.5 H16 V15.5 H10 Z M16 12 H22 M19 12 V19 H7 V15", [(7, 12)]),
    # headers for the bottom row
    "braces": ("M9 3.5 C 6 3.5, 7 9, 4 12 C 7 15, 6 20.5, 9 20.5 M15 3.5 C 18 3.5, 17 9, 20 12 C 17 15, 18 20.5, 15 20.5", []),
    "bars":   ("M3 20.5 H21 M6 20.5 V12 M10.5 20.5 V5 M15 20.5 V9 M19.5 20.5 V14", []),
    "term":   ("M3 4.5 H21 V19.5 H3 Z M7 10 L10 12.5 L7 15 M12.5 15 H17", []),
}

# (title, header drawing, items); an item is ("logo", icon key, label) or ("draw", glyph key, label)
TILES = [
    ("Mechanical and CAD", "cube",
     [("logo", "autodesk", "Fusion 360"), ("logo", "dassaultsystemes", "SolidWorks"), ("logo", "freecad", "FreeCAD"),
      ("logo", "openscad", "OpenSCAD"), ("logo", "blender", "Blender"), ("logo", "bambulab", "Bambu P1S"),
      ("draw", "gear", "Gear trains|planetary · cycloidal"), ("draw", "spool", "PETG · PLA|FDM materials"), ("draw", "dogbone", "Tensile|Instron")]),
    ("Simulation", "flow",
     [("logo", "ansys", "ANSYS Fluent|CFD"), ("logo", "ansys", "ANSYS|thermal"), ("logo", "dassaultsystemes", "SolidWorks|flow · thermal"),
      ("logo", "autodesk", "Fusion 360|CFD · thermal"), ("draw", "flow", "OpenFOAM|CFD"), ("draw", "airfoil", "XFLR5 · XFOIL|airfoils"),
      ("draw", "fea", "CalculiX|FEA"), ("draw", "mesh", "gmsh|meshing"), ("draw", "quad", "Flight dynamics|quadrotor sim")]),
    ("Electronics and PCB", "chip",
     [("logo", "kicad", "KiCad"), ("draw", "skidl", "SKiDL|netlists in code"), ("logo", "ltspice", "SPICE|LTspice · ngspice"),
      ("draw", "layers", "4-layer PCB"), ("draw", "opamp", "Analogue|front ends"), ("draw", "power", "Power|stages"),
      ("draw", "iron", "SMD|soldering"), ("draw", "scope", "Oscilloscope"), ("draw", "logic", "Logic|analyser")]),
    ("Embedded firmware", "code",
     [("logo", "c", "C"), ("logo", "cplusplus", "C++"), ("draw", "rtos", "FreeRTOS"),
      ("logo", "espressif", "ESP32-S3"), ("logo", "raspberrypi", "RP2040"), ("logo", "raspberrypi", "Pi 5"),
      ("logo", "platformio", "PlatformIO"), ("logo", "arduino", "Arduino"), ("draw", "pid", "PID control|3-loop cascade")]),
    ("Machine learning, vision", "net",
     [("logo", "pytorch", "PyTorch"), ("logo", "scikitlearn", "scikit-learn"), ("logo", "huggingface", "Transformers"),
      ("logo", "opencv", "OpenCV"), ("draw", "detect", "YOLO · DETR|detection"), ("logo", "mediapipe", "MediaPipe"),
      ("logo", "onnx", "ONNX Runtime"), ("logo", "apple", "CoreML"), ("draw", "rl", "RL|MuJoCo")]),
    ("Biomedical engineering", "pulse",
     [("draw", "emg", "sEMG|analogue front end"), ("draw", "ppg", "PPG|capillary refill"), ("draw", "eit", "EIT|16-ch tomography"),
      ("draw", "wifi", "Wi-Fi CSI|contactless sensing"), ("draw", "eye", "Conjunctival|pallor imaging"), ("draw", "helix", "Peptide–HLA|protein models"),
      ("draw", "flask", "Aseptic|cell culture"), ("draw", "pipette", "Cell|passaging"), ("draw", "thermo", "Clinical|healthcare assistant")]),
    ("Evaluation and statistics", "errbar",
     [("draw", "boot", "Bootstrap|95% CIs"), ("draw", "roc", "DeLong|AUROC test"), ("draw", "calib", "Calibration|ECE · Brier"),
      ("draw", "hl", "Hosmer–|Lemeshow"), ("draw", "bland", "Bland–Altman|agreement"), ("draw", "dca", "Decision|curve analysis"),
      ("draw", "folds", "Grouped|cross-validation"), ("draw", "leak", "Leakage|audits"), ("draw", "epist", "Epistemic|uncertainty · OOD")]),
    ("Languages and data", "braces",
     [("logo", "python", "Python"), ("logo", "swift", "Swift"), ("logo", "javascript", "JavaScript"),
      ("draw", "matlab", "MATLAB"), ("draw", "sql", "SQL"), ("logo", "numpy", "NumPy"),
      ("logo", "scipy", "SciPy"), ("logo", "pandas", "pandas"), ("logo", "jupyter", "Jupyter")]),
    ("Software and tooling", "term",
     [("logo", "git", "Git"), ("logo", "githubactions", "GitHub|Actions"), ("logo", "docker", "Docker"),
      ("logo", "linux", "Linux"), ("logo", "fastapi", "FastAPI"), ("logo", "apple", "SwiftUI|HealthKit"),
      ("logo", "tensorflow", "TensorFlow.js"), ("logo", "html5", "HTML · CSS"), ("logo", "latex", "LaTeX")]),
]

n_items = sum(len(t[2]) for t in TILES)
import math as _m
ROW_H = [HEAD_H + max(_m.ceil(len(TILES[r * COLS + c][2]) / PER_ROW) for c in range(COLS)) * CELL_H + 6 for r in range(ROWS)]
ROW_Y = [TOP + sum(ROW_H[:r]) + r * GAP for r in range(ROWS)]
H = ROW_Y[-1] + ROW_H[-1] + 44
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
add(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}" role="img" aria-label="Skills in nine groups: mechanical and CAD, simulation (CFD, thermal, FEA), electronics and PCB, embedded firmware, machine learning and vision, biomedical engineering, evaluation and statistics, languages and data, software and tooling">
  <defs>
    <radialGradient id="auraG" cx="0.04" cy="0" r="0.5"><stop offset="0" stop-color="#10b981" stop-opacity="0.07"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>
    <radialGradient id="auraV" cx="0.98" cy="1" r="0.55"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0.08"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#34d399"/><stop offset="0.5" stop-color="#e6edf3"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
    <linearGradient id="tileG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a212b"/><stop offset="1" stop-color="#141a22"/></linearGradient>
    <linearGradient id="hi" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.14"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
    <style>
      .frame {{ fill: none; stroke: #30363d; }}
      .eyebrow {{ font: 600 {F_EYEBROW}px {SANS}; letter-spacing: 6px; fill: #7d8590; }}
      .head {{ font: 700 {F_HEAD}px {SERIF}; fill: url(#title); }}
      .tile {{ fill: url(#tileG); stroke: #30363d; }}
      .tTitle {{ font: 700 {F_TITLE}px {SERIF}; fill: #e6edf3; }}
      .lab {{ font: 600 {F_LAB}px {SANS}; fill: #c9d1d9; }}
      .sub {{ font: 500 {F_SUB}px {SANS}; fill: #7d8590; }}
      .rise {{ opacity: 0; animation: rise .9s cubic-bezier(.2,.8,.2,1) forwards; }}
      .head-ico path {{ fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round;
                        stroke-dasharray: 120; stroke-dashoffset: 120; animation: drawIn 1.4s ease-out forwards; animation-delay: inherit; }}
      .head-ico circle {{ opacity: 0; animation: fade .5s ease-out forwards; animation-delay: inherit; }}
      .logo {{ fill: {INK}; opacity: 0; animation: fade .7s ease-out forwards, glowFill {LOOP}s ease-in-out infinite; }}
      .draw {{ fill: none; stroke: {INK}; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; color: {INK};
               stroke-dasharray: 140; stroke-dashoffset: 140; animation: drawIn 1.6s ease-out forwards, glowStroke {LOOP}s ease-in-out infinite; }}
      .draw .dots circle {{ fill: currentColor; stroke: none; }}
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
  <rect width="{W}" height="{H:.0f}" rx="12" fill="#0d1117"/>
  <rect width="{W}" height="{H:.0f}" rx="12" fill="url(#auraG)"/>
  <rect width="{W}" height="{H:.0f}" rx="12" fill="url(#auraV)"/>
  <rect class="frame" x=".5" y=".5" width="{W - 1}" height="{H - 1:.0f}" rx="12"/>

  <g class="rise" style="animation-delay:.05s"><text class="eyebrow" x="{MARGIN + 4}" y="58">SKILLS</text></g>
  <g class="rise" style="animation-delay:.15s">{"".join(f'<text class="head" x="{MARGIN + 2}" y="{104 + k * (F_HEAD + 8)}">{t}</text>' for k, t in enumerate(HEAD_LINES))}</g>
""")

for i, (title, head, items) in enumerate(TILES):
    col, row = i % COLS, i // COLS
    x = MARGIN + col * (TILE_W + GAP)
    y = ROW_Y[row]
    TILE_H = ROW_H[row]
    acc = ACCENTS[i]
    d = .3 + i * .08
    hp, hdots = DRAW[head]
    head_svg = (f'<g class="head-ico" transform="translate({x + HI_X:.1f} {y + HI_Y}) scale({HI_S})" style="animation-delay:{d + .2:.2f}s">'
                f'<path d="{hp}" stroke="{acc}"/>'
                + "".join(f'<circle cx="{cx}" cy="{cy}" r="1.6" fill="{acc}"/>' for cx, cy in hdots) + "</g>")
    cells = []
    rows = [items[k:k + PER_ROW] for k in range(0, len(items), PER_ROW)]
    k = 0
    for r, row_items in enumerate(rows):
        offset = (PER_ROW - len(row_items)) * CELL_W / 2        # centre a short last row
        for c, (kind, key, label) in enumerate(row_items):
            cx = x + 12 + offset + CELL_W * (c + .5)
            cy = y + HEAD_H + r * CELL_H
            idelay = d + .5 + k * .07
            k += 1
            fn = logo if kind == "logo" else drawing
            cells.append(fn(key, cx - ICON / 2, cy + 6, ICON, idelay, acc))
            main, _, sub = label.partition("|")
            cells.append(f'<text class="lab" x="{cx:.1f}" y="{cy + ICON + 32}" text-anchor="middle">{escape(main)}</text>')
            if sub:
                cells.append(f'<text class="sub" x="{cx:.1f}" y="{cy + ICON + 32 + SUB_DY}" text-anchor="middle">{escape(sub)}</text>')
    add(f"""  <g class="rise" style="animation-delay:{d:.2f}s">
    <rect class="tile" x="{x:.1f}" y="{y}" width="{TILE_W:.1f}" height="{TILE_H}" rx="12"/>
    <rect x="{x + 10:.1f}" y="{y + .5}" width="{TILE_W - 20:.1f}" height="1" fill="url(#hi)"/>
    <line x1="{x + 22:.1f}" y1="{y + .5}" x2="{x + 76:.1f}" y2="{y + .5}" stroke="{acc}" stroke-width="2" stroke-linecap="round"/>
    {head_svg}
    <text class="tTitle" x="{x + T_X:.1f}" y="{y + T_Y}">{escape(title)}</text>
    {"".join(cells)}
  </g>
""")
add("</svg>\n")

dest = HERE.parent / "assets" / ("skills-phone-dark.svg" if PHONE else "skills-dark.svg")
dest.write_text(embed("".join(out)))
print(f"wrote {dest} ({dest.stat().st_size // 1024} KB, {n_items} items, {W}x{H:.0f})")
