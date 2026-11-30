# README artwork

The images in `assets/` are generated, not drawn by hand. They are animated SVGs: no JavaScript, no external fonts or services, so GitHub shows them exactly as they play here.

| File | What it does |
| --- | --- |
| `data/profile.json` | Single source of truth: profile numbers, contribution calendar, language shares, featured projects |
| `fetch_data.py` | Downloads live data from GitHub's GraphQL API and rewrites `profile.json` |
| `build_assets.py` | Renders `assets/*.svg` from `profile.json` and checks that each file is well-formed XML |
| `hero.py`, `contribution_city.py`, `space_shooter.py`, `chess_replay.py`, `cards.py` | One module per image |
| `common.py`, `calendar_data.py` | Shared colours, SMIL helpers and the calendar grid |

`.github/workflows/readme-assets.yml` runs both scripts every six hours (and whenever a script changes, or on demand from the Actions tab) and commits the result. While `profile.json` says `"sample": true` the images carry a SAMPLE badge; the first workflow run replaces the placeholder numbers with live ones.

## Run it locally

```sh
python .github/readme/build_assets.py                          # redraw assets/ from the data on disk
GH_TOKEN=<token> python .github/readme/fetch_data.py <login>   # pull live data first (optional)
```

Only the Python standard library is used. Edit `data/profile.json` to preview other numbers.

## What each image shows

- **profile.svg**: name, typed bio, top languages and headline numbers.
- **contribution-city.svg**: a tower for every day of the last year, taller on busier days.
- **space-shooter.svg**: the contribution calendar as a wave of invaders that the ship clears twice per loop.
- **chess-replay.svg**: Morphy's Opera Game (1858, public domain) replayed move by move.
- **languages.svg**: the five most used languages, counting every repository once.
- **projects.svg**: pinned repositories first, then the most starred. The ring is the share of the code in the main language.
- **stats.svg**: repositories, stars, contributions and followers.
