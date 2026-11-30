"""Compact 470x320 cards that sit two to a row under the hero images."""
from __future__ import annotations

import math

from common import (BG, BORDER, MINT, MONO, MUTED, PANEL, SANS, TEXT, XMLNS, YELLOW, ago, caption, chip, esc, fmt,
                    icon, lang_color, num, sample_pill, trunc)

W, H = 470, 320


def _open(title: str) -> str:
    return (
        f'<svg {XMLNS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">'
        f'<title>{esc(title)}</title>'
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/>'
        f'<stop offset="1" stop-color="#0d2036"/></linearGradient></defs>'
        f'<rect width="{W}" height="{H}" rx="22" fill="url(#bg)"/>'
    )


def _close() -> str:
    return f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{BORDER}"/></svg>'


def _empty(message: str) -> str:
    return (
        f'<text x="{W / 2}" y="{H / 2 + 20}" text-anchor="middle" font-family="{SANS}" font-size="14" '
        f'fill="{MUTED}">{esc(message)}</text>'
    )


def languages(data: dict) -> str:
    """Bars for the most used languages; every repository counts once, whatever its size."""
    langs = data.get("languages", [])[:5]
    out = [_open("Language stack"), caption(28, 42, "LANGUAGE STACK"),
           f'<text x="28" y="64" font-family="{SANS}" font-size="12" fill="{MUTED}">every repository counts once</text>']
    if data.get("sample"):
        out.append(sample_pill(W - 28 - 92, 24))
    if not langs:
        out.append(_empty("No language data yet."))
    track_x, track_w = 206, 236
    for i, lang in enumerate(langs):
        y = 112 + i * 42
        colour = lang_color(lang.get("color"), i)
        weight = float(lang["weight"])
        out.append(
            f'<circle cx="34" cy="{y - 5}" r="5" fill="{colour}"/>'
            f'<text x="50" y="{y}" font-family="{SANS}" font-size="14" fill="{TEXT}">{esc(trunc(lang["name"], 15))}</text>'
            f'<text x="{track_x - 14}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13" '
            f'font-weight="700" fill="{colour}">{weight * 100:.0f}%</text>'
            f'<rect x="{track_x}" y="{y - 12}" width="{track_w}" height="8" rx="4" fill="{BORDER}" fill-opacity=".7"/>'
            f'<rect x="{track_x}" y="{y - 12}" width="0" height="8" rx="4" fill="{colour}">'
            f'<animate attributeName="width" from="0" to="{num(max(6.0, track_w * weight))}" begin="{i * 0.12:.2f}s" '
            f'dur=".8s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect>'
        )
    out.append(_close())
    return "".join(out)


def projects(data: dict) -> str:
    """Up to two featured repositories, each with a ring showing its main language's share."""
    items = data.get("projects", [])[:2]
    out = [_open("Featured projects"), caption(28, 42, "PROJECTS"),
           f'<text x="28" y="64" font-family="{SANS}" font-size="12" fill="{MUTED}">pinned first, then by stars</text>']
    if data.get("sample"):
        out.append(sample_pill(W - 28 - 92, 24))
    if not items:
        out.append(_empty("No public projects yet."))
    ring_r = 19
    circumference = 2 * math.pi * ring_r
    for i, project in enumerate(items):
        y0 = 80 + i * 118
        colour = lang_color(project.get("color"), i)
        share = max(0.0, min(1.0, float(project.get("share") or 0)))
        out.append(
            f'<rect x="28" y="{y0}" width="414" height="108" rx="14" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<text x="44" y="{y0 + 28}" font-family="{SANS}" font-size="16" font-weight="700" '
            f'fill="{TEXT}">{esc(trunc(project["name"], 28))}</text>'
            f'<text x="44" y="{y0 + 48}" font-family="{SANS}" font-size="12" fill="{MUTED}">'
            f'{esc(trunc(project.get("description") or "No description yet.", 50))}</text>'
        )
        if share:
            cx, cy = 400, y0 + 36
            out.append(
                f'<g transform="rotate(-90 {cx} {cy})">'
                f'<circle cx="{cx}" cy="{cy}" r="{ring_r}" fill="none" stroke="{BORDER}" stroke-width="4"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{ring_r}" fill="none" stroke="{colour}" stroke-width="4" '
                f'stroke-linecap="round" stroke-dasharray="0 {circumference:.1f}">'
                f'<animate attributeName="stroke-dasharray" from="0 {circumference:.1f}" '
                f'to="{circumference * share:.1f} {circumference:.1f}" begin="{i * 0.2:.1f}s" dur="1s" fill="freeze"/>'
                f'</circle></g>'
                f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{MONO}" font-size="10.5" '
                f'font-weight="700" fill="{colour}">{share * 100:.0f}%</text>'
            )
        x = 44
        labels = ([project["language"]] if project.get("language") else []) + list(project.get("topics", []))[:2]
        for k, label in enumerate(labels):
            svg, width = chip(x, y0 + 58, label, colour if k == 0 else MINT, size=11, height=22, dot=(k == 0))
            out.append(svg)
            x += width + 8
        meta = fmt(project.get("stars", 0))
        updated = ago(project.get("pushed"))
        if updated:
            meta += f"   ·   updated {updated}"
        out.append(
            icon("star", 44, y0 + 85, YELLOW, 13)
            + f'<text x="62" y="{y0 + 96}" font-family="{MONO}" font-size="11" fill="{MUTED}">{esc(meta)}</text>'
        )
    out.append(_close())
    return "".join(out)


def stats(data: dict) -> str:
    """Four headline numbers for the profile."""
    login = data["login"]
    since = (data.get("created") or "")[:4]
    out = [_open("Profile stats"), caption(28, 42, "PROFILE STATS"),
           f'<text x="28" y="66" font-family="{MONO}" font-size="13" fill="{MINT}">@{esc(login)}'
           f'<tspan fill="{MUTED}">{f" · on GitHub since {since}" if since else ""}</tspan></text>']
    if data.get("sample"):
        out.append(sample_pill(W - 28 - 92, 24))
    items = [
        ("repo", data.get("public_repos", 0), "Repositories"),
        ("star", data.get("stars", 0), "Stars"),
        ("bars", data["calendar"]["total"], "Contributions"),
        ("people", data.get("followers", 0), "Followers"),
    ]
    for k, (glyph, value, label) in enumerate(items):
        x, y = 28 + (k % 2) * 214, 90 + (k // 2) * 108
        out.append(
            f'<rect x="{x}" y="{y}" width="200" height="96" rx="14" fill="{PANEL}" stroke="{BORDER}"/>'
            + icon(glyph, x + 18, y + 26, MINT, 28)
            + f'<text x="{x + 62}" y="{y + 50}" font-family="{SANS}" font-size="30" font-weight="800" '
              f'fill="{TEXT}">{esc(fmt(value))}</text>'
            + f'<text x="{x + 62}" y="{y + 72}" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" '
              f'fill="{MUTED}">{esc(label.upper())}</text>'
        )
    out.append(_close())
    return "".join(out)
