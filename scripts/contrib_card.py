"""Render a black-and-silver contributions card (SVG) from the GitHub GraphQL API.

Usage:
    GITHUB_TOKEN=... python scripts/contrib_card.py --user Pai-88 --out-dir dist
    python scripts/contrib_card.py --fake --out-dir preview   # offline preview with synthetic data

Standard library only, so the workflow needs no installs.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import sys
import urllib.request
import pathlib
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import SERIF, SANS, embed  # noqa: E402

API = "https://api.github.com/graphql"

CAL_QUERY = """
query($login: String!, $from: DateTime, $to: DateTime) {
  user(login: $login) {
    createdAt
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def gql(token: str, variables: dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": CAL_QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "contrib-card"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def fetch(user: str, token: str):
    """Return (created_year, last-year weeks, {date: count} for all time)."""
    recent = gql(token, {"login": user})
    created = dt.datetime.fromisoformat(recent["createdAt"].replace("Z", "+00:00"))
    weeks = recent["contributionsCollection"]["contributionCalendar"]["weeks"]

    days: dict[str, int] = {}
    now = dt.datetime.now(dt.timezone.utc)
    start = created
    while start < now:
        end = min(start + dt.timedelta(days=365), now)
        u = gql(token, {"login": user, "from": start.isoformat(), "to": end.isoformat()})
        for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        start = end
    return created.year, weeks, days


def fake():
    random.seed(7)
    today = dt.date.today()
    first = today - dt.timedelta(days=today.weekday() + 1 + 52 * 7)
    days, weeks, week = {}, [], []
    d = first - dt.timedelta(days=700)
    while d <= today:
        burst = random.random() < 0.55
        c = int(random.expovariate(0.25)) if burst else 0
        days[d.isoformat()] = c
        if d >= first:
            week.append({"date": d.isoformat(), "contributionCount": c})
            if len(week) == 7:
                weeks.append({"contributionDays": week})
                week = []
        d += dt.timedelta(days=1)
    if week:
        weeks.append({"contributionDays": week})
    return today.year - 2, weeks, days


def streaks(days: dict[str, int]):
    ordered = sorted(days.items())
    longest = run = 0
    for _, c in ordered:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    # current streak may end today or yesterday (today not yet active is fine)
    current = 0
    idx = len(ordered) - 1
    if idx >= 0 and ordered[idx][1] == 0:
        idx -= 1
    while idx >= 0 and ordered[idx][1] > 0:
        current += 1
        idx -= 1
    return current, longest


def level(c: int, cuts: list[int]) -> int:
    if c == 0:
        return 0
    for i, cut in enumerate(cuts, start=1):
        if c <= cut:
            return i
    return 4


def render(created_year: int, weeks: list, days: dict[str, int]) -> str:
    total_all = sum(days.values())
    last_year = sum(d["contributionCount"] for w in weeks for d in w["contributionDays"])
    current, longest = streaks(days)
    best = max(days.values() or [0])

    nonzero = sorted(c for c in days.values() if c > 0) or [1]
    q = lambda p: nonzero[min(len(nonzero) - 1, int(p * len(nonzero)))]
    cuts = [q(0.25), q(0.5), q(0.75)]
    shades = ["#161b22", "#0e4429", "#11744f", "#34d399", "#a78bfa"]

    W, cell, gap = 1200, 14, 4
    grid_w = len(weeks) * (cell + gap) - gap
    gx, gy = (W - grid_w) / 2, 282

    cells = []
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            wd = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            lv = level(d["contributionCount"], cuts)
            x, y = gx + wi * (cell + gap), gy + wd * (cell + gap)
            delay = 0.6 + wi * 0.025 + wd * 0.03
            tip = f'{d["contributionCount"]} on {d["date"]}'
            cells.append(
                f'<rect class="c{" hot" if lv == 4 else ""}" x="{x:.0f}" y="{y:.0f}" width="{cell}" height="{cell}" rx="3" '
                f'fill="{shades[lv]}" style="animation-delay:{delay:.2f}s, {4 + wi * 0.06 + wd * 0.02:.2f}s, {4 + wi * 0.06:.2f}s"><title>{escape(tip)}</title></rect>'
            )

    def stat(x, value, label, delay):
        return (
            f'<g class="rise" style="animation-delay:{delay}s">'
            f'<text class="val" x="{x}" y="232" text-anchor="middle">{value:,}</text>'
            f'<text class="lab" x="{x}" y="260" text-anchor="middle">{label}</text></g>'
        )

    legend_x = gx + grid_w - 5 * 18 - 70
    legend = "".join(
        f'<rect x="{legend_x + 40 + i * 18}" y="424" width="{cell}" height="{cell}" rx="3" fill="{s}"/>' for i, s in enumerate(shades)
    )
    updated = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 460" width="{W}" height="460" role="img" aria-label="{total_all:,} contributions since {created_year}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#161b22"/></linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#34d399"/><stop offset=".5" stop-color="#e6edf3"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
    <radialGradient id="auraG" cx="0.12" cy="0.1" r="0.55"><stop offset="0" stop-color="#10b981" stop-opacity="0.16"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></radialGradient>
    <radialGradient id="auraV" cx="0.9" cy="0.95" r="0.6"><stop offset="0" stop-color="#8b5cf6" stop-opacity="0.18"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <clipPath id="numClip"><text x="600" y="150" text-anchor="middle" font-family="{SERIF}" font-size="88" font-weight="700">{total_all:,}</text></clipPath>
    <style>
      .frame {{ fill: none; stroke: #30363d; }}
      .eyebrow {{ font: 600 16px {SANS}; letter-spacing: 7px; fill: #9198a1; }}
      .big {{ font: 700 88px {SERIF}; fill: url(#accent); }}
      .since {{ font: italic 22px {SERIF}; fill: #34d399; }}
      .val {{ font: 700 40px Didot, 'Bodoni 72', 'Bodoni MT', Georgia, serif; fill: #e6edf3; }}
      .lab {{ font: 600 14px {SANS}; letter-spacing: 3px; fill: #7d8590; }}
      .sep {{ stroke: #30363d; }}
      .small {{ font: 500 14px {SANS}; letter-spacing: 2px; fill: #6e7681; }}
      .rise {{ opacity: 0; animation: rise .9s cubic-bezier(.2,.8,.2,1) forwards; }}
      .c {{ opacity: 0; animation: pop .5s ease-out forwards, wave 14s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .hot {{ animation: pop .5s ease-out forwards, wave 14s ease-in-out infinite, glow 6s ease-in-out infinite; }}
      .glint {{ animation: glint 12s cubic-bezier(.45,0,.2,1) 1.8s infinite; transform: translateX(-400px); }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(12px) }} to {{ opacity: 1; transform: none }} }}
      @keyframes pop {{ from {{ opacity: 0; transform: scale(.3) }} to {{ opacity: 1; transform: scale(1) }} }}
      @keyframes glow {{ 0%,100% {{ fill: #a78bfa }} 50% {{ fill: #c4b5fd }} }}
      @keyframes wave {{ 0%, 16%, 100% {{ filter: none }} 6% {{ filter: brightness(1.55) }} }}
      @keyframes glint {{ 0% {{ transform: translateX(-400px) }} 35%,100% {{ transform: translateX(1300px) }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .rise, .c {{ opacity: 1 }} .glint {{ opacity: 0 }} }}
    </style>
  </defs>
  <rect width="{W}" height="460" rx="12" fill="url(#bg)"/>
  <rect width="{W}" height="460" rx="12" fill="url(#auraG)"/>
  <rect width="{W}" height="460" rx="12" fill="url(#auraV)"/>
  <rect class="frame" x=".5" y=".5" width="{W-1}" height="459" rx="12" stroke-width="1"/>

  <g class="rise" style="animation-delay:.1s"><text class="eyebrow" x="600" y="58" text-anchor="middle">TOTAL CONTRIBUTIONS</text></g>
  <g class="rise" style="animation-delay:.3s"><text class="big" x="600" y="150" text-anchor="middle">{total_all:,}</text></g>
  <g clip-path="url(#numClip)"><rect class="glint" x="0" y="60" width="160" height="110" fill="url(#shine)"/></g>
  <g class="rise" style="animation-delay:.5s"><text class="since" x="600" y="186" text-anchor="middle">since {created_year}</text></g>

  {stat(285, last_year, "LAST 12 MONTHS", .7)}
  <line class="sep" x1="390" y1="200" x2="390" y2="252"/>
  {stat(495, current, "CURRENT STREAK", .8)}
  <line class="sep" x1="600" y1="200" x2="600" y2="252"/>
  {stat(705, longest, "LONGEST STREAK", .9)}
  <line class="sep" x1="810" y1="200" x2="810" y2="252"/>
  {stat(915, best, "BEST DAY", 1.0)}

  {''.join(cells)}

  <text class="small" x="{gx:.0f}" y="435">UPDATED {updated.upper()}</text>
  <text class="small" x="{legend_x:.0f}" y="435">LESS</text>
  {legend}
  <text class="small" x="{legend_x + 40 + 5 * 18 + 4:.0f}" y="435">MORE</text>
</svg>
"""


def render_phone(created_year: int, weeks: list, days: dict[str, int]) -> str:
    """Narrow-screen version: the same numbers in a 2x2 grid and the last 26 weeks, larger."""
    import re as _re
    desk = render(created_year, weeks, days)
    defs = _re.search(r"<defs>.*?</defs>", desk, _re.S).group(0)
    total_all = sum(days.values())
    defs = defs.replace('<text x="600" y="150"', '<text x="300" y="172"')
    last_year = sum(d["contributionCount"] for w in weeks for d in w["contributionDays"])
    current, longest = streaks(days)
    best = max(days.values() or [0])
    nonzero = sorted(c for c in days.values() if c > 0) or [1]
    q = lambda f: nonzero[min(len(nonzero) - 1, int(f * len(nonzero)))]
    cuts = [q(0.25), q(0.5), q(0.75)]
    shades = ["#161b22", "#0e4429", "#11744f", "#34d399", "#a78bfa"]
    W, H, cell, gap = 600, 700, 17, 4
    recent = weeks[-26:]
    grid_w = len(recent) * (cell + gap) - gap
    gx, gy = (W - grid_w) / 2, 452
    cells = []
    for wi, w in enumerate(recent):
        for d in w["contributionDays"]:
            wd = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            lv = level(d["contributionCount"], cuts)
            x, y = gx + wi * (cell + gap), gy + wd * (cell + gap)
            delay = 0.6 + wi * 0.04 + wd * 0.03
            cells.append(f'<rect class="c{" hot" if lv == 4 else ""}" x="{x:.0f}" y="{y:.0f}" width="{cell}" height="{cell}" rx="3.5" '
                         f'fill="{shades[lv]}" style="animation-delay:{delay:.2f}s, {4 + wi * 0.1 + wd * 0.03:.2f}s, {4 + wi * 0.1:.2f}s"/>')

    def stat(x, y, value, label, delay):
        return (f'<g class="rise" style="animation-delay:{delay}s">'
                f'<text class="val" x="{x}" y="{y}" text-anchor="middle">{value:,}</text>'
                f'<text class="lab" x="{x}" y="{y + 30}" text-anchor="middle">{label}</text></g>')

    updated = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")
    right = gx + grid_w
    sq0 = right - 58 - (5 * 21 - 4)          # leave room for "MORE" at the right edge
    legend = "".join(f'<rect x="{sq0 + i * 21:.0f}" y="{H - 62}" width="{cell}" height="{cell}" rx="3.5" fill="{c}"/>' for i, c in enumerate(shades))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{total_all:,} contributions since {created_year}">
  {defs}
  <rect width="{W}" height="{H}" rx="12" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraG)"/>
  <rect width="{W}" height="{H}" rx="12" fill="url(#auraV)"/>
  <rect class="frame" x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" stroke-width="1"/>
  <g class="rise" style="animation-delay:.1s"><text class="eyebrow" x="300" y="66" text-anchor="middle">TOTAL CONTRIBUTIONS</text></g>
  <g class="rise" style="animation-delay:.3s"><text class="big" x="300" y="172" text-anchor="middle">{total_all:,}</text></g>
  <g clip-path="url(#numClip)"><rect class="glint" x="0" y="80" width="160" height="110" fill="url(#shine)"/></g>
  <g class="rise" style="animation-delay:.5s"><text class="since" x="300" y="210" text-anchor="middle">since {created_year}</text></g>
  {stat(160, 284, last_year, "LAST 12 MONTHS", .7)}
  {stat(440, 284, current, "CURRENT STREAK", .8)}
  {stat(160, 378, longest, "LONGEST STREAK", .9)}
  {stat(440, 378, best, "BEST DAY", 1.0)}
  <line class="sep" x1="300" y1="250" x2="300" y2="414"/>
  <line class="sep" x1="70" y1="331" x2="530" y2="331"/>
  {''.join(cells)}
  <text class="small" x="{gx:.0f}" y="{H - 48}">LAST 6 MONTHS</text>
  <text class="small" x="{sq0 - 8:.0f}" y="{H - 48}" text-anchor="end">LESS</text>
  {legend}
  <text class="small" x="{right:.0f}" y="{H - 48}" text-anchor="end">MORE</text>
  <text class="small" x="{gx:.0f}" y="{H - 24}">UPDATED {updated.upper()}</text>
</svg>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="Pai-88")
    ap.add_argument("--out-dir", default="dist")
    ap.add_argument("--fake", action="store_true")
    a = ap.parse_args()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from themes import to_light

    data = fake() if a.fake else fetch(a.user, os.environ["GITHUB_TOKEN"])
    svg = embed(render(*data))
    os.makedirs(a.out_dir, exist_ok=True)
    phone = embed(render_phone(*data))
    for name, body in (("contributions-dark.svg", svg), ("contributions-light.svg", to_light(svg)),
                       ("contributions-phone-dark.svg", phone), ("contributions-phone-light.svg", to_light(phone))):
        path = os.path.join(a.out_dir, name)
        with open(path, "w") as f:
            f.write(body)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
