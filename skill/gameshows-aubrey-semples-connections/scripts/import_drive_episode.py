#!/usr/bin/env python3
"""Turn Aubrey's Google Drive episode docs into an episode JSON for the game.

Aubrey preps each episode in Drive as three Google Docs. Export each as plain text
(File > Download > Plain text, or https://docs.google.com/document/d/<ID>/export?format=txt):

    Puzzle Sheets - Episode N              -> --puzzles
    Opening Connection Questions & Answers -> --questions
    Contestant Card - Episode N            -> --card

Usage:
    python3 import_drive_episode.py --number 19 --puzzles P.txt --questions Q.txt --card C.txt OUT.json

Fixes it makes (each one is listed in the JSON's "notes"): trims spaces, fixes a short list of
known typos (FIXES below). It never invents content: a missing tiebreaker stays missing, and the
game falls back to a host-entered one.
"""
import argparse
import json
import re
import sys

SECTIONS = ["Game 1", "Game 2", "Game 3", "Final", "Super"]

# Known typos in Aubrey's sheets. Key: exact text as typed. Value: corrected text.
FIXES = {
    "Empandada": "Empanada",
    "Espirit": "Esprit",
    "Clock-And-Dagger": "Cloak-And-Dagger",
    "Capy May": "Cape May",
}


def clean(line):
    return line.replace("﻿", "").replace("\r", "").strip()


def fix(text, notes, where):
    if text in FIXES:
        notes.append(f"{where}: '{text}' corrected to '{FIXES[text]}'")
        return FIXES[text]
    return text


def parse_puzzles(path, notes):
    lines = [clean(l) for l in open(path, encoding="utf-8")]
    boards, current, cells = {}, None, []

    def flush():
        if current is None:
            return
        body = [c for c in cells if c and not re.fullmatch(r"Word \d", c) and not set(c) <= {"_"}]
        if len(body) != 20:
            sys.exit(f"{current}: expected 20 cells (4 groups x 5), found {len(body)}: {body}")
        groups = []
        for i in range(0, 20, 5):
            cat = fix(body[i], notes, f"{current} category")
            words = [fix(w, notes, f"{current} word") for w in body[i + 1:i + 5]]
            groups.append({"category": cat, "words": words})
        boards[current] = groups

    for line in lines:
        if line in SECTIONS:
            flush()
            current, cells = line, []
        elif current is not None:
            cells.append(line)
    flush()
    missing = [s for s in SECTIONS if s not in boards]
    if missing:
        sys.exit(f"Puzzle sheet is missing: {missing}")
    return boards


def parse_questions(path, notes):
    lines = [clean(l) for l in open(path, encoding="utf-8")]
    sets, order, current = {}, [], None
    for i, line in enumerate(lines):
        m = re.match(r"^(Game [123]|Final(?: Opening Connection)?)\s*:\s*(.+)$", line)
        if m:
            key = "Final" if m.group(1).startswith("Final") else m.group(1)
            current = key
            order.append(key)
            sets[key] = {"subject": m.group(2).strip(), "questions": []}
            continue
        m = re.match(r"^(\d+)\s*Seconds?$", line, re.I)
        if m and current:
            q = lines[i + 1] if i + 1 < len(lines) else ""
            a = lines[i + 2] if i + 2 < len(lines) else ""
            sets[current]["questions"].append({"secs": int(m.group(1)), "q": q, "a": a})
    for key in ["Game 1", "Game 2", "Game 3", "Final"]:
        if key not in sets:
            sys.exit(f"Questions doc is missing the {key} set")
        got = [q["secs"] for q in sets[key]["questions"]]
        if got != [5, 10, 15, 20, 25, 30]:
            sys.exit(f"{key}: expected 5-30 second ladder, found {got}")
    return sets


def parse_person(text):
    parts = [p.strip() for p in text.split(" - ")]
    person = {"name": parts[0], "job": parts[1] if len(parts) > 1 else "", "home": parts[2] if len(parts) > 2 else ""}
    return person


def parse_card(path):
    lines = [clean(l) for l in open(path, encoding="utf-8")]
    timer, champion, challengers, mode = None, None, [], None
    for line in lines:
        m = re.search(r"Super Connection Timer:\s*(\d+)", line)
        if m:
            timer = int(m.group(1))
        elif line.lower().startswith("champion"):
            mode = "champ"
        elif line.lower().startswith("challenger"):
            mode = "chal"
        elif line and mode == "champ":
            m = re.match(r"^(\d+)\s*Wins?\s*-\s*(.+)$", line, re.I)
            if m:
                rest = [p.strip() for p in m.group(2).split(" - ")]
                money = next((p for p in rest if p.startswith("$")), "$0")
                champion = {"name": rest[0], "job": rest[1] if len(rest) > 1 else "",
                            "home": rest[2] if len(rest) > 2 else "", "wins": int(m.group(1)),
                            "total": int(re.sub(r"[^\d]", "", money) or 0)}
        elif line and mode == "chal":
            challengers.append(parse_person(re.sub(r"^\d+\.\s*", "", line)))
    return timer, champion, challengers


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--number", type=int, required=True)
    ap.add_argument("--puzzles", required=True)
    ap.add_argument("--questions", required=True)
    ap.add_argument("--card", required=True)
    ap.add_argument("--rev", default="", help="Questions doc revision label, e.g. 11/16/26")
    ap.add_argument("out")
    a = ap.parse_args()

    notes = []
    boards = parse_puzzles(a.puzzles, notes)
    qs = parse_questions(a.questions, notes)
    timer, champion, challengers = parse_card(a.card)

    ep = {
        "id": f"ep{a.number}",
        "number": a.number,
        "title": f"Episode {a.number}",
        "source": "Aubrey's Google Drive prep docs (Puzzle Sheets, Opening Connection Questions & Answers"
                  + (f" Rev. {a.rev}" if a.rev else "") + ", Contestant Card)",
        "superTimer": timer or 30,
        "champion": champion,
        "challengers": challengers,
        "games": [
            {"label": g, "opening": qs[g], "board": boards[g]} for g in ["Game 1", "Game 2", "Game 3"]
        ],
        "final": {"opening": qs["Final"], "tiebreaker": None, "board": boards["Final"]},
        "super": {"board": boards["Super"]},
        "notes": notes,
    }
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(ep, f, indent=2, ensure_ascii=False)
    print(f"Wrote {a.out}: {len(challengers)} challengers, champion={'yes' if champion else 'none'}, "
          f"super timer {ep['superTimer']}s, {len(notes)} fixes")
    for n in notes:
        print("  fix:", n)


if __name__ == "__main__":
    main()
