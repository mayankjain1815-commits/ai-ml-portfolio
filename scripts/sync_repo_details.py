#!/usr/bin/env python3
"""Sync repo_details.json from GitHub (gh CLI) and preserve manual notes.

Usage:
  cd mayank-portfolio-3d-atrium
  python3 scripts/sync_repo_details.py

Requires: `gh auth login` and network. Manual fields (frontend/backend/architecture/how_to_run,
featured_slots descriptions) are preserved by slug/url when present in existing repo_details.json.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "repo_details.json"
OWNER = "mayankjain1815-commits"


def run_gh(args: list[str]) -> str:
    try:
        p = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
        return p.stdout
    except FileNotFoundError:
        print("ERROR: gh CLI not found. Install GitHub CLI and run `gh auth login`.", file=sys.stderr)
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(e.stderr or str(e), file=sys.stderr)
        sys.exit(1)


def load_existing() -> dict:
    if OUT.exists():
        with open(OUT, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def index_manual(existing: dict) -> tuple[dict, dict]:
    by_slug = {}
    for item in existing.get("all_repos", []):
        sl = (item.get("slug") or "").lower()
        if sl:
            by_slug[sl] = item
    for item in existing.get("featured_slots", []):
        sl = (item.get("slug") or "").lower()
        if sl:
            by_slug[sl] = item
    return by_slug, {}


def main() -> None:
    existing = load_existing()
    manual_by_slug, _ = index_manual(existing)

    print(f"Fetching repos for {OWNER} via gh api ...")
    raw = run_gh([
        "api",
        f"users/{OWNER}/repos?per_page=100&sort=updated",
        "--paginate",
        "--jq",
        ".[] | {name, full_name, html_url, description, language, license: (.license.key // null), stargazers_count, forks_count, topics, fork, updated_at, pushed_at}",
    ])
    # gh --paginate with --jq may output multiple JSON objects; parse line-delimited
    repos = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            repos.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    all_repos = []
    for r in repos:
        slug = r.get("name") or ""
        slug_l = slug.lower()
        manual = manual_by_slug.get(slug_l, {})
        desc = r.get("description") or ""
        entry = {
            "slug": slug,
            "name": slug,
            "url": r.get("html_url") or f"https://github.com/{OWNER}/{slug}",
            "language": r.get("language") or manual.get("language") or "—",
            "license": (r.get("license") if isinstance(r.get("license"), str) else None) or manual.get("license") or "—",
            "stars": int(r.get("stargazers_count") or 0),
            "forks": int(r.get("forks_count") or 0),
            "topics": r.get("topics") or manual.get("topics") or [],
            "description": desc or manual.get("description") or manual.get("summary") or "",
            "fork": bool(r.get("fork")),
            "updated_at": r.get("updated_at"),
            "pushed_at": r.get("pushed_at"),
            "category": manual.get("category") or "Other",
        }
        # Preserve rich manual fields
        for k in ("frontend", "backend", "architecture", "how_to_run", "summary", "upstream", "note", "slot", "title"):
            if k in manual and manual[k]:
                entry[k] = manual[k]
        if "summary" in manual and "summary" not in entry:
            entry["summary"] = manual["summary"]
        all_repos.append(entry)

    all_repos.sort(key=lambda x: (x.get("category") or "", (x.get("name") or "").lower()))

    out = {
        "meta": {
            "owner": OWNER,
            "synced_via": "scripts/sync_repo_details.py (gh api)",
            "notes": existing.get("meta", {}).get("notes", "Update manual frontend/backend/architecture in this file or via overlay; script preserves them by slug.")
        },
        "featured_slots": existing.get("featured_slots", []),
        "all_repos": all_repos,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Wrote {OUT} ({len(all_repos)} repos). Manual fields preserved for matching slugs.")


if __name__ == "__main__":
    main()
