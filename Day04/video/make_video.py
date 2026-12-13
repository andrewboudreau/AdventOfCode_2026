"""Day 4 explainer video. Run from repo root: python Day04/video/make_video.py [--snap|--preview]"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403

DAY, TITLE = 4, "Perilous Pier"
sample = [x for x in read_input(ROOT / "Day04/sample.txt") if x]
problem = [x for x in read_input(ROOT / "Day04/problem.txt") if x]

COLORS = {"r": RED, "o": ORANGE, "y": GOLD, "g": GREEN, "b": BLUE, "v": PURPLE}


def analyse(code, p):
    """Fold into p columns: (slot colours, conflict flags, fits?)"""
    slot, bad = ["?"] * p, [False] * p
    for i, c in enumerate(code):
        if c == "?":
            continue
        r = i % p
        if slot[r] == "?":
            slot[r] = c
        elif slot[r] != c:
            bad[r] = True
    return slot, bad, not any(bad)


def min_len(code):
    return next(p for p in range(1, len(code) + 1) if analyse(code, p)[2])


def cell(d, x, y, s, ch, a=1.0, outline=None, label=None):
    """One barcode cell: a coloured square, or a dark square with '?'."""
    fill = PANEL if ch == "?" else COLORS[ch]
    d.rounded_rectangle((x, y, x + s - 4, y + s - 4), radius=4, fill=fade(fill, a))
    if ch == "?" or label:
        text(d, (x + (s - 4) / 2, y + (s - 4) / 2), label or "?", int(s * 0.5),
             fade(DIM if ch == "?" else BG, a), mono=True, bold=True, anchor="mm")
    if outline:
        d.rounded_rectangle((x - 3, y - 3, x + s - 1, y + s - 1), radius=6, outline=fade(outline, a), width=3)


def barcode(d, x, y, s, code, a=1.0, upto=None):
    for i, ch in enumerate(code[:upto]):
        cell(d, x + i * s, y, s, ch, a)


# ---------------------------------------------------------------- scenes
def ask_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "Damaged barcodes (example)", 26, DIM)
    for i, code in enumerate(sample):
        a = ease(seg(p, i * 0.04, i * 0.04 + 0.15))
        barcode(d, 80, 140 + i * 62, 50, code, a)
    # printer demo on the right
    a = ease(seg(p, 0.35, 0.5))
    x0 = 700
    text(d, (x0, 150), "instructions", 26, fade(DIM, a))
    barcode(d, x0, 190, 50, "rgb", a)
    text(d, (x0 + 170, 215), "cost 3", 28, fade(GOLD, a), anchor="lm")
    k = int(ease(seg(p, 0.5, 0.85)) * 10)
    text(d, (x0, 290), "printer repeats them", 26, fade(DIM, a))
    barcode(d, x0, 330, 50, "rgbrgbrgbr", 1.0, upto=k)
    if p > 0.85:
        text(d, (x0, 420), "matches rgbrgbrgbr", 28, fade(GREEN, seg(p, 0.85, 0.95)))


FOLD = "??bg?v??"


def fold_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "Position i uses instruction  i mod p", 30, GREEN)
    barcode(d, 80, 150, 54, FOLD)
    # try p = 1, 2, 3, 4 in turn
    stage = min(3, int(seg(p, 0.08, 0.92) * 4))
    pp = stage + 1
    slot, bad, ok = analyse(FOLD, pp)
    s, gx, gy = 46, 80, 300
    text(d, (gx, gy - 50), f"p = {pp}", 34, GOLD, mono=True, bold=True)
    text(d, (gx + 160, gy - 50 + 4), "fits!" if ok else "conflict", 30, GREEN if ok else RED, bold=True)
    for i, ch in enumerate(FOLD):
        r, row = i % pp, i // pp
        cell(d, gx + r * s, gy + row * s, s, ch, outline=RED if bad[r] and ch != "?" else None)
    # instruction slots to the right
    ix = 700
    text(d, (ix, gy - 50 + 4), "instructions", 26, DIM)
    for r in range(pp):
        if bad[r]:
            cell(d, ix + r * 60, gy, 60, "?", label="x", outline=RED)
        else:
            cell(d, ix + r * 60, gy, 60, slot[r], label="*" if slot[r] == "?" else None)
    if ok:
        text(d, (ix, gy + 90), "printed", 26, DIM)
        for i in range(len(FOLD)):
            sl = slot[i % pp]
            cell(d, ix + i * 54, gy + 130, 54, "r" if sl == "?" else sl, 0.45 if FOLD[i] == "?" else 1.0)
        text(d, (ix, gy + 220), "* = any colour", 24, DIM)


def example_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "Smallest length for each example barcode", 28, FG)
    total = 0
    for i, code in enumerate(sample):
        a = ease(seg(p, i * 0.1, i * 0.1 + 0.15))
        y = 145 + i * 68
        barcode(d, 80, y, 50, code, a)
        m = min_len(code)
        if a > 0:
            text(d, (640, y + 23), "->", 30, fade(DIM, a), mono=True, anchor="lm")
            text(d, (720, y + 23), m, 40, fade(GOLD, a), mono=True, bold=True, anchor="lm")
            total += m if a >= 1 else 0
    if p > 0.7:
        a = ease(seg(p, 0.7, 0.85))
        text(d, (900, 360), "total", 32, fade(DIM, a), anchor="mm")
        text(d, (900, 430), sum(map(min_len, sample)), 80, fade(GOLD, a), mono=True, bold=True, anchor="mm")


CODE = [
    "static int MinInstructions(string barcode)",
    "{",
    "    for (int p = 1; p < barcode.Length; p++)",
    "        if (Fits(barcode, p)) return p;",
    "    return barcode.Length;          // always works",
    "}",
    "",
    "static bool Fits(string barcode, int p)  // slot[] starts as '?'",
    "    for each known colour c at position i:",
    "        if slot[i % p] is '?'   -> slot[i % p] = c",
    "        else if slot[i % p] != c -> return false",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "The solution in C#", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 150), CODE, size=24, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


answers = [min_len(c) for c in problem]
answer = sum(answers)
hist = Counter(answers)
lens = Counter(len(c) for c in problem)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), f"Real input: {len(problem):,} barcodes, {min(lens)} to {max(lens)} colours long", 30, FG)
    text(d, (80, 140), "How many barcodes need each length", 24, DIM)
    items = [(f"p = {k}", hist[k]) for k in range(1, max(hist) + 1)]
    bar_chart(d, (80, 190, 1150, 640), items, p=seg(p, 0.05, 0.6),
              colors=[mix(GREEN, RED, i / max(1, len(items) - 1)) for i in range(len(items))])


# ---------------------------------------------------------------- part 2
giant = "".join(problem)
answer2 = min_len(giant)


def first_clash(code, p):
    slot = {}
    for i, c in enumerate(code):
        if c == "?":
            continue
        if slot.setdefault(i % p, c) != c:
            return i
    return None


clashes = [(p, first_clash(giant, p)) for p in range(1, answer2)]


def part2_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), f"Part 2: it's all one barcode, {len(giant):,} colours long", 30, GOLD)
    # scatter: candidate length vs position of first clash
    x0, y0, x1, y1 = 140, 180, 700, 420
    d.line((x0, y1, x1, y1), fill=DIM, width=2)
    d.line((x0, y0, x0, y1), fill=DIM, width=2)
    mx = max(i for _, i in clashes)
    d.line((x0, y1, x0 + (x1 - x0) * answer2 / answer2, y1 - (y1 - y0) * answer2 / mx), fill=PANEL, width=2)
    k = int(ease(seg(p, 0.05, 0.55)) * len(clashes))
    for q, i in clashes[:k]:
        x = x0 + (x1 - x0) * q / answer2
        y = y1 - (y1 - y0) * i / mx
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=RED)
    text(d, ((x0 + x1) / 2, y1 + 22), "candidate length p", 20, DIM, anchor="mm")
    text(d, (x0 - 12, y0), mx, 18, DIM, mono=True, anchor="ra")
    text(d, (x0 - 12, y1), 0, 18, DIM, mono=True, anchor="rb")
    text(d, (x1, y1 + 22), answer2, 18, DIM, mono=True, anchor="rm")
    text(d, (x0 + 10, y0 - 10), "first clash at position", 20, DIM, anchor="lb")
    a = ease(seg(p, 0.3, 0.45))
    paragraph(d, (760, 180), "Every wrong length fails just after the pattern wraps around, so trying them all "
              "is still quick.", 26, fade(FG, a), max_w=440)
    # zoomed fold at the winning length: columns all agree
    if p > 0.55:
        a = ease(seg(p, 0.55, 0.7))
        cols, rows, cs = 80, -(-len(giant) // answer2), 14
        text(d, (80, 470), f"p = {answer2}: every column has a single colour  (first {cols} columns shown)", 24,
             fade(GREEN, a))
        for r in range(rows):
            for c in range(cols):
                i = r * answer2 + c
                if i >= len(giant):
                    continue
                ch = giant[i]
                col = PANEL if ch == "?" else COLORS[ch]
                x, y = 80 + c * cs, 505 + r * cs
                d.rectangle((x, y, x + cs - 2, y + cs - 2), fill=fade(col, a))


def two_answers(img, d, p):
    a = ease(seg(p, 0, 0.3))
    for k, (label, value) in enumerate([("Part 1", answer), ("Part 2", answer2)]):
        cx = W / 2 + (k - 0.5) * 520
        text(d, (cx, H / 2 - 70), label, 40, fade(FG, a), anchor="mm")
        text(d, (cx, H / 2 + 10), value, 88, fade(GOLD, ease(seg(p, 0.15 + k * 0.15, 0.45 + k * 0.15))),
             bold=True, mono=True, anchor="mm")
    text(d, (W / 2, H / 2 + 110), f"{len(problem):,} barcodes, then one giant barcode", 28,
         fade(DIM, ease(seg(p, 0.4, 0.7))), anchor="mm")


scenes = [
    Scene("Day four of Advent of Code twenty twenty six: Perilous Pier. The shipping container barcodes are damaged, "
          "and we have to work out the cheapest way to reprint every one of them.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("Each barcode is a row of colours, with question marks where a colour can't be read. "
          "The printer takes a short list of colours and repeats it until the barcode is long enough, "
          "and we pay for every colour in the list. Red, green, blue, repeated, prints the first barcode, so it costs 3.",
          ask_scene, pad=0.8),
    Scene("With a list of length p, position i always comes from list entry i mod p. "
          "So fold the barcode into rows of p. Every column may hold only one known colour, "
          "and question marks fit anything. Here, lengths 1, 2 and 3 each have a clashing column, but length 4 fits.",
          fold_scene, pad=1.0),
    Scene("Do that for every barcode, and add up the shortest lengths: 3, 2, 5, 4, 1 and 1, for a total of 16. "
          "Notice the length doesn't have to divide the barcode. The third one is 8 long but needs 5.",
          example_scene, pad=0.8),
    Scene("The C# code just tries p equals 1, 2, 3 and so on. For each p, it walks the known colours, "
          "remembers the first colour seen in each slot, and gives up as soon as a slot gets a different one.",
          code_scene),
    Scene(f"The real input has {len(problem)} short barcodes, so the brute force is instant. "
          f"More than half need just one instruction, and the total is {answer:,}.",
          real_scene),
    Scene(f"In part two, the whole file is really one barcode, {len(giant)} colours long. The same brute force "
          f"still works, since every wrong length fails right after the pattern wraps. The first length that fits "
          f"is {answer2}.",
          part2_scene, pad=1.0),
    Scene(f"So part one is {answer:,}, and part two is {answer2:,}. That's day four!", two_answers),
]

if __name__ == "__main__":
    out = ROOT / "Day04/video/Day04.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            for q in (0.35, 0.9):
                snapshot(s, q, out.parent / "build" / f"snap{i}_{int(q * 100)}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
