#!/usr/bin/env python3
"""Render the README artwork (animated SVGs) from data/profile.json.

    python .github/readme/build_assets.py                      # writes assets/*.svg
    python .github/readme/build_assets.py --out /tmp/preview   # somewhere else

Every file is parsed as XML before anything is written, so a bug can never publish a broken image.
Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from xml.dom import minidom

import cards
import chess_replay
import contribution_city
import hero
import space_shooter
from calendar_data import Calendar

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def render(data: dict) -> dict[str, str]:
    """File name -> SVG source for every image the README templates use."""
    cal = Calendar.from_profile(data)
    return {
        "profile.svg": hero.build(data),
        "contribution-city.svg": contribution_city.build(cal),
        "space-shooter.svg": space_shooter.build(cal),
        "chess-replay.svg": chess_replay.build(),
        "languages.svg": cards.languages(data),
        "projects.svg": cards.projects(data),
        "stats.svg": cards.stats(data),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=HERE / "data" / "profile.json",
                        help="profile data (default: %(default)s)")
    parser.add_argument("--out", type=Path, default=ROOT / "assets", help="output folder (default: %(default)s)")
    args = parser.parse_args()

    data = json.loads(args.data.read_text(encoding="utf-8"))
    files = render(data)
    for name, svg in files.items():
        try:
            minidom.parseString(svg.encode("utf-8"))
        except Exception as err:  # xml.parsers.expat.ExpatError and friends
            raise SystemExit(f"{name} is not well-formed XML: {err}")

    args.out.mkdir(parents=True, exist_ok=True)
    for name, svg in files.items():
        path = args.out / name
        unchanged = path.exists() and path.read_text(encoding="utf-8") == svg
        if not unchanged:
            path.write_text(svg, encoding="utf-8")
        print(f"{'unchanged' if unchanged else 'written':<9} {name} ({len(svg) / 1024:.0f} KB)")
    print(f"{data['login']}: {data['calendar']['total']} contributions"
          f"{' (sample data)' if data.get('sample') else ''}")


if __name__ == "__main__":
    main()
