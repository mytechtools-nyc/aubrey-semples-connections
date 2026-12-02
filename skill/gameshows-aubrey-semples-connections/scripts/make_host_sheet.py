#!/usr/bin/env python3
"""Make the PDF host sheet for one Aubrey Semple's Connections episode.

Usage (needs reportlab; see SKILL.md for the scratchpad venv):
    <venv>/bin/python make_host_sheet.py episodes/ep20.json "OUT.pdf"

Page 1: run of show, contestants, and the rules at a glance (ladder, payouts, prize board, Super timer).
Then one block per segment: Opening Connection questions with answers and source notes, the board's
answer key, and the red herrings. Refuses to overwrite OUT.pdf unless --force.
"""
import argparse
import json
import os
import sys
from datetime import date
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY = colors.HexColor("#141a4a")
GOLD = colors.HexColor("#b07800")
MUTED = colors.HexColor("#5b6178")
GRID = colors.HexColor("#c9cde0")
ZEBRA = colors.HexColor("#f3f4fa")
BANDS = [colors.HexColor(c) for c in ("#d7263d", "#11a493", "#c2399b", "#ef7d26")]

ss = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=21, leading=25, textColor=NAVY, alignment=0, spaceAfter=2)
SUB = ParagraphStyle("s", parent=ss["Normal"], fontSize=9.5, leading=13, textColor=MUTED)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=14, leading=17, textColor=NAVY, spaceBefore=10, spaceAfter=4)
EYEBROW = ParagraphStyle("e", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=GOLD)
BODY = ParagraphStyle("b", parent=ss["Normal"], fontSize=9.5, leading=13)
CELL = ParagraphStyle("c", parent=BODY, fontSize=9, leading=11.5)
CELLB = ParagraphStyle("cb", parent=CELL, fontName="Helvetica-Bold")
CELLW = ParagraphStyle("cw", parent=CELLB, textColor=colors.white)
SMALL = ParagraphStyle("sm", parent=BODY, fontSize=8.5, leading=11, textColor=MUTED)

LADDER = [5, 10, 15, 20, 25, 30]
FINAL_PAY = [(1, "$2,500"), (2, "$5,000"), (3, "$10,000"), (4, "$25,000")]


def P(text, style=CELL):
    return Paragraph(escape(str(text)), style)


def table(rows, widths, header=True, zebra=True):
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.5, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    if zebra:
        for r in range(1 if header else 0, len(rows)):
            if r % 2 == 0:
                style.append(("BACKGROUND", (0, r), (-1, r), ZEBRA))
    t.setStyle(TableStyle(style))
    return t


def hdr(*cells):
    return [Paragraph(f"<b>{escape(c)}</b>", ParagraphStyle("h", parent=CELL, textColor=colors.white)) for c in cells]


def opening_block(label, who, opening):
    rows = [hdr("Secs", "Question", "Answer", "Source / note")]
    for q in opening["questions"]:
        rows.append([P(f"{q['secs']}s", CELLB), P(q["q"]), P(q["a"], CELLB), P(q.get("note", ""), SMALL)])
    head = [Paragraph(f"{escape(label)} · OPENING CONNECTION" + (f" · {escape(who)}" if who else ""), EYEBROW),
            Paragraph(escape(opening["subject"]), H2)]
    return KeepTogether(head + [table(rows, [0.5 * inch, 3.3 * inch, 1.5 * inch, 2.0 * inch])])


def board_block(label, board, herring=None):
    rows = []
    for i, g in enumerate(board):
        rows.append([Paragraph(escape(g["category"]).upper(), CELLW), P(" · ".join(g["words"]), CELLB)])
    t = Table(rows, colWidths=[2.6 * inch, 4.7 * inch])
    st = [("GRID", (0, 0), (-1, -1), 0.5, colors.white), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]
    for i in range(len(rows)):
        st.append(("BACKGROUND", (0, i), (0, i), BANDS[i % 4]))
        st.append(("BACKGROUND", (1, i), (1, i), ZEBRA))
    t.setStyle(TableStyle(st))
    parts = [Paragraph(f"{escape(label)} · CONNECTION BOARD ANSWER KEY", EYEBROW), Spacer(1, 3), t]
    if herring:
        parts += [Spacer(1, 3), Paragraph("<b>Red herrings:</b> " + escape(herring), SMALL)]
    return KeepTogether(parts)


def build(ep, out):
    doc = SimpleDocTemplate(out, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch, topMargin=0.55 * inch, bottomMargin=0.55 * inch,
                            title=f"Aubrey Semple's Connections - {ep['title']} Host Sheet", author="Clyde")
    s, H = [], ep.get("herrings", {}) or {}
    s.append(Paragraph("AUBREY SEMPLE'S CONNECTIONS · HOST SHEET", EYEBROW))
    s.append(Paragraph(f"{escape(ep['title'])}", TITLE))
    s.append(Paragraph(f"Made {date.today().strftime('%b %-d, %Y')} · {escape(ep.get('source', ''))}", SUB))
    s.append(Spacer(1, 8))

    champ = ep.get("champion")
    people = [hdr("Seat", "Contestant", "Job", "Hometown")]
    main = [c for c in ep.get("challengers", []) if not c.get("alternate")]
    alts = [c for c in ep.get("challengers", []) if c.get("alternate")]
    seats = [("Challenger", c) for c in main]
    if champ:
        seats.append(("Champion (Game 3)", champ))
    seats += [("Alternate", c) for c in alts]
    for role, c in seats:
        people.append([P(role, CELLB), P(c["name"], CELLB), P(c.get("job", "")), P(c.get("home", ""))])
    s.append(Paragraph("Contestants", H2))
    s.append(table(people, [1.0 * inch, 2.0 * inch, 2.6 * inch, 1.7 * inch]))
    s.append(Paragraph("Challengers play Games 1 and 2; a returning champion always plays last (Game 3). The alternate plays Game 3 only when no champion returns. "
                       "The game fills this in from the last show played.", SMALL))

    run = [hdr("Phase", "Segment", "Subject / board")]
    for i, g in enumerate(ep["games"]):
        run.append([P("1 · Qualifying", CELLB), P(f"Game {i + 1} Opening Connection, then board"), P(f"{g['opening']['subject']} → " + ", ".join(x['category'] for x in g['board']))])
    run.append([P("2 · Final", CELLB), P("Head-to-head Opening Connection, then board for cash"), P(f"{ep['final']['opening']['subject']} → " + ", ".join(x['category'] for x in ep['final']['board']))])
    run.append([P("3 · Super", CELLB), P("Stop the prize board, then all four or nothing"), P(", ".join(x['category'] for x in ep['super']['board']))])
    s.append(Paragraph("Run of show", H2))
    s.append(table(run, [1.2 * inch, 2.5 * inch, 3.6 * inch]))

    timer = ep.get("superTimer")
    rules = [
        "<b>Opening Connection:</b> six questions worth 5, 10, 15, 20, 25 and 30 seconds (105 max). Correct answers bank that many seconds for the board.",
        "<b>Connection board:</b> 16 subjects, four hidden groups of four. The clock is the only limit; misses cost nothing but time.",
        "<b>Qualifying:</b> the two players with the most connections advance. Same number of connections: the faster time to the last connection wins "
        "(if A made 2 in 30 seconds, B needs 2 in under 30). Dead even: the qualifying tiebreaker question decides.",
        "<b>Final Connection:</b> the two finalists buzz in on six questions; a wrong answer locks that player out of the question. Most seconds plays the board. "
        "Payouts: " + ", ".join(f"{n} = {v}" for n, v in FINAL_PAY) + ". Three connections pays $10,000 unless the fourth is in before time runs out. "
        "A tie in seconds goes to a tiebreaker worth 5 seconds: the first correct answer adds 5 seconds and plays the board.",
        "<b>Super Connection:</b> stop the 15-space prize board (five $5,000, four $10,000, three $25,000, two $50,000, one $100,000), then find all four "
        f"connections before time runs out. Base clock 30 seconds; it grows 5 seconds after every miss and resets to 30 after a win."
        + (f" This episode's card says {timer} seconds." if timer else " The game carries the clock over from the last show."),
        "<b>Champions:</b> the day's winner returns. Five wins retires the champion as a Grand Champion with their total doubled.",
    ]
    s.append(Paragraph("Rules at a glance", H2))
    for r in rules:
        s.append(Paragraph("• " + r, BODY))
    if ep.get("notes"):
        s.append(Paragraph("Notes", H2))
        for n in ep["notes"]:
            s.append(Paragraph("• " + escape(n), SMALL))

    for i, g in enumerate(ep["games"]):
        s.append(PageBreak() if i == 0 else Spacer(1, 14))
        s.append(opening_block(f"GAME {i + 1}", None, g["opening"]))
        s.append(Spacer(1, 8))
        s.append(board_block(f"GAME {i + 1}", g["board"], H.get(g["label"])))
    qtb = ep.get("qualTiebreaker")
    s.append(Spacer(1, 10))
    if qtb:
        s.append(KeepTogether([table([hdr("Qualifying tiebreaker (only if 2nd and 3rd are dead even)", "Answer"), [P(qtb["q"]), P(qtb["a"], CELLB)]], [5.3 * inch, 2.0 * inch])]
                              + ([Paragraph(escape(qtb["added"]), SMALL)] if qtb.get("added") else [])))
    else:
        s.append(Paragraph("No qualifying tiebreaker in this episode: if 2nd and 3rd are dead even, ask one of your own.", SMALL))
    s.append(PageBreak())
    s.append(opening_block("FINAL", "head to head", ep["final"]["opening"]))
    tb = ep["final"].get("tiebreaker")
    s.append(Spacer(1, 6))
    if tb:
        s.append(table([hdr("Final tiebreaker (worth 5 seconds)", "Answer"), [P(tb["q"]), P(tb["a"], CELLB)]], [5.3 * inch, 2.0 * inch]))
        if tb.get("added"):
            s.append(Paragraph(escape(tb["added"]), SMALL))
    else:
        s.append(Paragraph("No tiebreaker in this episode's docs: ask one of your own and pick the winner in the game.", SMALL))
    s.append(Spacer(1, 8))
    s.append(board_block("FINAL", ep["final"]["board"], H.get("Final")))
    s.append(Spacer(1, 14))
    s.append(board_block("SUPER CONNECTION", ep["super"]["board"], H.get("Super")))
    doc.build(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("out")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if os.path.exists(a.out) and not a.force:
        sys.exit(f"{a.out} exists; pass --force to replace it")
    with open(a.episode, encoding="utf-8") as f:
        ep = json.load(f)
    build(ep, a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
