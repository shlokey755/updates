"""Shared palette and tiny helpers for the SVG generators (standard library only)."""
from __future__ import annotations

from datetime import datetime, timezone
from xml.sax.saxutils import escape

BG = "#0b1220"
PANEL = "#0f1a2e"
BORDER = "#1f2f4d"
TEXT = "#e6edf7"
MUTED = "#8aa0bf"
MINT = "#5eead4"
GREEN = "#34d399"
PURPLE = "#a78bfa"
ORANGE = "#fb923c"
YELLOW = "#facc15"
BLUE = "#60a5fa"
PINK = "#f472b6"

# Used when GitHub does not report a colour for a language.
FALLBACK = [MINT, PURPLE, ORANGE, BLUE, YELLOW, PINK]

# Contribution levels, from an empty day to the busiest days.
LEVELS = ["#14233a", "#13806f", "#1aa892", "#34d3b8", "#9ff5e6"]

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "Inter, 'Segoe UI', system-ui, -apple-system, Roboto, Helvetica, Arial, sans-serif"

XMLNS = 'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'


# --- text and number formatting -------------------------------------------------------------

def esc(text) -> str:
    return escape(str(text), {'"': "&quot;"})


def num(value: float) -> str:
    """Compact number formatting for SVG attributes."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def frac(value: float) -> str:
    """keyTimes value: five decimals, clamped to [0, 1]."""
    return f"{min(1.0, max(0.0, value)):.5f}"


def short(n) -> str:
    n = int(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1_000:
        return f"{n / 1_000:.1f}k".replace(".0k", "k")
    return str(n)


def fmt(n) -> str:
    """1,170 for ordinary counts, 12k once they get long."""
    n = int(n)
    return f"{n:,}" if n < 10_000 else short(n)


def trunc(text, limit: int) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def ago(iso: str | None, now: datetime | None = None) -> str:
    """'2026-11-27T09:12:00Z' -> '1d ago'"""
    now = now or datetime.now(timezone.utc)
    try:
        then = datetime.fromisoformat((iso or "").replace("Z", "+00:00"))
    except ValueError:
        return ""
    seconds = max(0, int((now - then).total_seconds()))
    if seconds < 3600:
        return "just now" if seconds < 300 else f"{seconds // 60}m ago"
    if seconds < 86400:
        return f"{seconds // 3600}h ago"
    if seconds < 86400 * 14:
        return f"{seconds // 86400}d ago"
    if seconds < 86400 * 60:
        return f"{seconds // (86400 * 7)}w ago"
    return f"{seconds // (86400 * 30)}mo ago"


def display_name(data: dict) -> str:
    """The profile name, or the login when the name has no letters or digits in it."""
    name = (data.get("name") or "").strip()
    return name if any(ch.isalnum() for ch in name) else data["login"]


def lang_color(color: str | None, index: int = 0) -> str:
    return color if color and color.startswith("#") and len(color) == 7 else FALLBACK[index % len(FALLBACK)]


def shade(hex_color: str, factor: float) -> str:
    """factor < 1 darkens; factor > 1 lightens towards white."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    if factor <= 1:
        r, g, b = (int(c * factor) for c in (r, g, b))
    else:
        t = factor - 1
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


class Rng:
    """Tiny deterministic generator so committed artwork does not change between runs."""

    def __init__(self, seed: int):
        self.state = (seed & 0x7FFFFFFF) or 1

    def random(self) -> float:
        self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
        return self.state / 0x7FFFFFFF


# --- SMIL helpers ---------------------------------------------------------------------------

def window(start: float, end: float | None, total: float) -> str:
    """SMIL opacity animation: visible from `start` to `end` seconds of a `total`-second loop."""
    base = f'attributeName="opacity" calcMode="discrete" dur="{num(total)}s" repeatCount="indefinite"'
    if start <= 0:
        return f'<animate {base} keyTimes="0;{frac(end / total)}" values="1;0"/>'
    if end is None or end >= total:
        return f'<animate {base} keyTimes="0;{frac(start / total)}" values="0;1"/>'
    return f'<animate {base} keyTimes="0;{frac(start / total)};{frac(end / total)}" values="0;1;0"/>'


def timed(tag: str, attrs: str, start: float, end: float | None, total: float, inner: str = "") -> str:
    """An element that is only visible between `start` and `end` seconds of the loop."""
    opacity = "1" if start <= 0 else "0"
    return f'<{tag} {attrs} opacity="{opacity}">{inner}{window(start, end, total)}</{tag}>'


# --- small drawing pieces shared by the cards -----------------------------------------------

_ICONS = {
    "repo": '<rect x="5.5" y="3.5" width="13" height="17" rx="2"/><path d="M5.5 16.5h13M9.5 7.5h5"/>',
    "star": '<path d="M12 3.6l2.6 5.4 5.9.8-4.3 4.1 1.1 5.9L12 17l-5.3 2.8 1.1-5.9-4.3-4.1 5.9-.8z"/>',
    "bars": '<path d="M5 20V12M10 20V6M15 20V10M20 20V4"/>',
    "people": (
        '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 20c0-3.3 2.4-5.4 5.5-5.4s5.5 2.1 5.5 5.4"/>'
        '<path d="M16 5.3a3.2 3.2 0 0 1 0 5.6M18.8 14.9c1.5.8 2.5 2.6 2.5 5.1"/>'
    ),
}


def icon(name: str, x: float, y: float, color: str, size: float = 26) -> str:
    """Line icon drawn in a 24x24 box and scaled to `size`."""
    return (
        f'<g transform="translate({num(x)} {num(y)}) scale({num(size / 24)})" fill="none" stroke="{color}" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{_ICONS[name]}</g>'
    )


def chip(x: float, y: float, text: str, color: str, size: float = 12, height: float = 26,
         dot: bool = True) -> tuple[str, float]:
    """Rounded pill with an optional colour dot. Returns (svg, width)."""
    text = trunc(text, 18)
    left = 26 if dot else 12
    width = left + len(text) * size * 0.6 + 10
    parts = [
        f'<rect x="{num(x)}" y="{num(y)}" width="{num(width)}" height="{num(height)}" rx="{num(height / 2)}" '
        f'fill="{color}" fill-opacity=".1" stroke="{color}" stroke-opacity=".45"/>'
    ]
    if dot:
        parts.append(f'<circle cx="{num(x + 14)}" cy="{num(y + height / 2)}" r="4" fill="{color}"/>')
    parts.append(
        f'<text x="{num(x + left)}" y="{num(y + height / 2 + size * 0.35)}" font-family="{MONO}" '
        f'font-size="{num(size)}" fill="{TEXT}">{esc(text)}</text>'
    )
    return "".join(parts), width


def caption(x: float, y: float, text: str, anchor: str = "start", color: str = MINT) -> str:
    """The spaced-out mono label every card starts with."""
    return (
        f'<text x="{num(x)}" y="{num(y)}" text-anchor="{anchor}" font-family="{MONO}" font-size="12" '
        f'font-weight="700" letter-spacing="3" fill="{color}">{esc(text)}</text>'
    )


def sample_pill(x: float, y: float) -> str:
    """Badge shown on compact cards while they still hold placeholder data."""
    return (
        f'<g transform="translate({num(x)} {num(y)})">'
        f'<rect width="92" height="20" rx="10" fill="{YELLOW}" fill-opacity=".1" stroke="{YELLOW}" stroke-opacity=".5"/>'
        f'<text x="46" y="13.5" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="1.5" '
        f'fill="{YELLOW}">SAMPLE</text></g>'
    )
