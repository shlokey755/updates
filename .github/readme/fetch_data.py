#!/usr/bin/env python3
"""Download live GitHub data for one user and save it as data/profile.json.

    GH_TOKEN=... python .github/readme/fetch_data.py <login>

The workflow runs this with the built-in GITHUB_TOKEN and then runs build_assets.py.
`--fixture user.json` reads a saved GraphQL `user` object instead of calling the API (offline tests).
Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

API = "https://api.github.com/graphql"
OUT = Path(__file__).resolve().parent / "data" / "profile.json"
FEATURED = 2     # projects shown on the projects card
LANGUAGES = 5    # rows shown on the language card

QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    bio
    createdAt
    followers { totalCount }
    following { totalCount }
    allRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      nodes {
        name
        description
        url
        stargazerCount
        pushedAt
        primaryLanguage { name color }
        repositoryTopics(first: 2) { nodes { topic { name } } }
        languages(first: 1, orderBy: {field: SIZE, direction: DESC}) { totalSize edges { size } }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) { nodes { ... on Repository { name } } }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount } }
      }
    }
  }
}
"""


def fetch(login: str, token: str) -> dict:
    """Run the GraphQL query and return the `user` object."""
    request = urllib.request.Request(
        API,
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "readme-visuals"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as err:
        raise SystemExit(f"GitHub answered HTTP {err.code}: {err.read().decode(errors='replace')[:300]}")
    except urllib.error.URLError as err:
        raise SystemExit(f"could not reach GitHub: {err.reason}")
    user = (payload.get("data") or {}).get("user")
    if payload.get("errors") or not user:
        raise SystemExit(f"GitHub returned an error: {json.dumps(payload.get('errors') or payload)[:500]}")
    return user


def project(repo: dict) -> dict:
    language = repo.get("primaryLanguage") or {}
    sizes = repo.get("languages") or {}
    total = sizes.get("totalSize") or 0
    biggest = ((sizes.get("edges") or [{}])[0]).get("size") or 0
    return {
        "name": repo["name"],
        "description": repo.get("description") or "",
        "stars": repo["stargazerCount"],
        "language": language.get("name") or "",
        "color": language.get("color") or "",
        "share": round(biggest / total, 3) if total else 0,       # the ring: main language's share of the code
        "pushed": repo.get("pushedAt") or "",
        "topics": [node["topic"]["name"] for node in repo["repositoryTopics"]["nodes"]][:2],
        "url": repo["url"],
    }


def shape(user: dict) -> dict:
    """GraphQL `user` object -> the layout of data/profile.json."""
    repos = user["repositories"]["nodes"]

    # every repository counts once, under its primary language
    counts: Counter = Counter()
    colours: dict[str, str | None] = {}
    for repo in repos:
        language = repo.get("primaryLanguage")
        if language:
            counts[language["name"]] += 1
            colours[language["name"]] = language.get("color")
    total = sum(counts.values())
    languages = [
        {"name": name, "color": colours[name], "weight": round(count / total, 4)}
        for name, count in counts.most_common(LANGUAGES)
    ]

    # pinned repositories first, then the most starred ones
    by_name = {repo["name"]: repo for repo in repos}
    pinned = [by_name[node["name"]] for node in user["pinnedItems"]["nodes"] if node and node.get("name") in by_name]
    chosen = (pinned + [repo for repo in repos if repo not in pinned])[:FEATURED]

    calendar = user["contributionsCollection"]["contributionCalendar"]
    return {
        "login": user["login"],
        "name": user.get("name") or "",
        "bio": user.get("bio") or "",
        "created": user["createdAt"][:10],
        "sample": False,
        "followers": user["followers"]["totalCount"],
        "following": user["following"]["totalCount"],
        "public_repos": user["allRepos"]["totalCount"],
        "stars": sum(repo["stargazerCount"] for repo in repos),
        "calendar": {
            "total": calendar["totalContributions"],
            "weeks": [
                [[day["date"], day["weekday"], day["contributionCount"]] for day in week["contributionDays"]]
                for week in calendar["weeks"]
            ],
        },
        "languages": languages,
        "projects": [project(repo) for repo in chosen],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("login", nargs="?", default=os.environ.get("GITHUB_USER", ""), help="GitHub username")
    parser.add_argument("--out", type=Path, default=OUT, help="where to save the data (default: %(default)s)")
    parser.add_argument("--fixture", type=Path, help="read a saved GraphQL user object instead of calling the API")
    args = parser.parse_args()

    if args.fixture:
        user = json.loads(args.fixture.read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not args.login or not token:
            raise SystemExit("usage: GH_TOKEN=... python fetch_data.py <login>")
        user = fetch(args.login, token)

    data = shape(user)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"saved {data['login']}: {data['public_repos']} repositories, {data['stars']} stars, "
          f"{data['calendar']['total']} contributions -> {args.out}")


if __name__ == "__main__":
    main()
