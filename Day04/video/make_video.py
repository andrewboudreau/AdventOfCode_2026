"""Render the Day 4 walkthrough with python Day04/video/make_video.py [--snap|--preview]."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import Scene, ease, mix, panel, read_input, render, seg, snapshot, text

DAY = ROOT / "Day04"
sample = read_input(DAY / "sample.txt")
problem = read_input(DAY / "problem.txt")
example = sample[3]
giant = "".join(problem)


def first_conflict(code, period):
    """Return the two positions that demand different colours from the same slot."""
    slots = {}
    for i, colour in enumerate(code):
        if colour != "?":
            j = slots.setdefault(i % period, i)
            if code[j] != colour:
                return j, i
    return None


def shortest(code):
    return next(p for p in range(1, len(code) + 1) if first_conflict(code, p) is None)


costs = list(map(shortest, sample))
part1 = sum(map(shortest, problem))
part2 = shortest(giant)

NARRATION = [
    "How cheaply can you print this damaged barcode? Only three colours survived. "
    "Blue, green, and violet. Each question mark can be any colour you like.",

    "The printer loops through a list of colours. Give it red, green, blue, and watch it start over after blue. "
    "You pay for the three instructions just once, even if the printer stops halfway through a repeat.",

    "Back to our damaged barcode. One instruction would make every square the same colour. "
    "That rules it out immediately. We need both blue and green.",

    "Could two instructions work? Fold the strip into pairs. The printer starts over on each row, "
    "so everything in the second column comes from the same instruction. "
    "Look at squares four and six. That instruction would have to print both green and violet.",

    "Try three. Now blue and violet land in the same column. "
    "The question marks don't matter, but those two colours disagree.",

    "At four, look down each column. The first is completely unknown, so let's pick red. "
    "The other columns tell us exactly what to print. Violet, blue, green. "
    "Repeat those four instructions, and all three surviving colours match. Four is the cheapest.",

    "In C sharp, we can skip drawing the rows. Count from zero, and take the remainder after dividing by the pattern length. "
    "That's the column. Remember its first known colour, and reject the length as soon as another colour disagrees.",

    "For part one, add up the cheapest lengths. Our barcode contributes four to the example total of sixteen. "
    f"Across all {len(problem):,} barcodes, the total is {part1:,}.",

    "In part two the printer never resets between lines. Imagine splitting our example in half. "
    "The two halves can be printed separately for three instructions in total. "
    "Join them back together, and we need four again.",

    f"The real strip has {len(giant):,} squares. Watch what happens at length {part2 - 1:,}. "
    "After the first repeat, blue and violet collide. We can stop checking right there. "
    f"At {part2:,}, blue now lines up with blue, and every other column works too. That's our answer.",
]

# The same numbered squares follow the strip from the opening through the folds.
BG, PANEL, LINE = (8, 15, 30), (17, 28, 47), (45, 64, 91)
WHITE, MUTED = (240, 245, 255), (167, 187, 216)
MINT, GOLD, CORAL = (104, 239, 190), (255, 211, 103), (255, 128, 128)
INK = (9, 19, 35)
COLORS = {"r": (255, 119, 113), "g": MINT, "b": (105, 175, 255),
          "o": (253, 162, 77), "y": GOLD, "v": (195, 147, 255)}
NAMES = {"r": "Red", "g": "Green", "b": "Blue", "v": "Violet"}
pattern = "rvbg"
assert len(pattern) == shortest(example)
assert all(c in ("?", pattern[i % 4]) for i, c in enumerate(example))


def show(d, x, y, value, size=28, color=WHITE, *, anchor="lm", alpha=1, mono=False, bold=True, bg=BG):
    if alpha > 0:
        text(d, (x, y), value, size, mix(bg, color, alpha), mono=mono, bold=bold, anchor=anchor)


def frame(d, n, title, section="THE PRINTER"):
    d.rectangle((0, 0, 1280, 720), fill=BG)
    for i, ch in enumerate("bgvr"):
        x = 64 + 11 * i
        d.rounded_rectangle((x, 38, x + 6, 61), radius=2, fill=COLORS[ch])
    show(d, 126, 48, "DAY 04   /   PERILOUS PIER", 23, MINT, mono=True)
    show(d, 1216, 48, section, 23, MUTED, mono=True, anchor="rm")
    show(d, 64, 126, title, 46)
    for i in range(len(NARRATION)):
        x = 64 + i * 116
        d.rounded_rectangle((x, 677, x + 106, 681), radius=2, fill=MINT if i < n else LINE)


def tile(d, x, y, ch, size=72, a=1, rim=None, bg=BG):
    """Draw a labelled colour so the reasoning also works without colour vision."""
    if a <= 0:
        return
    r = (size - 8) / 2
    fill = mix(bg, COLORS.get(ch, LINE), a)
    if rim:
        d.rounded_rectangle((x-r-4, y-r-4, x+r+4, y+r+4), radius=12, outline=rim, width=3)
    d.rounded_rectangle((x-r, y-r, x+r, y+r), radius=9, fill=fill)
    show(d, x, y, ch.upper(), int(size * .49), MUTED if ch == "?" else INK,
         anchor="mm", mono=True, alpha=a, bg=bg)


def strip(d, code, cx, y, size=72, a=1, bg=BG):
    for i, c in enumerate(code):
        tile(d, cx + (i - (len(code)-1)/2) * size, y, c, size, a, bg=bg)


def opening(img, d, p):
    frame(d, 1, "What’s the shortest pattern that fits?")
    panel(d, (64, 204, 1216, 480), PANEL)
    for i, c in enumerate(example):
        x = 640 + (i - 3.5) * 120
        show(d, x, 258, i+1, 26, MUTED, anchor="mm", mono=True)
        tile(d, x, 340, c, 106, bg=PANEL)
        if c != "?":
            start = {"b": .32, "g": .43, "v": .53}[c]
            show(d, x, 430, NAMES[c], 26, COLORS[c], alpha=ease(seg(p, start, start+.08)),
                 anchor="mm", bg=PANEL)
    show(d, 640, 565, "A question mark can stand for any colour.", 34, GOLD,
         anchor="mm", alpha=ease(seg(p, .61, .72)))


def printer(img, d, p):
    frame(d, 2, "Pay once for the repeating list")
    show(d, 64, 244, "Instructions", 30, MUTED)
    show(d, 64, 432, "Printout", 30, MUTED)
    start = 324
    for i, c in enumerate("rgb"):
        tile(d, start+i*88, 244, c, 88)
    show(d, 650, 244, "Cost = 3", 36, GOLD, alpha=ease(seg(p, .18, .30)))
    k = seg(p, .22, .76)*10
    for i,c in enumerate(sample[0]):
        x = start+i*88
        d.rounded_rectangle((x-39,393,x+39,471), radius=10, outline=LINE, width=2)
        t = ease(seg(k, i, i+1))
        if t:
            tile(d, x, 432, c, 88, t)
    if k < 10:
        x = start + int(k)%3*88
        d.rounded_rectangle((x-25,300,x+25,306), radius=3, fill=MINT)
    for i in range(4):
        x = start + 264*i - 39
        a = ease(seg(k, i*3, i*3+1))
        d.line((x, 495, x+(254 if i<3 else 78), 495), fill=mix(BG,MUTED,a), width=4)
    show(d, 640, 575, "10 squares printed with just 3 instructions", 34, MINT,
         anchor="mm", alpha=ease(seg(p, .76, .84)))


def fold_scene(period):
    clash = first_conflict(example, period)

    def draw(img, d, p):
        frame(d, period+2, "Try one instruction" if period == 1 else f"Try {period} instructions", "PART 1   /   TEST A PATTERN")
        panel(d, (64, 192, 640, 638), PANEL)
        # The strip moves into columns once, then stays still as the two clues light up.
        t = seg(p, .04, .27 if period == 2 else .21)
        # Separate rows before sliding them together so tiles never cross.
        drop = ease(seg(t, 0, .6))
        align = ease(seg(t, .5, 1))
        focus = ease(seg(p, .48 if period == 2 else .26, .63 if period == 2 else .4))
        pitch = 49 if period == 1 else 80
        rows = (len(example)+period-1)//period
        top = 417 - (rows-1)*pitch/2
        for i, c in enumerate(example):
            col, row = i % period, i // period
            x = 352 + (i-3.5)*64*(1-align) + (col-(period-1)/2)*116*align
            y = 417 + (top+row*pitch-417)*drop
            key = clash and i in clash
            a = 1 if key or not clash else 1-.5*focus
            if t == 1:
                show(d, x - pitch/2-12, y, i+1, 21, MUTED, anchor="rm", mono=True, bg=PANEL)
            size = 64 + (pitch-64) * (drop if pitch < 64 else align)
            tile(d, x, y, c, size, a, CORAL if key and focus > .5 else None, PANEL)

        if clash:
            j, k = clash
            show(d, 700, 244, f"Column {j % period + 1}", 31, GOLD)
            show(d, 700, 294, "One instruction has two jobs.", 29, MUTED, bold=False)
            for row,i in enumerate((j,k)):
                y = 385+90*row
                c = example[i]
                tile(d, 736, y, c, 76, focus)
                show(d, 799, y, f"Square {i+1} needs {NAMES[c].lower()}", 29, alpha=focus)
            show(d, 700, 578, "These colours clash.", 36, CORAL, alpha=ease(seg(p,.69,.79)))
        else:
            show(d, 700, 232, "Choose one per column", 30, MINT)
            for i,c in enumerate(pattern):
                start = [.2,.39,.46,.53][i]
                tile(d, 736+i*78, 312, c, 77, ease(seg(p,start,start+.08)))
            show(d, 700, 385, "Red is a free choice.", 26, MUTED, alpha=ease(seg(p,.22,.31)))
            show(d, 700, 459, "Print twice", 26, WHITE, alpha=ease(seg(p,.56,.65)))
            for i,c in enumerate(pattern*2):
                a = ease(seg(p, .61+i*.024, .67+i*.024))
                tile(d, 730+i*64, 519, c, 62, a, GOLD if example[i] != "?" and a == 1 else None)
            show(d, 700, 605, "All three clues match.", 33, MINT, alpha=ease(seg(p,.82,.90)))
    return draw


def code_scene(img, d, p):
    frame(d, 7, "Find the column without folding", "C#   /   ZERO-BASED INDEX   /   p = 2")
    for i, c in enumerate(example):
        x = 335 + 107*i
        show(d, x, 225, i, 24, MUTED, anchor="mm", mono=True)
        tile(d, x, 285, c, 74)
        a = ease(seg(p, .22+i*.029, .32+i*.029))
        show(d, x, 358, i % 2, 27, GOLD if i%2 else MUTED, anchor="mm", alpha=a, mono=True)
    for y, label in [(225, "Index i"), (285, "Colour"), (358, "i % 2")]:
        show(d, 74, y, label, 27, MUTED)
    panel(d, (64, 416, 1216, 631), PANEL)
    lines = ["ref char s = ref slot[i % p];", "if (s == '?') s = c;", "else if (s != c) return false;"]
    source = (DAY / "Program.cs").read_text(encoding="utf-8")
    for j, line in enumerate(lines):
        assert line in source
        y = 462+j*60
        active = j == (0 if p < .51 else 1 if p < .72 else 2)
        show(d, 94, y, line, 29, WHITE if active else MUTED, mono=True)
    if p > .45:
        show(d, 746, 462, "Column 1", 28, GOLD)
        show(d, 746, 522, "3 % 2 = 1    Store G", 26, MINT, mono=True, alpha=ease(seg(p,.5,.59)),bg=PANEL)
        show(d, 746, 582, "5 % 2 = 1    V ≠ G", 26, CORAL, mono=True, alpha=ease(seg(p,.7,.8)),bg=PANEL)


def totals(img, d, p):
    frame(d, 8, "Add the shortest lengths", "PART 1   /   TOTAL")
    for i, (code, cost) in enumerate(zip(sample, costs)):
        y = 222+i*71
        if i == 3:
            panel(d, (62,y-34,743,y+34), PANEL, radius=9)
        for col,c in enumerate(code):
            tile(d, 104+53*col, y, c, 52)
        show(d, 698, y, cost, 34, GOLD if i == 3 else WHITE, anchor="mm", mono=True,
             alpha=ease(seg(p,i*.047,.10+i*.047)))
    panel(d, (797, 188, 1216, 614), PANEL)
    show(d, 1006, 242, "Six examples", 28, MUTED, anchor="mm")
    show(d, 1006, 325, sum(costs), 74, GOLD, anchor="mm", alpha=ease(seg(p,.32,.43)), bg=PANEL)
    d.line((840,398,1173,398), fill=LINE, width=2)
    show(d, 1006, 450, f"{len(problem):,} barcodes", 28, MUTED, anchor="mm")
    show(d, 1006, 537, f"{part1:,}", 74, MINT, anchor="mm", alpha=ease(seg(p,.73,.85)), bg=PANEL)


def join_lines(img, d, p):
    frame(d, 9, "What if the printer never resets?", "PART 2   /   JOIN THE LINES")
    show(d, 64, 228, "Two separate jobs", 29, MUTED)
    left, right = example[:4], example[4:]
    for cx, code, cost, string in [(278, left, shortest(left), "BG"), (738, right, shortest(right), "V")]:
        strip(d, code, cx, 308, 88)
        show(d, cx, 401, f"Repeat {string}   ·   cost {cost}", 27, WHITE, anchor="mm", alpha=ease(seg(p,.36,.49)))
    show(d, 1095, 308, "2 + 1 = 3", 38, GOLD, anchor="mm", alpha=ease(seg(p,.47,.6)))
    d.line((64, 451, 1216, 451), fill=LINE, width=2)
    a = ease(seg(p,.63,.78))
    show(d, 64, 494, "One continuous job", 29, MUTED, alpha=a)
    strip(d, left, 278+54*a, 574, 88, a)
    strip(d, right, 738-54*a, 574, 88, a)
    show(d, 1095, 574, "Cost = 4", 38, MINT, anchor="mm", alpha=ease(seg(p,.78,.87)))


def actual(img, d, p):
    frame(d, 10, f"One barcode with {len(giant):,} squares", "PART 2   /   THE LAST TWO TRIES")
    # The same column is visible in both attempts. The wrap shifts the lower row by one.
    j, _ = first_conflict(giant, part2 - 1)
    show(d, 64, 213, "First two rows of each attempt, columns 1 to 16", 25, MUTED)
    for row, period in enumerate([part2-1, part2]):
        y = 307 + row*198
        a = 1 if row == 0 else ease(seg(p,.49,.60))
        show(d, 64, y-3, f"p = {period:,}", 30, WHITE, mono=True, alpha=a)
        for line in range(2):
            for col in range(16):
                c = giant[line*period+col]
                tile(d, 297+46*col, y+line*48, c, 46, a)
        color = CORAL if row == 0 else MINT
        reveal = ease(seg(p,.26,.34) if row == 0 else seg(p,.61,.70))
        if reveal:
            x = 297+46*j
            d.rounded_rectangle((x-23, y-24, x+23, y+72), radius=8, outline=mix(BG,color,reveal), width=4)
            show(d, 1050, y+22, "Clash" if row == 0 else "Match", 36, color, alpha=reveal)
    show(d, 640, 617, f"All {part2:,} columns agree.   Minimum length = {part2:,}", 32, MINT,
         anchor="mm", alpha=ease(seg(p,.77,.86)))


drawings = [opening, printer, *(fold_scene(n) for n in range(1, 5)), code_scene, totals, join_lines, actual]
scenes = [Scene(words, draw, pad=.7) for words, draw in zip(NARRATION, drawings, strict=True)]
scenes[-1].pad = 1.8

if __name__ == "__main__":
    out = DAY / "video" / "Day04.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, scene in enumerate(scenes):
            for fraction in (.35, .95):
                snapshot(scene, fraction, out.parent / "build" / f"snap{i}_{int(fraction*100)}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
