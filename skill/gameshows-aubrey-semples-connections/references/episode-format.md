# Episode files and the game

## Where things live
| Path | What it is |
|---|---|
| `episodes/ep<N>.json` | One episode. The build embeds every file here into the game. |
| `game/template.html` | The game engine (host-mode web page). Episode data goes between `/*EPISODES-START*/` and `/*EPISODES-END*/`. |
| `scripts/build_game.py` | Checks all episodes, then writes the game: `--local` (double-click file) and/or `--artifact` (page for the Artifact tool). |
| `scripts/make_host_sheet.py` | One PDF host sheet per episode (needs reportlab). |
| `scripts/import_drive_episode.py` | Turns Aubrey's three Drive prep docs (exported as text) into an episode JSON. |
| `bank/connections-puzzles-2026-11-19.csv` | Copy of Aubrey's "Connections Puzzles" sheet (2,006 groups). Re-download for a fresh copy. |
| `drive-exports/` | Text exports of the Drive docs used so far. |
| `~/Desktop/Aubrey Semple's Connections/` | What Aubrey plays: the HTML game, `Host Sheets/`, `Episode Files/`, `How to Play.txt`. |
| https://claude.ai/artifact/ReZezSWbrX7EtaHzNqgmY8 | The published game. Republish to this URL (pass it as `url` from a new conversation). |

## Episode JSON
```json
{
  "id": "ep20", "number": 20, "title": "Episode 20",
  "source": "Written by Clyde ... | Aubrey's Google Drive prep docs ...",
  "superTimer": null,                     // number from a Drive card, or null = carry over from the last show
  "champion": null,                       // or {"name","job","home","wins","total"} from a Drive card
  "challengers": [                        // 2 + an alternate, or 3
    {"name": "Darnell Whitfield", "job": "A middle school band director", "home": "Columbus, OH"},
    {"name": "Priya Raman", "job": "A hospital pharmacist", "home": "Raleigh, NC"},
    {"name": "Colleen Murtagh", "job": "A ferry deckhand", "home": "Staten Island, NY", "alternate": true}
  ],
  "qualTiebreaker": {"q": "...", "a": "..."},   // only used if 2nd and 3rd in Qualifying are dead even
  "games": [                              // exactly 3 (Game 1, 2, 3)
    {"label": "Game 1",
     "opening": {"subject": "New York City",
                 "questions": [{"secs": 5, "q": "...", "a": "...", "note": "source / fact-check"}, "... 6 total, 5-30"]},
     "board": [{"category": "Espresso Drinks", "words": ["Cortado", "Latte", "Macchiato", "Mocha"]}, "... 4 groups"]}
  ],
  "final": {"opening": {"subject": "...", "questions": ["... 6"]},
            "tiebreaker": {"q": "...", "a": "...", "added": "optional note"},   // worth 5 seconds to the winner
            "board": ["... 4 groups"]},
  "super": {"board": ["... 4 groups"]},
  "notes": ["shown on the host sheet"],
  "herrings": {"Game 1": "...", "Game 2": "...", "Game 3": "...", "Final": "...", "Super": "..."}
}
```
- Cast logic in the game: returning champion (from the last show played, else this file's `champion`)
  plays last (Game 3), after the first two non-alternate challengers; with no champion, the first three people
  play (alternate last).
- Tiles show in capitals; type words in normal case. Keep a tile to about 16 characters.

## Aubrey's Drive docs (what the importer reads)
- **Puzzle Sheets - Episode N:** sections `Game 1`, `Game 2`, `Game 3`, `Final`, `Super`; each a table
  with a `Word 1..Word 4` header row, then four rows of category + four words.
- **Opening Connection Questions & Answers (Rev. M/D/YY):** headings `Game 1: <Subject>`, `Game 2: ...`,
  `Game 3: ...`, `Final Opening Connection: <Subject>`; each a table of `<n> Seconds | Question | Answer`.
- **Contestant Card - Episode N:** `Super Connection Timer: N seconds`, a `Champion` line
  (`4 Wins - Name - A job - City, ST - $102,500 - ...`) or blank, and numbered `Challengers`.
- Export each as text: open the doc, File > Download > Plain text, or fetch
  `https://docs.google.com/document/d/<ID>/export?format=txt` (Aubrey's docs are link-shared, so `curl -sL`
  works). The Puzzles sheet exports with `.../spreadsheets/d/<ID>/export?format=csv`.
- The importer fixes a short list of known typos (`FIXES` in the script) and reports each fix.
