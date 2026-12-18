#!/usr/bin/env python3
"""Generate every SVG (dark + light) and README.md.

Usage:
  python scripts/build.py            # real data; needs GH_TOKEN (and GH_USER, defaults to config username)
  python scripts/build.py --demo     # sample data, no network needed for the API (icons still download)
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import about, connect, github_data, heatmap, hero, portrait, projects, stack, stats  # noqa: E402
from theme import THEMES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def picture(name, alt, width="100%", href=None):
    version = ""
    if name == "about" or name.startswith("portrait-trail-"):
        content = (ROOT / "assets" / "dark" / f"{name}.svg").read_bytes()
        version = "?v=" + hashlib.sha256(content).hexdigest()[:10]
    img = f'<img alt="{alt}" src="assets/dark/{name}.svg{version}" width="{width}">'
    return f'<a href="{href}">{img}</a>' if href else img


def pick_projects(cfg, data):
    pc = cfg["projects"]
    skip = {n.lower() for n in pc.get("exclude", [])}
    by_name = {r["name"]: r for r in data["recent"]}
    ordered = [by_name[n] for n in pc.get("pin_first", []) if n in by_name]
    ordered += [r for r in data["pinned"] if r["name"] not in {o["name"] for o in ordered}]
    ordered += [r for r in data["recent"] if r["name"] not in {o["name"] for o in ordered}]
    ordered = [r for r in ordered if r["name"].lower() not in skip]
    return ordered[: pc.get("max", 4)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    cfg = json.loads((ROOT / "config.json").read_text())

    if args.demo:
        data = github_data.demo()
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        user = os.environ.get("GH_USER") or cfg["username"]
        if token:
            try:
                data = github_data.fetch(user, token)
            except Exception as e:
                print("GitHub API failed:", e)
                sys.exit(1)  # keep the previous SVGs rather than overwrite with zeros
        else:
            print("No GH_TOKEN set -> building with empty stats (use --demo for sample data)")
            data = github_data.empty()

    levels = portrait.build_levels(cfg, ROOT)
    banner = f"portrait-trail-{len(levels)}"
    chosen = pick_projects(cfg, data)
    cards = chosen[:] + [None] * max(0, 2 - len(chosen))  # always at least 2 cards
    cards = cards[: max(2, len(chosen))]

    for name, t in THEMES.items():
        out = ROOT / "assets" / name
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("project-*.svg"):
            old.unlink()
        files = {
            banner: hero.build(cfg, levels, t),
            "about": about.build(cfg, t),
            "stack-glow": stack.build(cfg, t, ROOT),
            "stats-flash": stats.build(cfg, data, t),
            "contributions": heatmap.build(cfg, data, t),
            **connect.build(cfg, data, t),
        }
        for i, r in enumerate(cards):
            files[f"project-inset-{i}"] = projects.card(r, t, i, len(cards)) if r else projects.placeholder(t, i, len(cards))
        for fname, content in files.items():
            (out / f"{fname}.svg").write_text(content, encoding="utf-8")
        print(f"[{name}] wrote {len(files)} svgs")

    proj_html = "\n".join(
        picture(f"project-inset-{i}", f"Project: {r['name'] if r else 'coming soon'}", "49%", r["url"] if r else None)
        for i, r in enumerate(cards)
    )
    tpl = (ROOT / "README.template.md").read_text(encoding="utf-8")
    repl = {
        "{{hero}}": picture(banner, f"{cfg['display_name']} — {cfg['tagline']}"),
        "{{about}}": picture("about", "About me as a git log"),
        "{{stack}}": picture("stack-glow", "Technology stack"),
        "{{stats}}": picture("stats-flash", "GitHub stats"),
        "{{heatmap}}": picture("contributions", "Contribution heatmap and streaks"),
        "{{projects}}": proj_html,
        "{{connect}}": (
            picture("flush-top", "Git push", "60%")
            + picture("pulse-linkedin", "Connect on LinkedIn", "20%", cfg["linkedin"])
            + picture("pulse-devpost", "View my Devpost projects", "20%", cfg["devpost"])
            + "<br>"
            + picture("flush-bottom", "Push progress", "60%")
            + picture("pulse-github", "GitHub profile", "20%", f"https://github.com/{cfg['username']}")
            + picture("pulse-email", f"Email {cfg['email']}", "20%", f"mailto:{cfg['email']}")
        ).replace("<img ", '<img align="top" '),
    }
    for k, v in repl.items():
        tpl = tpl.replace(k, v)
    (ROOT / "README.md").write_text(tpl, encoding="utf-8")
    print("wrote README.md")


if __name__ == "__main__":
    main()
