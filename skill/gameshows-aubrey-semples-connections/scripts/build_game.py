#!/usr/bin/env python3
"""Check every episode and build the playable Aubrey Semple's Connections game.

Usage:
    python3 build_game.py --check                       # validate episodes/*.json only
    python3 build_game.py --local  "OUT.html"            # full HTML file to double-click and play offline-ish
    python3 build_game.py --artifact "OUT.html"          # same page without the <html>/<head> skeleton (Artifact publish adds it)

Episodes come from ../episodes/*.json (sorted by "number"). The template is ../game/template.html; its
data block between /*EPISODES-START*/ and /*EPISODES-END*/ is replaced with the episodes.

Checks (any failure stops the build):
  - 3 qualifying games + final + super; every board has 4 groups of 4 and 16 different tiles
  - every Opening Connection has 6 questions on the 5-10-15-20-25-30 ladder, each with an answer
  - no group (same four words) repeats across episodes
Warnings: a missing qualifying or Final tiebreaker; a tile that also appears on another board in the same episode.
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LADDER = [5, 10, 15, 20, 25, 30]


def load_episodes():
    eps = []
    for path in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json"))):
        with open(path, encoding="utf-8") as f:
            e = json.load(f)
        e["_file"] = os.path.basename(path)
        eps.append(e)
    eps.sort(key=lambda e: e.get("number", 0))
    return eps


def boards(e):
    out = [(g["label"], g["board"]) for g in e["games"]]
    out += [("Final", e["final"]["board"]), ("Super", e["super"]["board"])]
    return out


def check(eps):
    errors, warnings, seen_groups = [], [], {}
    for e in eps:
        tag = f"{e.get('title', e['_file'])}"
        if len(e.get("games", [])) != 3:
            errors.append(f"{tag}: needs 3 qualifying games")
            continue
        openings = [(g["label"], g["opening"]) for g in e["games"]] + [("Final", e["final"]["opening"])]
        for label, o in openings:
            qs = o.get("questions", [])
            if [q.get("secs") for q in qs] != LADDER:
                errors.append(f"{tag} {label}: Opening Connection must be 6 questions at 5-30 seconds")
            for q in qs:
                if not q.get("q") or not q.get("a"):
                    errors.append(f"{tag} {label}: a question or answer is blank")
            if not o.get("subject"):
                errors.append(f"{tag} {label}: missing subject")
        if not e["final"].get("tiebreaker"):
            warnings.append(f"{tag}: no Final tiebreaker (the host picks one live)")
        if not e.get("qualTiebreaker"):
            warnings.append(f"{tag}: no qualifying tiebreaker (the host asks one live if needed)")
        tiles_by_board = {}
        for label, b in boards(e):
            if len(b) != 4 or any(len(g.get("words", [])) != 4 for g in b):
                errors.append(f"{tag} {label}: board must be 4 groups of 4")
                continue
            words = [w.strip().upper() for g in b for w in g["words"]]
            dupes = {w for w in words if words.count(w) > 1}
            if dupes:
                errors.append(f"{tag} {label}: repeated tile(s) {sorted(dupes)}")
            tiles_by_board[label] = set(words)
            for g in b:
                key = tuple(sorted(w.strip().upper() for w in g["words"]))
                where = f"{tag} {label} '{g['category']}'"
                if key in seen_groups:
                    errors.append(f"{where} repeats {seen_groups[key]}")
                seen_groups[key] = where
        labels = list(tiles_by_board)
        for i, a in enumerate(labels):
            for b2 in labels[i + 1:]:
                both = tiles_by_board[a] & tiles_by_board[b2]
                if both:
                    warnings.append(f"{tag}: {sorted(both)} on both {a} and {b2}")
    return errors, warnings


def build(eps, template_path, local):
    with open(template_path, encoding="utf-8") as f:
        tpl = f.read()
    start, end = "/*EPISODES-START*/", "/*EPISODES-END*/"
    a, b = tpl.index(start) + len(start), tpl.index(end)
    clean = [{k: v for k, v in e.items() if not k.startswith("_")} for e in eps]
    data = json.dumps(clean, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    page = tpl[:a] + data + tpl[b:]
    if not local:
        return page
    split = page.index('<div id="app">')
    head, body = page[:split], page[split:]
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            '<style>[hidden]{display:none!important}</style>\n' + head + '</head>\n<body>\n' + body + '\n</body>\n</html>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--local")
    ap.add_argument("--artifact")
    a = ap.parse_args()
    eps = load_episodes()
    errors, warnings = check(eps)
    print(f"{len(eps)} episodes: " + ", ".join(f"{e['title']}" for e in eps))
    for w in warnings:
        print("  warning:", w)
    if errors:
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)
    print("  all checks passed")
    tpl = os.path.join(ROOT, "game", "template.html")
    for out, local in ((a.local, True), (a.artifact, False)):
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(build(eps, tpl, local))
            print("wrote", out)


if __name__ == "__main__":
    main()
