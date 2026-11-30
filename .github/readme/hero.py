"""Profile hero: a terminal-style window with the name, a typed tagline, language chips and live stats."""
from __future__ import annotations

from common import (BG, BLUE, BORDER, MINT, MONO, MUTED, PANEL, SANS, TEXT, XMLNS, YELLOW, chip, display_name,
                    esc, fmt, icon, lang_color, num, trunc)

W, H = 960, 276
DEFAULT_TAGLINE = "Building things & shipping updates"
LOOP = 8                                     # seconds for one type-and-erase cycle
TYPED_KEYS = "0;0.05;0.5;0.92;1"


def build(data: dict) -> str:
    login = data["login"]
    name = display_name(data)
    sample = bool(data.get("sample"))
    tagline = trunc(data.get("bio") or DEFAULT_TAGLINE, 38)
    name_size = 72 if len(name) <= 10 else 56 if len(name) <= 14 else 42 if len(name) <= 18 else 34
    name = trunc(name, 24)

    tx, ty = 56, 196
    tw = round(len(tagline) * 10.8)          # 18px monospace -> 10.8px per character

    dots = "".join(
        f'<circle cx="{28 + k * 20}" cy="22" r="6" fill="{colour}"/>'
        for k, colour in enumerate(("#ff5f57", "#febc2e", "#28c840"))
    )

    chips, cx = [], tx
    for i, lang in enumerate(data.get("languages", [])[:4]):
        svg, width = chip(cx, 220, lang["name"], lang_color(lang.get("color"), i))
        chips.append(svg)
        cx += width + 10

    stats = [
        ("repo", data.get("public_repos", 0), "Repositories"),
        ("star", data.get("stars", 0), "Stars"),
        ("bars", data["calendar"]["total"], "Contributions"),
        ("people", data.get("followers", 0), "Followers"),
    ]
    tiles = []
    for k, (glyph, value, label) in enumerate(stats):
        x, y = 614 + (k % 2) * 160, 112 + (k // 2) * 66
        tiles.append(
            icon(glyph, x, y + 3, MINT, 26)
            + f'<text x="{x + 40}" y="{y + 20}" font-family="{SANS}" font-size="26" font-weight="800" '
              f'fill="{TEXT}">{esc(fmt(value))}</text>'
            + f'<text x="{x + 40}" y="{y + 38}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" '
              f'fill="{MUTED}">{esc(label.upper())}</text>'
        )

    live_colour = YELLOW if sample else MINT
    live_label = "SAMPLE DATA" if sample else "LIVE STATS"
    live = (
        f'<circle cx="614" cy="92" r="4" fill="{live_colour}">'
        f'<animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>'
        f'<text x="628" y="96" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{live_colour}">{live_label}</text>'
    )

    return (
        f'<svg {XMLNS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-label="{esc(name)} - GitHub profile">'
        f'<title>{esc(name)} - GitHub profile</title>'
        f'<defs>'
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/>'
        f'<stop offset="1" stop-color="#0f2a3a"/></linearGradient>'
        f'<linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{MINT}"/>'
        f'<stop offset="1" stop-color="{BLUE}"/></linearGradient>'
        f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="1.5" cy="1.5" r="1" fill="#1b2d4d"/></pattern>'
        f'<clipPath id="typed"><rect x="{tx}" y="{ty - 22}" width="0" height="32">'
        f'<animate attributeName="width" dur="{LOOP}s" repeatCount="indefinite" calcMode="linear" '
        f'keyTimes="{TYPED_KEYS}" values="0;0;{tw};{tw};0"/></rect></clipPath>'
        f'</defs>'
        f'<rect width="{W}" height="{H}" rx="20" fill="url(#bg)"/>'
        f'<rect y="44" width="{W}" height="{H - 44}" fill="url(#dots)" opacity=".7"/>'
        f'<rect width="{W}" height="44" rx="20" fill="{PANEL}"/><rect y="24" width="{W}" height="20" fill="{PANEL}"/>'
        f'<line x1="0" y1="44" x2="{W}" y2="44" stroke="{BORDER}"/>'
        f'{dots}'
        f'<text x="{W // 2}" y="27" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{MUTED}">README.md</text>'
        f'<text x="{tx}" y="94" font-family="{MONO}" font-size="15" fill="{MINT}">@{esc(login)}</text>'
        f'<text x="{tx - 2}" y="160" font-family="{SANS}" font-size="{name_size}" font-weight="800" '
        f'fill="url(#name)">{esc(name)}</text>'
        f'<text x="{tx}" y="{ty}" font-family="{MONO}" font-size="18" fill="{TEXT}" textLength="{tw}" '
        f'lengthAdjust="spacingAndGlyphs" clip-path="url(#typed)">{esc(tagline)}</text>'
        f'<rect x="{tx}" y="{ty - 20}" width="9" height="24" fill="{MINT}">'
        f'<animate attributeName="x" dur="{LOOP}s" repeatCount="indefinite" calcMode="linear" '
        f'keyTimes="{TYPED_KEYS}" values="{tx};{tx};{tx + tw};{tx + tw};{tx}"/>'
        f'<animate attributeName="opacity" dur="1s" repeatCount="indefinite" calcMode="discrete" '
        f'keyTimes="0;0.5" values="1;0"/></rect>'
        f'{"".join(chips)}'
        f'<rect x="588" y="68" width="336" height="176" rx="16" fill="{PANEL}" fill-opacity=".8" stroke="{BORDER}"/>'
        f'{live}{"".join(tiles)}'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{BORDER}"/>'
        f'</svg>'
    )
