"""Contribution calendar as an isometric night-time city: one tower per day."""
from __future__ import annotations

import math

from common import BG, BLUE, BORDER, LEVELS, MINT, MONO, MUTED, PINK, SANS, TEXT, XMLNS, Rng, esc, num, shade

W, H = 960, 452


def pts(*points) -> str:
    return " ".join(f"{num(x)},{num(y)}" for x, y in points)


def build(cal) -> str:
    size = 11.0
    dx, dy = size * math.cos(math.radians(30)), size * 0.5
    weeks = len(cal.weeks)
    hmax = 98.0
    ox, oy = 330.0, 24.0 + hmax + (weeks - 1) * dy
    p0, p1 = 0.09, 0.91  # inset so towers do not touch

    towers = []
    tallest = None
    for i, week in enumerate(cal.weeks):
        for j, count in enumerate(week):
            if count is None:
                continue
            level = cal.level(count)
            h = 2.5 if count == 0 else 7 + (hmax - 7) * (count / cal.max_count) ** 0.7
            gx, gy = ox + (i + j) * dx, oy + (j - i) * dy
            a = (gx + 2 * p0 * dx, gy)
            b = (gx + (p0 + p1) * dx, gy + (p0 - p1) * dy)
            c = (gx + 2 * p1 * dx, gy)
            d = (gx + (p0 + p1) * dx, gy + (p1 - p0) * dy)
            at, bt, ct, dtt = ((x, y - h) for x, y in (a, b, c, d))
            if level:
                base = LEVELS[level]
                top, left, right = shade(base, 1.25), base, shade(base, 0.6)
            else:
                top, left, right = "#182c49", "#12233b", "#0e1b30"
            towers.append((gy, gx, (
                f'<polygon points="{pts(a, d, dtt, at)}" fill="{left}"/>'
                f'<polygon points="{pts(d, c, ct, dtt)}" fill="{right}"/>'
                f'<polygon points="{pts(at, bt, ct, dtt)}" fill="{top}"/>'
            )))
            if count and (tallest is None or h > tallest[0]):
                tallest = (h, gx + (p0 + p1) * dx, gy - h)
    towers.sort(key=lambda t: (t[0], t[1]))  # far towers first

    rng = Rng(11)
    stars = []
    for _ in range(46):
        x, y, r = 20 + rng.random() * (W - 40), 14 + rng.random() * 190, 0.6 + rng.random() * 1.1
        twinkle = 2.5 + rng.random() * 3.5
        stars.append(
            f'<circle cx="{num(x)}" cy="{num(y)}" r="{num(r)}" fill="#cfe9ff" opacity=".7">'
            f'<animate attributeName="opacity" values=".15;.9;.15" dur="{num(twinkle)}s" repeatCount="indefinite"/></circle>'
        )

    beacon = ""
    if tallest:
        _, bx, by = tallest
        beacon = (
            f'<line x1="{num(bx)}" y1="{num(by)}" x2="{num(bx)}" y2="{num(by - 12)}" stroke="#cfe9ff" stroke-opacity=".6"/>'
            f'<circle cx="{num(bx)}" cy="{num(by - 13)}" r="2.6" fill="{PINK}">'
            f'<animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        )

    legend = [f'<text x="40" y="424" font-family="{SANS}" font-size="11" fill="{MUTED}">Less</text>']
    for k, colour in enumerate(LEVELS):
        legend.append(f'<rect x="{72 + k * 16}" y="414" width="12" height="12" rx="2" fill="{colour}"/>')
    legend.append(f'<text x="{72 + len(LEVELS) * 16 + 4}" y="424" font-family="{SANS}" font-size="11" fill="{MUTED}">More</text>')

    note = ""
    if cal.sample:
        note = (
            f'<text x="{W - 24}" y="{H - 16}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{MUTED}">'
            f'sample data - refreshes with the first workflow run</text>'
        )

    return (
        f'<svg {XMLNS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-label="Isometric city built from the contribution calendar">'
        f'<title>Contribution City</title>'
        f'<defs>'
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#0e2238"/></linearGradient>'
        f'<linearGradient id="num" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{MINT}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
        f'<mask id="moon"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="610" cy="62" r="17" fill="#000"/></mask>'
        f'</defs>'
        f'<rect width="{W}" height="{H}" rx="22" fill="url(#sky)"/>'
        f'{"".join(stars)}'
        f'<circle cx="602" cy="68" r="19" fill="#e6fffa" mask="url(#moon)" opacity=".9"/>'
        f'{"".join(t[2] for t in towers)}{beacon}'
        f'<text x="40" y="62" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{MINT}">CONTRIBUTION CITY</text>'
        f'<text x="40" y="128" font-family="{SANS}" font-size="62" font-weight="800" fill="url(#num)">{esc(f"{cal.total:,}")}</text>'
        f'<text x="40" y="154" font-family="{SANS}" font-size="14" fill="{MUTED}">contributions in the last year</text>'
        f'<text x="40" y="198" font-family="{SANS}" font-size="16" fill="{TEXT}">{cal.active_days} active days</text>'
        f'<text x="40" y="222" font-family="{SANS}" font-size="16" fill="{TEXT}">Busiest day: {cal.busiest}</text>'
        f'{"".join(legend)}{note}'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{BORDER}"/>'
        f'</svg>'
    )
