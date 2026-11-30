"""Animated SVG replay of the Opera Game (Morphy vs. Duke of Brunswick & Count Isouard, Paris 1858)."""
from __future__ import annotations

from common import BG, BORDER, MINT, MONO, MUTED, PANEL, PINK, SANS, TEXT, XMLNS, esc, frac, num, timed

SQ = 56
BX, BY = 36, 40
FILES = "abcdefgh"
INTRO, PLY, SLIDE, HOLD = 2.0, 1.1, 0.55, 5.0

LIGHT_SQ, DARK_SQ = "#1d3a5f", "#0f2742"
W_FILL, W_STROKE = "#e8fffb", "#0b1220"
B_FILL, B_STROKE = "#0e1b33", "#5eead4"

# (SAN, from, to[, (rook from, rook to)])
MOVES = [
    ("e4", "e2", "e4"), ("e5", "e7", "e5"),
    ("Nf3", "g1", "f3"), ("d6", "d7", "d6"),
    ("d4", "d2", "d4"), ("Bg4", "c8", "g4"),
    ("dxe5", "d4", "e5"), ("Bxf3", "g4", "f3"),
    ("Qxf3", "d1", "f3"), ("dxe5", "d6", "e5"),
    ("Bc4", "f1", "c4"), ("Nf6", "g8", "f6"),
    ("Qb3", "f3", "b3"), ("Qe7", "d8", "e7"),
    ("Nc3", "b1", "c3"), ("c6", "c7", "c6"),
    ("Bg5", "c1", "g5"), ("b5", "b7", "b5"),
    ("Nxb5", "c3", "b5"), ("cxb5", "c6", "b5"),
    ("Bxb5+", "c4", "b5"), ("Nbd7", "b8", "d7"),
    ("O-O-O", "e1", "c1", ("a1", "d1")), ("Rd8", "a8", "d8"),
    ("Rxd7", "d1", "d7"), ("Rxd7", "d8", "d7"),
    ("Rd1", "h1", "d1"), ("Qe6", "e7", "e6"),
    ("Bxd7+", "b5", "d7"), ("Nxd7", "f6", "d7"),
    ("Qb8+", "b3", "b8"), ("Nxb8", "d7", "b8"),
    ("Rd8#", "d1", "d8"),
]


def sq_xy(square: str) -> tuple[int, int]:
    return BX + FILES.index(square[0]) * SQ, BY + (8 - int(square[1])) * SQ


def play():
    """Replay MOVES on a board and work out when every piece moves or is captured."""
    board: dict[str, str] = {}
    info: dict[str, tuple[str, str, str]] = {}  # piece id -> (colour, kind, start square)
    for i, kind in enumerate("rnbqkbnr"):
        f = FILES[i]
        for square, colour, k in ((f"{f}1", "w", kind), (f"{f}2", "w", "p"), (f"{f}7", "b", "p"), (f"{f}8", "b", kind)):
            pid = f"{colour}{k}-{square}"
            board[square] = pid
            info[pid] = (colour, k, square)

    events: dict[str, list[tuple[float, float, str, str]]] = {pid: [] for pid in info}
    captured: dict[str, float] = {}
    plies = []
    for n, move in enumerate(MOVES):
        san, src, dst = move[:3]
        rook = move[3] if len(move) > 3 else None
        t0 = INTRO + n * PLY
        t1 = t0 + SLIDE
        mover = board.pop(src)
        if "x" in san:
            victim = board.pop(dst)  # raises if the square is empty
            assert info[victim][0] != info[mover][0], f"{san}: captured own piece"
            captured[victim] = t1
        else:
            assert dst not in board, f"{san}: square {dst} is occupied"
        board[dst] = mover
        events[mover].append((t0, t1, src, dst))
        if rook:
            rook_id = board.pop(rook[0])
            board[rook[1]] = rook_id
            events[rook_id].append((t0, t1, rook[0], rook[1]))
        plies.append((san, src, dst, t0))
    return info, events, captured, plies


def art(kind: str, fill: str, stroke: str) -> str:
    """Minimal vector chess pieces, drawn in a 56x56 square."""
    style = f'fill="{fill}" stroke="{stroke}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"'
    base = f'<rect x="12" y="42" width="32" height="7" rx="3.5" {style}/>'
    if kind == "p":
        return (
            f'<circle cx="28" cy="16" r="7.5" {style}/>'
            f'<path d="M20.5 42C20.5 33.5 24 29.5 28 24.5C32 29.5 35.5 33.5 35.5 42Z" {style}/>'
            f'<rect x="14" y="41" width="28" height="7" rx="3.5" {style}/>'
        )
    if kind == "r":
        return (
            base
            + f'<path d="M18 42L20.5 24H35.5L38 42Z" {style}/>'
            + f'<path d="M16 24V10H22.5V15H25.5V10H30.5V15H33.5V10H40V24Z" {style}/>'
        )
    if kind == "n":
        return (
            base
            + f'<path d="M15 44C15 38 17 34 22 31L16.5 30C14 29 13.5 26.5 15.5 24L22 17L22.5 10.5L28 14.5C38 15 44 24 43 44Z" {style}/>'
            + f'<circle cx="25.5" cy="20.5" r="1.5" fill="{stroke}"/>'
        )
    if kind == "b":
        return (
            base
            + f'<path d="M20 42C20 34 24 30 28 25C32 30 36 34 36 42Z" {style}/>'
            + f'<ellipse cx="28" cy="18" rx="6.5" ry="8.5" {style}/>'
            + f'<circle cx="28" cy="8" r="2.6" {style}/>'
            + f'<path d="M24.5 14.5L31.5 22" fill="none" stroke="{stroke}" stroke-width="1.8" stroke-linecap="round"/>'
        )
    if kind == "q":
        return (
            base
            + f'<path d="M17 42L13 19L21.5 30L28 14L34.5 30L43 19L39 42Z" {style}/>'
            + f'<circle cx="13" cy="17" r="3" {style}/><circle cx="28" cy="11.5" r="3" {style}/><circle cx="43" cy="17" r="3" {style}/>'
        )
    return (  # king
        base
        + f'<path d="M18 42C18 33 21 29 28 25C35 29 38 33 38 42Z" {style}/>'
        + f'<path d="M20 28H36L34 22H22Z" {style}/>'
        + f'<rect x="26" y="5" width="4" height="15" rx="1.5" {style}/>'
        + f'<rect x="22" y="9" width="12" height="4" rx="1.5" {style}/>'
    )


def build() -> str:
    info, events, captured, plies = play()
    n = len(plies)
    end_play = INTRO + n * PLY
    total = end_play + HOLD
    dur = f'dur="{num(total)}s" repeatCount="indefinite"'

    defs = "".join(
        f'<g id="{colour}{kind}">{art(kind, fill, stroke)}</g>'
        for colour, fill, stroke in (("w", W_FILL, W_STROKE), ("b", B_FILL, B_STROKE))
        for kind in "pnbrqk"
    )

    # board and coordinates
    board = []
    for f in range(8):
        for r in range(1, 9):
            x, y = BX + f * SQ, BY + (8 - r) * SQ
            colour = DARK_SQ if (f + r) % 2 else LIGHT_SQ
            board.append(f'<rect x="{x}" y="{y}" width="{SQ}" height="{SQ}" fill="{colour}"/>')
    for r in range(1, 9):
        board.append(
            f'<text x="{BX + 4}" y="{BY + (8 - r) * SQ + 13}" font-family="{MONO}" font-size="10" '
            f'fill="{MUTED}" fill-opacity=".7">{r}</text>'
        )
    for f in range(8):
        board.append(
            f'<text x="{BX + (f + 1) * SQ - 4}" y="{BY + 8 * SQ - 5}" text-anchor="end" font-family="{MONO}" '
            f'font-size="10" fill="{MUTED}" fill-opacity=".7">{FILES[f]}</text>'
        )

    # last-move highlight
    highlights = []
    for i, (_, src, dst, t0) in enumerate(plies):
        end = t0 + PLY if i < n - 1 else None
        for square in (src, dst):
            x, y = sq_xy(square)
            highlights.append(
                timed("rect", f'x="{x}" y="{y}" width="{SQ}" height="{SQ}" fill="{MINT}" fill-opacity=".28"', t0, end, total)
            )

    # pieces (pieces that never move are drawn first, later movers on top)
    pieces = []
    order = sorted(info, key=lambda pid: (bool(events[pid]), events[pid][0][0] if events[pid] else 0.0))
    for pid in order:
        colour, kind, start = info[pid]
        x0, y0 = sq_xy(start)
        anim = ""
        if events[pid]:
            keys, vals = [0.0], [(x0, y0)]
            for t0, t1, src, dst in events[pid]:
                keys += [t0 / total, t1 / total]
                vals += [sq_xy(src), sq_xy(dst)]
            keys.append(1.0)
            vals.append(vals[-1])
            anim += (
                f'<animateTransform attributeName="transform" type="translate" {dur} calcMode="linear" '
                f'keyTimes="{";".join(frac(k) for k in keys)}" '
                f'values="{";".join(f"{num(x)} {num(y)}" for x, y in vals)}"/>'
            )
        if pid in captured:
            anim += (
                f'<animate attributeName="opacity" {dur} calcMode="discrete" '
                f'keyTimes="0;{frac(captured[pid] / total)}" values="1;0"/>'
            )
        pieces.append(f'<g transform="translate({x0} {y0})"><use xlink:href="#{colour}{kind}"/>{anim}</g>')

    # side panel
    px = 520
    panel = [
        f'<text x="{px}" y="72" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{MINT}">CHESS REPLAY</text>',
        f'<text x="{px}" y="108" font-family="{SANS}" font-size="28" font-weight="800" fill="{TEXT}">The Opera Game</text>',
        f'<text x="{px}" y="132" font-family="{SANS}" font-size="13" fill="{MUTED}">Paul Morphy vs. Duke of Brunswick</text>',
        f'<text x="{px}" y="150" font-family="{SANS}" font-size="13" fill="{MUTED}">&amp; Count Isouard · Paris, 1858</text>',
        f'<rect x="{px}" y="168" width="324" height="76" rx="14" fill="{PANEL}" stroke="{BORDER}"/>',
        f'<text x="540" y="192" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{MUTED}">NOW PLAYING</text>',
        timed("text", f'x="540" y="230" font-family="{MONO}" font-size="22" font-weight="700" fill="{MINT}"',
              0, INTRO, total, "Starting position"),
    ]
    for i, (san, _, _, t0) in enumerate(plies):
        label = f"{i // 2 + 1}. {san}" if i % 2 == 0 else f"{i // 2 + 1}... {san}"
        end = t0 + PLY if i < n - 1 else None
        panel.append(
            timed("text", f'x="540" y="230" font-family="{MONO}" font-size="28" font-weight="700" fill="{MINT}"',
                  t0, end, total, esc(label))
        )
    panel.append(
        timed("text", f'x="826" y="230" text-anchor="end" font-family="{MONO}" font-size="13" font-weight="700" '
                      f'letter-spacing="2" fill="{PINK}"', plies[-1][3] + SLIDE, None, total, "CHECKMATE")
    )

    # move list that fills in as the game is played
    panel.append(f'<rect x="{px}" y="258" width="324" height="172" rx="14" fill="{PANEL}" stroke="{BORDER}"/>')
    char_w, x_start, y_start, line_h, max_chars = 7.8, 540, 286, 22, 36
    col = row = 0
    for i, (san, _, _, t0) in enumerate(plies):
        text = f"{i // 2 + 1}.{san}" if i % 2 == 0 else san
        if col and col + len(text) > max_chars:
            row, col = row + 1, 0
        fill = TEXT if i % 2 == 0 else "#b3c4dc"
        panel.append(
            timed("text", f'x="{num(x_start + col * char_w)}" y="{y_start + row * line_h}" font-family="{MONO}" '
                          f'font-size="13" fill="{fill}" textLength="{num(len(text) * char_w)}" '
                          f'lengthAdjust="spacingAndGlyphs"', t0 + SLIDE, None, total, esc(text))
        )
        col += len(text) + 1

    # progress bar and footer
    panel.append(f'<rect x="{px}" y="452" width="324" height="6" rx="3" fill="{BORDER}"/>')
    panel.append(
        f'<rect x="{px}" y="452" width="0" height="6" rx="3" fill="{MINT}">'
        f'<animate attributeName="width" {dur} calcMode="linear" keyTimes="0;{frac(INTRO / total)};{frac(end_play / total)};1" '
        f'values="0;0;324;324"/></rect>'
    )
    panel.append(
        f'<text x="{px}" y="486" font-family="{MONO}" font-size="11" fill="{MUTED}">Opera Game · {(n + 1) // 2} moves · 1-0</text>'
    )

    return (
        f'<svg {XMLNS} viewBox="0 0 880 520" width="880" height="520" role="img" '
        f'aria-label="Animated chess board replaying the Opera Game">'
        f'<title>Chess replay: the Opera Game</title>'
        f'<defs>{defs}<radialGradient id="glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{MINT}" stop-opacity=".16"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<rect width="880" height="520" rx="22" fill="{BG}"/>'
        f'<circle cx="260" cy="264" r="320" fill="url(#glow)"/>'
        f'<rect x="30" y="34" width="460" height="460" rx="12" fill="#0a1628" stroke="{BORDER}"/>'
        f'{"".join(board)}{"".join(highlights)}{"".join(pieces)}{"".join(panel)}'
        f'<rect x=".5" y=".5" width="879" height="519" rx="22" fill="none" stroke="{BORDER}"/>'
        f'</svg>'
    )
