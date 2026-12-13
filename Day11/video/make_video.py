"""Day 11 explainer video. Run from repo root: python Day11/video/make_video.py [--snap|--preview]"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403
from aocvideo import _stars  # noqa: E402

DAY, TITLE = 11, "Sprawling Warehouse"
ITEM = 2026
RE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$")


def parse(path):
    prog = []
    for line in read_input(path):
        if not line.strip():
            continue
        m = RE.match(line.strip())
        add, sub, cond, y = m.groups()
        prog.append((line.strip(), "add" if add else "sub", int(add or sub), cond, int(y) if y else 0))
    return prog


def run(prog, acc):
    """Returns [(before, after, fired)] per instruction."""
    out = []
    for _, op, x, cond, y in prog:
        fired = cond is None or (acc < y if cond == "<" else acc > y)
        after = (acc + x if op == "add" else x - acc) if fired else acc
        out.append((acc, after, fired))
        acc = after
    return out


sample = parse(ROOT / "Day11/sample.txt")
problem = parse(ROOT / "Day11/problem.txt")
sample_trace = run(sample, ITEM)
problem_trace = run(problem, ITEM)
answer = problem_trace[-1][1]
fired = sum(t[2] for t in problem_trace)


# ---------------------------------------------------------------- scenes
def rules_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "One register: the accumulator, acc", 30, GREEN)
    rows = [
        ("acc = acc + X", "add X"),
        ("acc = X - acc", "subtract acc from X"),
        ("... if acc < Y", "only run when acc is below Y"),
        ("... if acc > Y", "only run when acc is above Y"),
    ]
    for i, (code, note) in enumerate(rows):
        a = ease(seg(p, 0.05 + i * 0.12, 0.2 + i * 0.12))
        y = 165 + i * 66
        panel(d, (80, y - 8, 520, y + 46), fill=fade(PANEL, a))
        text(d, (100, y + 19), code, 28, fade(GOLD if i < 2 else CYAN, a), mono=True, anchor="lm")
        text(d, (550, y + 19), note, 28, fade(FG, a), anchor="lm")
    # small worked example
    a = ease(seg(p, 0.6, 0.75))
    y = 470
    text(d, (80, y), "acc = 11", 30, fade(FG, a), mono=True)
    text(d, (80, y + 50), "acc = acc + -3", 30, fade(FG, ease(seg(p, 0.68, 0.8))), mono=True)
    text(d, (520, y + 50), "-> 8", 30, fade(GOLD, ease(seg(p, 0.72, 0.84))), mono=True)
    text(d, (80, y + 100), "acc = 93 - acc", 30, fade(FG, ease(seg(p, 0.78, 0.9))), mono=True)
    text(d, (520, y + 100), "-> 85", 30, fade(GOLD, ease(seg(p, 0.82, 0.94))), mono=True)


def example_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 85), f"Start with acc = {ITEM}, run top to bottom", 28, GREEN)
    k = int(seg(p, 0.06, 0.85) * len(sample) + 0.0001)
    size, lh, y0 = 24, 40, 135
    for i, ((line, *_), (before, after, fire)) in enumerate(zip(sample, sample_trace)):
        y = y0 + i * lh
        if i == k and k < len(sample):
            d.rectangle((70, y - 4, 1210, y + lh - 8), fill=(50, 50, 95))
        col = FG if i >= k else (GREEN if fire else DIM)
        text(d, (90, y), line, size, col, mono=True)
        if i < k:
            if fire:
                text(d, (800, y), f"{before} -> {after}", size, GOLD, mono=True)
            else:
                w = text_width(line, size, True)
                d.line((90, y + size * 0.6, 90 + w, y + size * 0.6), fill=RED, width=2)
                text(d, (800, y), f"{before}: skipped", size, DIM, mono=True)
    if k >= len(sample):
        a = ease(seg(p, 0.86, 0.96))
        text(d, (W / 2, y0 + len(sample) * lh + 25), f"location {sample_trace[-1][1]}", 40, fade(GOLD, a),
             mono=True, bold=True, anchor="mm")


CODE = [
    "readonly record struct Instruction(Op Op, long X, Cond Cond, long Y)",
    "{",
    "    public bool Applies(long acc) => Cond switch",
    "    {",
    "        Cond.LessThan    => acc < Y,",
    "        Cond.GreaterThan => acc > Y,",
    "        _ => true,",
    "    };",
    "    public long Execute(long acc) => !Applies(acc) ? acc",
    "        : Op == Op.Add ? acc + X : X - acc;",
    "}",
    "",
    "var location = program.Aggregate(2026L, (acc, ins) => ins.Execute(acc));",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The C# solution", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (60, 140), CODE, size=22, reveal=seg(p, 0, 0.25), highlight=hl, width=1160)


def slog(v):
    return math.copysign(math.log10(1 + abs(v)), v)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 85), f"Real input: {len(problem)} instructions, {fired} fire, {len(problem) - fired} are skipped",
         28, GREEN)
    x0, x1, y0, y1 = 170, 1220, 150, 600
    lim = 15
    yc = (y0 + y1) / 2

    def Y(v):
        return yc - slog(v) / lim * (y1 - y0) / 2

    for k in (0, 5, 10, 15):
        for s in ((1, -1) if k else (1,)):
            y = Y(s * 10 ** k) if k else yc
            d.line((x0, y, x1, y), fill=PANEL if k else DIM, width=1)
            text(d, (x0 - 12, y), (f"{'-' if s < 0 else ''}10^{k}" if k else "0"), 20, DIM, mono=True, anchor="rm")
    text(d, (x0 - 12, y1 + 30), "acc (log scale)", 20, DIM, anchor="lm")
    text(d, ((x0 + x1) / 2, y1 + 30), "instruction ->", 20, DIM, anchor="mm")
    n = len(problem)
    shown = int(ease(seg(p, 0.05, 0.75)) * n)
    pts = [(x0, Y(ITEM))] + [(x0 + (i + 1) / n * (x1 - x0), Y(problem_trace[i][1])) for i in range(shown)]
    if len(pts) > 1:
        d.line(pts, fill=GREEN, width=2)
    for i in range(shown):
        x, y = pts[i + 1]
        c = GREEN if problem_trace[i][2] else RED
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=c)
    hx, hy = pts[-1]
    d.ellipse((hx - 7, hy - 7, hx + 7, hy + 7), fill=GOLD)
    if shown >= n:
        a = ease(seg(p, 0.78, 0.92))
        text(d, (hx - 12, hy - 22), f"{answer:,}", 30, fade(GOLD, a), mono=True, bold=True, anchor="rm")


# ---------------------------------------------------------------- Part 2: histogram of starting values
INF = 10 ** 30


def hist_step(segs, ins):
    _, add, x, cond, y = ins
    add = add == "add"
    fl, fh = (-10 ** 40, y - 1) if cond == "<" else (y + 1, 10 ** 40) if cond == ">" else (-10 ** 40, 10 ** 40)
    delta = {}

    def put(lo, hi, c):
        if lo <= hi:
            delta[lo] = delta.get(lo, 0) + c
            delta[hi + 1] = delta.get(hi + 1, 0) - c

    for lo, hi, c in segs:
        a, b = max(lo, fl), min(hi, fh)
        if a <= b:
            put(a + x, b + x, c) if add else put(x - b, x - a, c)
        if lo < fl:
            put(lo, min(hi, fl - 1), c)
        if hi > fh:
            put(max(lo, fh + 1), hi, c)
    keys, out, cur = sorted(delta), [], 0
    for k, k2 in zip(keys, keys[1:]):
        cur += delta[k]
        if cur:
            if out and out[-1][2] == cur and out[-1][1] == k - 1:
                out[-1] = (out[-1][0], k2 - 1, cur)
            else:
                out.append((k, k2 - 1, cur))
    return out


def histograms(prog):
    hs = [[(-INF, INF, 1)]]
    for ins in prog:
        hs.append(hist_step(hs[-1], ins))
    return hs


def count_at(segs, v):
    return sum(c for lo, hi, c in segs if lo <= v <= hi)


sample_hists = histograms(sample)
problem_hists = histograms(problem)
answer2 = count_at(problem_hists[-1], ITEM)
sample_answer2 = count_at(sample_hists[-1], ITEM)


def draw_hist(d, box, segs, lim, maxc, guard=None, label_size=20, linear=None):
    """Histogram: x = symmetric log of the value (or linear over `linear`=(lo, hi, tick)),
    bar height = log of the count."""
    x0, y0, x1, y1 = box
    top = math.log10(maxc) + 0.3

    def X(v):
        if linear:
            lo, hi, _ = linear
            v = max(lo, min(hi, v))
            return x0 + (v - lo) / (hi - lo) * (x1 - x0)
        v = max(-10 ** lim, min(10 ** lim, v))
        return (x0 + x1) / 2 + slog(v) / lim * (x1 - x0) / 2

    def Yc(c):
        return y1 - (math.log10(c) + 0.3) / top * (y1 - y0)

    if linear:
        lo, hi, tick = linear
        for v in range(lo, hi + 1, tick):
            d.line((X(v), y0, X(v), y1), fill=DIM if v == 0 else PANEL, width=1)
            text(d, (X(v), y1 + 18), v, label_size, DIM, mono=True, anchor="mm")
    step = 5 if lim > 8 else 1
    for k in (range(0, lim + 1, step) if not linear else ()):
        for sg in ((1, -1) if k else (1,)):
            x = X(sg * 10 ** k) if k else X(0)
            d.line((x, y0, x, y1), fill=PANEL if k else DIM, width=1)
            text(d, (x, y1 + 18), (f"{'-' if sg < 0 else ''}10^{k}" if k else "0"), label_size, DIM, mono=True,
                 anchor="mm")
    if guard and guard[3]:
        _, _, _, cond, y = guard
        gx = X(y)
        if cond == "<":
            d.rectangle((x0, y0, gx, y1), fill=(20, 40, 30))
        else:
            d.rectangle((gx, y0, x1, y1), fill=(20, 40, 30))
        d.line((gx, y0, gx, y1), fill=GREEN, width=2)
    ix = X(ITEM)
    for yy in range(int(y0), int(y1), 14):  # dashed marker for the item number
        d.line((ix, yy, ix, min(y1, yy + 7)), fill=GOLD, width=1)
    for lo, hi, c in segs:
        hit = lo <= ITEM <= hi
        a = X(lo)
        b = max(X(hi + 1), a + 2)
        d.rectangle((a, Yc(c), b, y1), fill=GREEN)
    hit = [c for lo, hi, c in segs if lo <= ITEM <= hi]
    if hit:  # the bar the answer is read from, drawn wide enough to see
        d.rectangle((ix - 4, Yc(hit[0]), ix + 4, y1), fill=GOLD)
    return X


def hist_example_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 85), f"Part 2: which starting values end at {ITEM}?", 28, GREEN)
    k = min(len(sample), int(seg(p, 0.05, 0.8) * (len(sample) + 1)))
    segs = sample_hists[k]
    maxc = max(c for h in sample_hists for _, _, c in h)
    guard = sample[k] if k < len(sample) else None
    draw_hist(d, (120, 150, 1160, 520), segs, 4, maxc, guard, linear=(-1000, 6000, 1000))
    line = sample[k][0] if k < len(sample) else "done"
    text(d, (80, 575), f"after {k} of {len(sample)} lines", 26, DIM)
    text(d, (420, 575), line, 26, FG, mono=True)
    text(d, (80, 620), f"starting values that land on {ITEM}:", 28, FG)
    text(d, (620, 620), f"{count_at(segs, ITEM)}", 34, GOLD, mono=True, bold=True)


def hist_real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 85), f"Real input: never more than {max(len(h) for h in problem_hists)} ranges to track", 28,
         GREEN)
    k = min(len(problem), int(ease(seg(p, 0.05, 0.75)) * (len(problem) + 1)))
    segs = problem_hists[k]
    maxc = max(c for h in problem_hists for _, _, c in h)
    draw_hist(d, (120, 140, 1180, 520), segs, 15, maxc)
    text(d, (60, 575), f"after {k} of {len(problem)} instructions: {len(segs)} ranges", 26, DIM)
    a = ease(seg(p, 0.8, 0.95))
    text(d, (60, 625), f"count at {ITEM}:", 30, fade(FG, a))
    text(d, (300, 622), f"{count_at(segs, ITEM):,}", 40, fade(GOLD, a), mono=True, bold=True)


def final_card(img, d, p):
    a = ease(seg(p, 0, 0.3))
    for i, (label, val, note) in enumerate((("Part 1", answer, f"location of item {ITEM}"),
                                             ("Part 2", answer2, f"location IDs that give item {ITEM}"))):
        x = W / 2 + (i * 2 - 1) * 300
        al = ease(seg(p, 0.1 + i * 0.2, 0.4 + i * 0.2))
        text(d, (x, H / 2 - 70), label, 40, fade(FG, a), anchor="mm")
        text(d, (x, H / 2 + 5), f"{val}", 50, fade(GOLD, al), bold=True, mono=True, anchor="mm")
        text(d, (x, H / 2 + 75), note, 24, fade(DIM, al), anchor="mm")
    _stars(d, p)


scenes = [
    Scene("Day eleven of Advent of Code twenty twenty six: Sprawling Warehouse. Let's run the warehouse's "
          "logistics program by hand, to find where item twenty twenty six is stored.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("The machine has one register, the accumulator. A line either adds a number to it, or subtracts it "
          "from a number, and any line can carry a less than or greater than condition.",
          rules_scene, pad=0.8),
    Scene("Start the accumulator at twenty twenty six and run each line once, from top to bottom. "
          "Lines whose condition is false are simply skipped. In the example, the accumulator ends at "
          "thirty five forty five, and that's the location.",
          example_scene, pad=0.8),
    Scene("In C sharp, each line becomes a small record. Applies checks the condition, Execute does the "
          "arithmetic, and Aggregate folds the whole program over the starting value. "
          "The numbers get big, so everything is a long.",
          code_scene),
    Scene(f"The real program has {len(problem)} instructions. The accumulator swings to tens of trillions either "
          f"way, and ends at {answer:,}. That's part one.",
          real_scene, pad=0.8),
    Scene("Part two asks how many starting values end at twenty twenty six. Rather than trying them one by one, "
          "push a histogram through the program: how many starting values sit on each value. Each line shifts or "
          f"mirrors part of it, and overlaps add up. The example gives {sample_answer2}.",
          hist_example_scene, pad=0.8),
    Scene("The histogram is just a list of ranges with a count for each, and on the real input it never needs more "
          "than about a hundred and thirty of them. Read off the count at twenty twenty six, "
          f"and part two is {answer2:,}.",
          hist_real_scene, pad=0.8),
    Scene("Two stars. That's day eleven!", final_card, min_seconds=4.0),
]

if __name__ == "__main__":
    out = ROOT / "Day11/video/Day11.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            for q in (0.4, 0.95):
                snapshot(s, q, out.parent / "build" / f"snap{i}_{int(q * 10)}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
