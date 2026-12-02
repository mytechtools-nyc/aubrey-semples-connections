# Aubrey Semple's Connections

An original game show created by Aubrey Semple, built as a web game you host from one browser
window. Contestants find the four hidden connections on a 16-subject board against the clock, with
time banked from Opening Connection questions.

## Play it

Open `game/Aubrey Semple's Connections.html` in a web browser (Chrome works best). Episodes 19, 20
and 21 are built in. Progress, the champion and the Super timer are saved in that browser, so a
refresh never loses your place. `game/How to Play.txt` has the full host guide and keyboard
shortcuts.

## How the show plays

1. **Qualifying (Games 1-3):** six Opening Connection questions worth 5, 10, 15, 20, 25 and 30
   seconds (105 max). The seconds banked are the player's time on a 4x4 board.
2. **Final Connection:** head to head on the buzzer for time, then the winner plays a board for
   $2,500, $5,000, $10,000 or $25,000.
3. **Super Connection:** stop the 15-space prize board ($5,000 to $100,000), then find all four
   connections before the Super timer runs out, or win nothing.
4. Five wins in a row makes a Grand Champion: the total doubles and the champion retires.

## What's here

| Folder | What it is |
|---|---|
| `game/` | The playable game, the How to Play guide, episode files and one PDF host sheet per episode |
| `skill/gameshows-aubrey-semples-connections/` | The Claude Code skill that writes new episodes, imports episodes prepped in Google Drive, builds the game from `game/template.html`, and makes host sheets. The show bible is in `references/show-bible.md` |
| `reports/connections-report.html` | The project report: how it plays, rulings, and every board and question for Episodes 19-21 |

Host sheets and episode files contain every answer. Keep them off camera.
