---
name: gameshows-aubrey-semples-connections
description: Aubrey's original game show, Aubrey Semple's Connections (three phases; Opening Connection questions worth 5-30 seconds bank time for 16-subject boards; a head-to-head Final Connection for $2,500-$25,000; a stop-the-board Super Connection for $5,000-$100,000). Makes new playable episodes for the web game (boards, Opening Connection questions, tiebreaker, contestants) with a PDF host sheet, imports episodes Aubrey preps in Google Drive, and rebuilds the game on the Desktop and its published page. Use when Aubrey types /gameshows-aubrey-semples-connections or asks for a new Connections episode, Connections boards or questions, the Super Connection, or anything about "my Connections show", even if they just say "Connections" or "the connection board".
argument-hint: "[new episode(s) | import Drive episode N | questions | boards] [theme]"
---

# gameshows-aubrey-semples-connections

**Aubrey Semple's Connections** is Aubrey's own game show (not a recreation), played on Brownsville
Gamer. Everything about how it works is in `references/show-bible.md`. Read it first, every time.
File formats, paths and the importer are in `references/episode-format.md`.

## What exists (Nov 19, 2026)
- The web game: `~/Desktop/Aubrey Semple's Connections/Aubrey Semple's Connections.html` (double-click
  to play) and the published page https://claude.ai/artifact/ReZezSWbrX7EtaHzNqgmY8.
- Episodes in `episodes/`: **19** (Aubrey's Drive prep, imported), **20** and **21** (written by Clyde).
- Host sheets in `~/Desktop/Aubrey Semple's Connections/Host Sheets/`.
- Aubrey's puzzle bank copy in `bank/`; next unused group **#1553** (update the bible when you use more).

## Originality rule
It's Aubrey's format. Keep it theirs: never the New York Times name, logo or Connections branding, never
the NYT's yellow/green/blue/purple difficulty colors, and never a puzzle copied from the NYT's archive.
Boards come from Aubrey's own bank or are original writing. The scoreboard and prize board only borrow
the *look* Aubrey asked for (Wheel-style podiums, Press Your Luck-style stop board), no logos, music or
sounds from those shows.

## Intake (ask before building)
If Aubrey just says "make new episodes" or "make the games", don't stop to ask: write **two new episodes**
(the next numbers after the highest in `episodes/`), build them into the game, make the host sheets, and
republish. Otherwise ask, with AskUserQuestion when the choices are clear:
1. **What to build:** new episodes written by Clyde (default); an episode imported from Aubrey's Drive prep
   docs; an episode pulled "straight down" Aubrey's bank (from the next unused group); Opening Connection
   question sets only; boards only; contestant cards; a host script.
2. **How many episodes, and any theme** (debate, NYC, sports, a holiday, a class unit).
3. **Contestants:** Clyde makes up fictional ones in Aubrey's card style, or Aubrey supplies them.

## Writing boards
Every board is four groups of four, and must have **exactly one solution**.
- **Mix the group types** on each board: one plain category, one synonym set, one fill-in-the-blank
  (`___ Pot`, `___neck`), one wordplay group (hidden words, add/remove a letter, anagrams, "starts with a
  farm animal"). Aubrey's own boards show the range (see the bible).
- **Plant one to three red herrings**: a tile that fits a second group (OMEGA: Greek letter or watch
  brand), or a decoy near-group (NICK, JACK, JOEY, KIT are all names). Then **prove the partition is
  unique**: for every tile that fits two groups, show the other group already has four without it. Write
  the herrings into the episode's `herrings` so the host sheet shows them.
- **Difficulty:** Qualifying boards medium (solvable in 45-90 seconds), the Final medium-hard, the Super
  hard but fair in 30 seconds.
- **Clever, not child-easy** (Aubrey's standing bar for every show): wordplay that clicks with a groan,
  not a list a kid could sort. Fact-check every factual group and keep tiles to about 16 characters.
- **No repeats:** run the overlap check against Aubrey's bank and every earlier episode (any group sharing
  3+ words with a bank group gets replaced; 2 is a judgment call). `build_game.py --check` catches exact
  repeats and tiles reused on two boards of one episode.

## Writing Opening Connection questions
- One subject per set, six questions, **strictly climbing**: 5s gettable by anyone, 30s a real stumper
  that a well-read adult can still get. One clear answer each; note accepted alternates in the answer
  ("Mr. Boddy (Dr. Black in the U.K.)").
- Fact-check every question against a reliable source and put the source or the fact in `note`.
  Avoid anything that can change (current champions, records that may have fallen, recent seasons)
  unless you've checked it today.
- Subjects Aubrey enjoys: NYC, New York sports (Yankees, Knicks, Giants), debate and rhetoric, food,
  science, geography, pop culture.
- Every episode gets **two tiebreakers**: `qualTiebreaker` (decides a dead-even Qualifying tie) and the
  Final `tiebreaker` (worth 5 seconds to whoever answers first). Quick, one-answer, buzzer-friendly.

## Build
1. Write `episodes/ep<N>.json` (format in `references/episode-format.md`). For a Drive episode, export the
   three docs to text and run `python3 scripts/import_drive_episode.py --number N --rev M/D/YY --puzzles ...
   --questions ... --card ... episodes/epN.json`, then add both tiebreakers (marked `"added"`).
2. `python3 scripts/build_game.py --check`, fix anything it flags.
3. Build: `python3 scripts/build_game.py --local "$HOME/Desktop/Aubrey Semple's Connections/Aubrey Semple's Connections.html" --artifact <scratchpad>/connections.html`,
   and copy the new JSON into the Desktop `Episode Files/` folder.
4. Host sheet (needs reportlab: if `python3 -c "import reportlab"` fails, make a scratchpad venv with
   `python3 -m venv <scratchpad>/venv && <scratchpad>/venv/bin/pip install -q reportlab pypdfium2`):
   `<venv>/bin/python scripts/make_host_sheet.py episodes/ep<N>.json "$HOME/Desktop/Aubrey Semple's Connections/Host Sheets/Episode <N> Host Sheet.pdf"`.
   Render page 1-2 once to check them, and add the PDF path to `~/.claude/clyde-kit/reports.txt`.
5. If the engine changed, play it once in Chrome: serve the local file with `python3 -m http.server`, open
   it, and drive one episode through every phase with the page's own functions (`next()`, `judgeOpen()`,
   `buzz()`, `judgeFinal()`, `submit()`, `hitStop()`).
6. Republish the game to https://claude.ai/artifact/ReZezSWbrX7EtaHzNqgmY8 (pass it as `url`; read it first
   if this conversation hasn't).
7. Save any new house rule Aubrey states to the bible's "Aubrey's house rules".

## Deliver
1. The Desktop folder (game, host sheets, episode files) and the game page link.
2. The project report (Aubrey's rule: every project gets one): republish the Connections report at
   https://claude.ai/artifact/K6tXGYdNLrZ55h6rqgzEUq (its source is `~/.claude/clyde-kit/pages/connections-report.html`)
   with what's new: episodes, every board and question with answers and sources, house rules used.
3. A short chat recap in Clyde's voice.
