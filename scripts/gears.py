"""Meshing gear outlines for the crank charger's star drive, with mesh phases solved numerically.

Star drive (crank-charger/design.py): planets on fixed pins, the ring is the cranked wheel,
the sun is on the motor shaft. Sun 17, planet 37, ring 91 teeth, module 2.4. Ratio 91/17 = 5.35.

    python scripts/gears.py      # prints the solved phases and the worst overlap while turning
"""
from __future__ import annotations

import math

M = 2.4
S, P, R = 17, 37, 91
N_PLANETS = 3
CENTRE_DIST = M * (S + P) / 2          # sun centre to planet centre


def outline(z, alpha=0.0, internal=False, cx=0.0, cy=0.0, steps=3):
    """Simplified spur profile: straight flanks, rounded by a few points. Teeth centred at alpha + 2*pi*k/z."""
    r = M * z / 2
    tip = r - M if internal else r + M
    root = r + 1.25 * M if internal else r - 1.25 * M
    pa = 2 * math.pi / z
    w_root, w_tip = 0.28 * pa, 0.12 * pa             # angular half-widths at root and tip
    if internal:                                       # an internal tooth is the gap of an external one
        w_root, w_tip = 0.27 * pa, 0.12 * pa
    pts = []
    for k in range(z):
        a = alpha + pa * k
        for ang, rad in ((a - pa / 2, root), (a - w_root, root), (a - w_tip, tip), (a + w_tip, tip), (a + w_root, root)):
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return pts


def inside(pt, poly):
    x, y = pt
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def densify(poly, n=4):
    out = []
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        for k in range(n):
            t = k / n
            out.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    return out


def planet_centres(theta0=-math.pi / 2):
    return [(CENTRE_DIST * math.cos(theta0 + 2 * math.pi * j / N_PLANETS),
             CENTRE_DIST * math.sin(theta0 + 2 * math.pi * j / N_PLANETS)) for j in range(N_PLANETS)]


def violations(a_sun, a_planets, a_ring):
    sun = outline(S, a_sun)
    ring = outline(R, a_ring, internal=True)
    bad = 0
    for (cx, cy), ap in zip(planet_centres(), a_planets):
        pl = densify(outline(P, ap, cx=cx, cy=cy))
        bad += sum(inside(q, sun) for q in pl)               # planet must stay outside the sun
        bad += sum(not inside(q, ring) for q in pl)          # and inside the ring's tooth line
    return bad


def solve():
    a_sun = 0.0
    sun = outline(S, a_sun)
    a_planets = []
    for (cx, cy) in planet_centres():
        best = min((sum(inside(q, sun) for q in densify(outline(P, k * 2 * math.pi / P / 240, cx=cx, cy=cy))), k)
                   for k in range(240))
        a_planets.append(best[1] * 2 * math.pi / P / 240)
    best = None
    for k in range(480):
        ar = k * 2 * math.pi / R / 480
        ring = outline(R, ar, internal=True)
        v = 0
        for (cx, cy), ap in zip(planet_centres(), a_planets):
            v += sum(not inside(q, ring) for q in densify(outline(P, ap, cx=cx, cy=cy)))
        if best is None or v < best[0]:
            best = (v, ar)
    return a_sun, a_planets, best[1]


def turned(phases, ring_angle):
    """Star drive kinematics: ring turns by ring_angle; planets on fixed pins turn the same way by ring*R/P; sun the other way by ring*R/S."""
    a_sun, a_planets, a_ring = phases
    return (a_sun - ring_angle * R / S, [ap + ring_angle * R / P for ap in a_planets], a_ring + ring_angle)


if __name__ == "__main__":
    ph = solve()
    print("phases (rad): sun %.4f, planets %s, ring %.4f" % (ph[0], ["%.4f" % a for a in ph[1]], ph[2]))
    worst = max(violations(*turned(ph, t * 2 * math.pi / R / 8)) for t in range(0, 64))
    print("worst overlap count while turning through 8 ring teeth:", worst)
