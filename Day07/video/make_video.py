"""Day 7 explainer video. Run from repo root: python Day07/video/make_video.py [--preview | --snap]"""
import math
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403

DAY, TITLE = 7, "Lava Flows"
KIND_COLOR = {"at": GREEN, "from": BLUE, "between": PURPLE}


# ---------------------------------------------------------------- solve (same fixpoint as Program.cs)
def parse(line):
    if m := re.match(r"^(\w+) is at (-?\d+),(-?\d+)$", line):
        return dict(line=line, name=m[1], kind="at", d=(int(m[2]), int(m[3])))
    if m := re.match(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$", line):
        return dict(line=line, name=m[1], kind="from", a=m[4], d=(int(m[2]), int(m[3])))
    m = re.match(r"^(\w+) is between (\w+) and (\w+)$", line)
    return dict(line=line, name=m[1], kind="between", a=m[2], b=m[3])


def solve(path):
    rules = [parse(l) for l in read_input(path) if l]
    known, via, events, sweep, progress = {}, {}, [], 0, True
    while progress:
        progress, sweep = False, sweep + 1
        for i, r in enumerate(rules):
            p = None
            if r["kind"] == "at":
                p = r["d"]
            elif r["kind"] == "from" and r["a"] in known:
                a = known[r["a"]]
                p = (a[0] + r["d"][0], a[1] + r["d"][1])
            elif r["kind"] == "between" and r["a"] in known and r["b"] in known:
                a, b = known[r["a"]], known[r["b"]]
                assert (a[0] + b[0]) % 2 == 0 and (a[1] + b[1]) % 2 == 0
                p = ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)
            status = "wait" if p is None else "dup" if r["name"] in known else "new"
            if status == "dup":
                assert known[r["name"]] == p
            if status == "new":
                known[r["name"]] = p
                via[r["name"]] = i
                progress = True
            events.append((i, sweep, status))
    chain, seen = [], set()

    def visit(n):
        if n in seen:
            return
        seen.add(n)
        r = rules[via[n]]
        if r["kind"] != "at":
            visit(r["a"])
        if r["kind"] == "between":
            visit(r["b"])
        chain.append(n)
    visit("SHOVEL")
    per_sweep = Counter(s for _, s, st in events if st == "new")
    return dict(rules=rules, known=known, via=via, events=events, sweeps=sweep, chain=chain, per_sweep=per_sweep)


S = solve(ROOT / "Day07/sample.txt")
P = solve(ROOT / "Day07/problem.txt")
SHOVEL = P["known"]["SHOVEL"]


def linear_solve(rules):
    """Part 2: exact Gaussian elimination, one rule at a time (same as Program.cs).
    Returns {name: (x, y)} of pinned locations and, per rule, how many are pinned so far."""
    pivots, pinned, progress = {}, {}, []

    def add(row, v, c):
        t = row[0].get(v, Fraction(0)) + c
        if t == 0:
            row[0].pop(v, None)
        else:
            row[0][v] = t

    def sub_scaled(row, other, f):
        for v, c in other[0].items():
            add(row, v, -f * c)
        row[1] -= f * other[1]
        row[2] -= f * other[2]

    for r in rules:
        rhs = (0, 0) if r["kind"] == "between" else r["d"]
        eq = [{}, Fraction(rhs[0]), Fraction(rhs[1])]
        add(eq, r["name"], Fraction(2 if r["kind"] == "between" else 1))
        if r["kind"] != "at":
            add(eq, r["a"], Fraction(-1))
        if r["kind"] == "between":
            add(eq, r["b"], Fraction(-1))
        for v in list(eq[0]):
            if v in pivots and v in eq[0]:
                sub_scaled(eq, pivots[v], eq[0][v])
        if eq[0]:
            pv = next(iter(eq[0]))
            inv = 1 / eq[0][pv]
            eq = [{v: c * inv for v, c in eq[0].items()}, eq[1] * inv, eq[2] * inv]
            for row in pivots.values():
                if pv in row[0]:
                    sub_scaled(row, eq, row[0][pv])
            pivots[pv] = eq
            for v, row in pivots.items():
                if len(row[0]) == 1 and v not in pinned:
                    pinned[v] = (row[1], row[2])
        progress.append(list(pinned))
    return pinned, progress


PINNED, PROGRESS = linear_solve(P["rules"])
XPOS = tuple(int(c) for c in PINNED["X"])
ANS1, ANS2 = f"{SHOVEL[0]},{SHOVEL[1]}", f"{XPOS[0]},{XPOS[1]}"


def mapper(sol, box, names=None):
    pts = [sol["known"][n] for n in (names or sol["known"])]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0, x1, y1 = box
    sc = min((x1 - x0) / max(1, max(xs) - min(xs)), (y1 - y0) / max(1, max(ys) - min(ys)))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return lambda n: ((x0 + x1) / 2 + (sol["known"][n][0] - cx) * sc, (y0 + y1) / 2 + (sol["known"][n][1] - cy) * sc)


def draw_link(d, sol, M, n, color, width=2):
    r = sol["rules"][sol["via"][n]]
    if r["kind"] == "from":
        d.line((*M(r["a"]), *M(n)), fill=color, width=width)
    elif r["kind"] == "between":
        (ax, ay), (bx, by) = M(r["a"]), M(r["b"])
        steps = 24  # dashed line between the two parents
        for k in range(0, steps, 2):
            d.line((lerp(ax, bx, k / steps), lerp(ay, by, k / steps),
                    lerp(ax, bx, (k + 1) / steps), lerp(ay, by, (k + 1) / steps)), fill=color, width=width)


def dot(d, xy, r, color):
    x, y = xy
    d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def puzzle_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 90), "location instructions", 24, DIM)
    shown = seg(p, 0, 0.25) * len(S["rules"])
    panel(d, (60, 130, 620, 130 + 50 * len(S["rules"]) + 20))
    for i, r in enumerate(S["rules"]):
        if i < shown:
            text(d, (80, 145 + i * 50), r["line"], 28, KIND_COLOR[r["kind"]] if p > 0.3 else FG, mono=True)
    kinds = [("is at x,y", "a fixed position", GREEN), ("is dx,dy from X", "an offset from X", BLUE),
             ("is between X and Y", "the exact midpoint", PURPLE)]
    for k, (a, b, c) in enumerate(kinds):
        t = ease(seg(p, 0.3 + 0.12 * k, 0.4 + 0.12 * k))
        y = 160 + k * 110
        text(d, (680, y), a, 30, fade(c, t), mono=True)
        text(d, (680, y + 42), b, 26, fade(FG, t))
    if p > 0.75:
        text(d, (680, 520), "Goal: where is the SHOVEL?", 32, fade(GOLD, seg(p, 0.75, 0.85)), bold=True)


def sweep_scene(img, d, p):
    header(d, DAY, TITLE)
    ev = S["events"]
    k = seg(p, 0.05, 0.85) * len(ev)
    cur = ev[min(len(ev) - 1, int(k))]
    text(d, (60, 85), f"sweep {cur[1]}" if p < 0.86 else f"sweep {S['sweeps']}: nothing new, stop", 28, GOLD)
    # rule list with values filled in so far
    known_now = {}
    for j in range(min(len(ev), int(k))):
        i, sw, st = ev[j]
        if st == "new":
            known_now[S["rules"][i]["name"]] = S["known"][S["rules"][i]["name"]]
    panel(d, (40, 130, 700, 130 + 50 * len(S["rules"]) + 20))
    for i, r in enumerate(S["rules"]):
        y = 145 + i * 50
        if i == cur[0] and p < 0.86:
            d.rectangle((44, y - 6, 696, y + 40), fill=(50, 50, 95))
        has = r["name"] in known_now
        text(d, (60, y), r["line"], 24, FG if has else DIM, mono=True)
        if has:
            v = known_now[r["name"]]
            text(d, (690, y + 2), f"{v[0]},{v[1]}", 22, GOLD if r["name"] == "SHOVEL" else GREEN, mono=True,
                 anchor="ra")
    text(d, (60, 580), "G needs H, which is never defined: it just stays unknown.", 22,
         fade(DIM, seg(p, 0.6, 0.7)))
    # the map
    M = mapper(S, (800, 150, 1200, 560))
    panel(d, (760, 110, 1240, 600), fill=(20, 20, 45))
    for n in known_now:
        draw_link(d, S, M, n, (70, 90, 70), 2)
    for n in known_now:
        r = S["rules"][S["via"][n]]
        c = GOLD if n == "SHOVEL" else KIND_COLOR[r["kind"]]
        dot(d, M(n), 9, c)
        text(d, (M(n)[0] + 12, M(n)[1] - 26), n, 20, c, mono=True, bold=True)


CODE = [
    "for (bool progress = true; progress; sweeps++)",
    "{",
    "    progress = false;",
    "    foreach (var rule in rules)",
    "    {",
    "        if (rule.TryResolve(known) is not { } pos) continue;",
    "        if (known.ContainsKey(rule.Name)) continue;  // must agree",
    "        known[rule.Name] = pos;",
    "        progress = true;",
    "    }",
    "}",
    "known[\"SHOVEL\"]                                  // Part 1",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The fixpoint loop in C#", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 140), CODE, size=24, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    names = len({r["name"] for r in P["rules"]})
    twice = sum(1 for v in Counter(r["name"] for r in P["rules"]).values() if v > 1)
    text(d, (60, 95), "Real input", 30, GREEN)
    rows = [f"{len(P['rules'])} instructions", f"{names} names ({twice} repeated)",
            f"{len(P['known'])} can be located", f"{P['sweeps']} sweeps",
            f"{len(P['chain'])} of them lead to the SHOVEL"]
    for i, s in enumerate(rows):
        text(d, (60, 145 + i * 42), s, 26, fade(FG, seg(p, 0.03 * i, 0.03 * i + 0.1)))
    # new locations found per sweep
    text(d, (60, 380), "new locations per sweep", 22, DIM)
    mx = max(P["per_sweep"].values())
    for s in range(1, P["sweeps"] + 1):
        v = P["per_sweep"].get(s, 0)
        h = 200 * v / mx * ease(seg(p, 0.05, 0.35))
        x = 60 + (s - 1) * 30
        d.rectangle((x, 640 - h, x + 22, 640), fill=GREEN)
        text(d, (x + 11, 662), s, 16, DIM, anchor="mm")
    # map: every known location, then the SHOVEL chain in gold
    box = (560, 100, 1220, 660)
    M = mapper(P, (590, 130, 1190, 630), P["chain"])
    panel(d, box, fill=(20, 20, 45))
    for n in P["known"]:
        x, y = M(n)
        if box[0] + 6 < x < box[2] - 6 and box[1] + 6 < y < box[3] - 6:
            dot(d, (x, y), 3, fade((70, 130, 70), seg(p, 0.1, 0.3)))
    k = seg(p, 0.35, 0.85) * len(P["chain"])
    for j, n in enumerate(P["chain"]):
        if j >= k:
            break
        draw_link(d, P, M, n, GOLD, 2)
        dot(d, M(n), 4, GOLD)
    if p > 0.85:
        x, y = M("SHOVEL")
        a = ease(seg(p, 0.85, 0.95))
        d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=fade(GOLD, a), width=3)
        lbl = f"SHOVEL {SHOVEL[0]},{SHOVEL[1]}"
        right = x + 20 + text_width(lbl, 24, True, True) < box[2] - 10
        tw = text_width(lbl, 24, True, True)
        lx = x + 20 if right else x - 20 - tw
        d.rounded_rectangle((lx - 8, y + 24, lx + tw + 8, y + 62), radius=6, fill=fade(BG, a))
        text(d, (x + 20 if right else x - 20, y + 30), lbl, 24, fade(GOLD, a), bold=True, mono=True,
             anchor="la" if right else "ra")


def x_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 90), "Part 2: where is X?", 30, GREEN)
    lines = [("X is between CPFV and VRTKCV", GOLD), ("RRJ is between CPFV and VRTKCV", FG),
             ("CPFV is ... never defined!", RED)]
    for i, (l, c) in enumerate(lines):
        if p > 0.05 + 0.08 * i:
            text(d, (60, 150 + i * 46), l, 26, fade(c, seg(p, 0.05 + 0.08 * i, 0.12 + 0.08 * i)), mono=True)
    if p > 0.3:
        text(d, (60, 300), "Sweeping stalls. But every line is an equation:", 26, fade(FG, seg(p, 0.3, 0.38)))
    rows = [("N is at x,y", "N = (x, y)", GREEN), ("N is dx,dy from A", "N - A = (dx, dy)", BLUE),
            ("N is between A and B", "2N - A - B = (0, 0)", PURPLE)]
    for i, (a, b, c) in enumerate(rows):
        t = ease(seg(p, 0.4 + 0.1 * i, 0.5 + 0.1 * i))
        y = 360 + i * 60
        text(d, (80, y), a, 26, fade(c, t), mono=True)
        text(d, (560, y), "->", 26, fade(DIM, t), mono=True)
        text(d, (640, y), b, 26, fade(GOLD, t), mono=True)
    if p > 0.75:
        text(d, (60, 580), "804 equations: solve them all at once (Gaussian elimination)", 26,
             fade(FG, seg(p, 0.75, 0.85)))


def solve_scene(img, d, p):
    header(d, DAY, TITLE)
    k = int(seg(p, 0.05, 0.75) * len(P["rules"]))
    names = PROGRESS[k - 1] if k else []
    text(d, (60, 95), "Real input, exact fractions", 28, GREEN)
    text(d, (60, 150), f"equations used  {k:>3} / {len(P['rules'])}", 26, FG, mono=True)
    text(d, (60, 192), f"pinned down     {len(names):>3}", 26, FG, mono=True)
    algebra_only = sum(1 for n in names if n not in P["known"])
    text(d, (60, 234), f"  ...by algebra {algebra_only:>3}", 26, CYAN, mono=True)
    box = (560, 90, 1230, 690)
    panel(d, box, fill=(20, 20, 45))
    pts = {n: (float(v[0]), float(v[1])) for n, v in PINNED.items()}
    xs, ys = [v[0] for v in pts.values()], [v[1] for v in pts.values()]
    sc = min((box[2] - box[0] - 60) / (max(xs) - min(xs)), (box[3] - box[1] - 60) / (max(ys) - min(ys)))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    M = lambda v: ((box[0] + box[2]) / 2 + (v[0] - cx) * sc, (box[1] + box[3]) / 2 + (v[1] - cy) * sc)
    for n in names:
        if n != "X":
            dot(d, M(pts[n]), 3, (50, 110, 50) if n in P["known"] else CYAN)
    if "X" in names:
        a = ease(seg(p, 0.75, 0.85))
        x, y = M(pts["X"])
        c = fade(RED, a)
        d.line((x - 14, y - 14, x + 14, y + 14), fill=c, width=4)
        d.line((x - 14, y + 14, x + 14, y - 14), fill=c, width=4)
        d.ellipse((x - 22, y - 22, x + 22, y + 22), outline=c, width=3)
        lbl = f"X {ANS2}"
        tw = text_width(lbl, 24, True, True)
        d.rounded_rectangle((x + 26, y + 8, x + 42 + tw, y + 46), radius=6, fill=BG)
        text(d, (x + 34, y + 14), lbl, 24, c, bold=True, mono=True)
        text(d, (60, 320), "X is pinned down at", 28, fade(FG, a))
        text(d, (60, 365), ANS2, 44, fade(RED, a), bold=True, mono=True)
        text(d, (60, 440), "(the proof uses 613 of the 804 lines)", 22, fade(DIM, seg(p, 0.85, 0.95)))


def answers_card(d, p, items, note=""):
    a = ease(seg(p, 0, 0.3))
    for k, (label, value) in enumerate(items):
        y = H / 2 - 90 + k * 130
        text(d, (W / 2 - 220, y), label, 40, fade(FG, a), anchor="rm")
        text(d, (W / 2 - 170, y), value, 72, fade(GOLD, ease(seg(p, 0.1 + 0.15 * k, 0.4 + 0.15 * k))),
             bold=True, mono=True, anchor="lm")
    if note:
        text(d, (W / 2, H / 2 + 170), note, 26, fade(DIM, ease(seg(p, 0.4, 0.7))), anchor="mm")
    rnd = random.Random(7)
    for _ in range(60):
        x, y = rnd.randrange(W), rnd.randrange(H)
        tw = 0.5 + 0.5 * math.sin(p * 12 + x * 0.05 + y)
        d.point((x, y), fill=fade(GOLD, 0.25 + 0.5 * tw))


scenes = [
    Scene("Day seven of Advent of Code twenty twenty six: Lava Flows. "
          "We need to dig up an emergency shovel, using a page of very roundabout directions.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("Every location gets a name and is described in one of three ways: at a fixed coordinate, "
          "as an offset from another location, or exactly halfway between two others. "
          "We want the coordinates of the shovel.",
          puzzle_scene, pad=0.8),
    Scene("Rather than chasing references by hand, we sweep down the list again and again. "
          "Any line whose inputs are already known gets filled in. In the example, the shovel appears "
          "during the second sweep, and the third sweep finds nothing new, so we stop.",
          sweep_scene, pad=0.8),
    Scene("In C#, that's a loop that keeps sweeping until a pass makes no progress. "
          "Each rule tries to resolve itself from the locations we already know.",
          code_scene),
    Scene(f"The real list has {len(P['rules'])} instructions, and lots of names are described more than once, "
          "or depend on places that are never defined. Every repeat agrees, and every midpoint lands on whole "
          f"numbers. After {P['sweeps']} sweeps, a chain of {len(P['chain'])} locations leads to the shovel.",
          real_scene, pad=1.0),
    Scene("Part two asks for the location named X. But X is halfway between a name that is never defined "
          "and another unknown, so sweeping gets stuck. The trick is to see every line as a linear equation.",
          x_scene, pad=0.8),
    Scene(f"Solving all {len(P['rules'])} equations together, with exact fractions, pins down {len(PINNED)} "
          f"locations, far more than sweeping found. One of them is X, at {XPOS[0]}, {XPOS[1]}.",
          solve_scene, pad=0.8),
    Scene(f"So the shovel is at {SHOVEL[0]}, {SHOVEL[1]}, and the X is at {XPOS[0]}, {XPOS[1]}. That's day seven!",
          lambda img, d, p: answers_card(d, p, [("Part 1: SHOVEL", ANS1), ("Part 2: X", ANS2)])),
]

if __name__ == "__main__":
    out = ROOT / "Day07/video/Day07.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            for q in (0.5, 0.95):
                snapshot(s, q, out.parent / "build" / f"snap{i}_{int(q * 100)}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
