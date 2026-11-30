"""Contribution calendar as a Space-Invaders-style shooting game."""
from __future__ import annotations

from common import BG, BORDER, MINT, MONO, MUTED, ORANGE, PINK, SANS, TEXT, XMLNS, Rng, esc, frac, num

W, H = 960, 392
PITCH, CELL = 14, 11
INTRO, STEP = 1.5, 0.32          # seconds before the first shot, seconds per column
SHIP_Y = 322
BULLET_SPEED = 700.0             # pixels per second
INVADERS = ["#13233a", "#1f9d8a", "#2fd0b6", "#6df0d8", "#c4fbf0"]


def build(cal) -> str:
    cols = len(cal.weeks)
    gx0 = (W - (cols * PITCH - (PITCH - CELL))) / 2
    gy0 = 84
    sweep = (cols - 1) * STEP
    s2_start = INTRO + sweep + STEP + 0.8
    respawn = s2_start + sweep + 1.8
    total = respawn + 2.4
    dur = f'dur="{num(total)}s" repeatCount="indefinite"'

    cells, bullets, flashes = [], [], []
    for col, week in enumerate(cal.weeks):
        # the ship takes out the nearest invader of each column on every sweep (two sweeps per loop)
        targets = [row for row in range(6, -1, -1) if week[row]]
        shots = {row: n for n, row in enumerate(targets[:2])}
        for row, count in enumerate(week):
            if count is None:
                continue
            x, y = gx0 + col * PITCH, gy0 + row * PITCH
            level = cal.level(count)
            if not level:
                cells.append(f'<rect x="{num(x)}" y="{num(y)}" width="{CELL}" height="{CELL}" rx="2" fill="{INVADERS[0]}"/>')
                continue
            if row not in shots:
                cells.append(f'<rect x="{num(x)}" y="{num(y)}" width="{CELL}" height="{CELL}" rx="2" fill="{INVADERS[level]}"/>')
                continue

            t_fire = INTRO + col * STEP if shots[row] == 0 else s2_start + (cols - 1 - col) * STEP
            y_from, y_to = SHIP_Y - 28, y + CELL - 2
            t_hit = t_fire + (y_from - y_to) / BULLET_SPEED
            cells.append(
                f'<rect x="{num(x)}" y="{num(y)}" width="{CELL}" height="{CELL}" rx="2" fill="{INVADERS[level]}">'
                f'<animate attributeName="opacity" {dur} calcMode="discrete" '
                f'keyTimes="0;{frac(t_hit / total)};{frac(respawn / total)}" values="1;0;1"/></rect>'
            )
            bullets.append(
                f'<rect x="{num(x + CELL / 2 - 1.5)}" y="{num(y_from)}" width="3" height="10" rx="1.5" fill="{MINT}" opacity="0">'
                f'<animate attributeName="y" {dur} calcMode="linear" '
                f'keyTimes="0;{frac(t_fire / total)};{frac(t_hit / total)};1" '
                f'values="{num(y_from)};{num(y_from)};{num(y_to)};{num(y_to)}"/>'
                f'<animate attributeName="opacity" {dur} calcMode="discrete" '
                f'keyTimes="0;{frac(t_fire / total)};{frac(t_hit / total)}" values="0;1;0"/></rect>'
            )
            flashes.append(
                f'<circle cx="{num(x + CELL / 2)}" cy="{num(y + CELL / 2)}" r="1" fill="none" stroke="{ORANGE}" '
                f'stroke-width="2" opacity="0">'
                f'<animate attributeName="r" {dur} calcMode="linear" '
                f'keyTimes="0;{frac(t_hit / total)};{frac((t_hit + 0.25) / total)};1" values="1;2;10;10"/>'
                f'<animate attributeName="opacity" {dur} calcMode="discrete" '
                f'keyTimes="0;{frac(t_hit / total)};{frac((t_hit + 0.25) / total)}" values="0;1;0"/></circle>'
            )

    # ship sweeps left to right, then back
    x_first = gx0 + CELL / 2
    x_last = gx0 + (cols - 1) * PITCH + CELL / 2
    ship_keys = [0, INTRO, INTRO + sweep, s2_start, s2_start + sweep, total]
    ship_vals = [x_first, x_first, x_last, x_last, x_first, x_first]
    ship = (
        f'<g transform="translate({num(x_first)} {SHIP_Y})">'
        f'<animateTransform attributeName="transform" type="translate" {dur} calcMode="linear" '
        f'keyTimes="{";".join(frac(k / total) for k in ship_keys)}" '
        f'values="{";".join(f"{num(v)} {SHIP_Y}" for v in ship_vals)}"/>'
        f'<path d="M0 -18L7 -4L18 6V14L8 10L0 16L-8 10L-18 14V6L-7 -4Z" fill="#e6fffa" stroke="{MINT}" '
        f'stroke-width="1.5" stroke-linejoin="round"/>'
        f'<ellipse cx="0" cy="-2" rx="3.2" ry="5.5" fill="{BG}" fill-opacity=".85"/>'
        f'<path d="M-4 16L0 27L4 16Z" fill="{ORANGE}">'
        f'<animate attributeName="opacity" values=".35;1;.35" dur=".25s" repeatCount="indefinite"/></path>'
        f'</g>'
    )

    rng = Rng(21)
    stars = []
    for k in range(52):
        x = 16 + rng.random() * (W - 32)
        y = 18 + rng.random() * 52 if k % 2 else 192 + rng.random() * 96
        twinkle = 2 + rng.random() * 4
        stars.append(
            f'<circle cx="{num(x)}" cy="{num(y)}" r="{num(0.6 + rng.random())}" fill="#cfe9ff" opacity=".6">'
            f'<animate attributeName="opacity" values=".1;.85;.1" dur="{num(twinkle)}s" repeatCount="indefinite"/></circle>'
        )

    hearts = "".join(
        f'<path transform="translate({852 + k * 24} 28)" d="M8 14C-1 7 2 -1 8 3.5C14 -1 17 7 8 14Z" fill="{PINK}"/>'
        for k in range(3)
    )

    note = ""
    if cal.sample:
        note = (
            f'<text x="{W - 40}" y="362" text-anchor="end" font-family="{MONO}" font-size="10" fill="{MUTED}">'
            f'sample data - refreshes with the first workflow run</text>'
        )

    return (
        f'<svg {XMLNS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-label="Space shooter game played on the contribution calendar">'
        f'<title>Space Shooter</title>'
        f'<defs><linearGradient id="space" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#0d2036"/></linearGradient></defs>'
        f'<rect width="{W}" height="{H}" rx="22" fill="url(#space)"/>'
        f'{"".join(stars)}'
        f'<text x="40" y="44" font-family="{MONO}" font-size="13" font-weight="700" letter-spacing="3" fill="{MINT}">SPACE SHOOTER</text>'
        f'{hearts}'
        f'{"".join(cells)}{"".join(bullets)}{"".join(flashes)}{ship}'
        f'<text x="40" y="356" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{MUTED}">SCORE</text>'
        f'<text x="40" y="382" font-family="{MONO}" font-size="26" font-weight="700" fill="{MINT}">{esc(f"{cal.total:,}")}</text>'
        f'<text x="{W - 40}" y="382" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{MUTED}">'
        f'CONTRIBUTIONS · LAST 12 MONTHS</text>{note}'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{BORDER}"/>'
        f'</svg>'
    )
