"""Day 3 explainer video. Run from repo root: python Day03/video/make_video.py [--snap | --preview]"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403
from aocvideo import _stars  # noqa: E402

DAY, TITLE = 3, "Foggy Forest"
sample = [l for l in read_input(ROOT / "Day03/sample.txt") if l]       # 5 squares
tilted = [l for l in read_input(ROOT / "Day03/sample2.txt") if l]      # 2 squares (+ a tilted one that doesn't count)
problem = [l for l in read_input(ROOT / "Day03/problem.txt") if l]


def squares(m):
    """All (r, c, k): top-left corner and side length of squares with trees on all four corners."""
    R, C = len(m), len(m[0])
    t = lambda r, c: m[r][c] == "#"
    out, checks = [], []
    for r in range(R):
        for c in range(C):
            if not t(r, c):
                continue
            for k in range(1, min(R - r, C - c)):
                ok = t(r, c + k) and t(r + k, c) and t(r + k, c + k)
                checks.append((r, c, k, ok))
                if ok:
                    out.append((r, c, k))
    return out, checks


def any_squares(m):
    """Part 2: all (r, c, dr, dc) - corner A and canonical edge A->B (dc > 0, dr >= 0) - of squares at any rotation."""
    T = {(r, c) for r, row in enumerate(m) for c, ch in enumerate(row) if ch == "#"}
    out = []
    for a in sorted(T):
        for b in sorted(T):
            dr, dc = b[0] - a[0], b[1] - a[1]
            if dc > 0 and dr >= 0 and (a[0] + dc, a[1] - dr) in T and (b[0] + dc, b[1] - dr) in T:
                out.append((a[0], a[1], dr, dc))
    return out


def corners(q):
    r, c, dr, dc = q
    return [(r, c), (r + dr, c + dc), (r + dr + dc, c + dc - dr), (r + dc, c - dr)]


sample_sq, sample_checks = squares(sample)
problem_sq, problem_checks = squares(problem)
trees = sum(l.count("#") for l in problem)
answer = len(problem_sq)
rot_sample = any_squares(rotated := [l for l in read_input(ROOT / "Day03/sample4.txt") if l])
problem_any = any_squares(problem)
answer2 = len(problem_any)
n_rotated = sum(1 for q in problem_any if q[2] != 0)


def tree_grid(d, origin, m, cell, alpha=1.0, dim=None):
    """Grid with tree cells drawn as green dots on a dark board."""
    ox, oy = origin
    d.rectangle((ox, oy, ox + cell * len(m[0]), oy + cell * len(m)), fill=fade((21, 21, 46), alpha))
    for r, row in enumerate(m):
        for c, ch in enumerate(row):
            x, y = ox + c * cell, oy + r * cell
            if cell >= 12:
                d.rectangle((x + 1, y + 1, x + cell - 1, y + cell - 1), outline=fade(PANEL, alpha))
            if ch == "#":
                col = DIM if dim and (r, c) in dim else GREEN
                if cell >= 12:
                    s = cell * 0.32
                    d.ellipse((x + cell / 2 - s, y + cell / 2 - s, x + cell / 2 + s, y + cell / 2 + s),
                              fill=fade(col, alpha))
                else:
                    d.rectangle((x, y, x + cell - 1, y + cell - 1), fill=fade(col, alpha))


def outline(d, origin, cell, sq, color, width=4):
    ox, oy = origin
    r, c, k = sq
    d.rectangle((ox + (c + 0.5) * cell, oy + (r + 0.5) * cell, ox + (c + k + 0.5) * cell, oy + (r + k + 0.5) * cell),
                outline=color, width=width)


def poly(d, origin, cell, q, color, width=4):
    ox, oy = origin
    pts = [(ox + (c + 0.5) * cell, oy + (r + 0.5) * cell) for r, c in corners(q)]
    d.line(pts + [pts[0]], fill=color, width=width, joint="curve")


def arrow(d, p0, p1, color, width=5, frac=1.0):
    (x0, y0), (x1, y1) = p0, p1
    x1, y1 = x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac
    d.line((x0, y0, x1, y1), fill=color, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1 + 4 * math.cos(ang), y1 + 4 * math.sin(ang)),
               (x1 + 16 * math.cos(ang + 2.6), y1 + 16 * math.sin(ang + 2.6)),
               (x1 + 16 * math.cos(ang - 2.6), y1 + 16 * math.sin(ang - 2.6))], fill=color)


# ------------------------------------------------------------------ scenes
def puzzle_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (70, 90), "Trees (#) on a grid. Count the squares with a tree on every corner.", 28,
         fade(FG, ease(seg(p, 0, 0.1))))
    examples = [
        (["#...#", ".....", ".....", ".....", "#...#"], [(0, 0, 4)], "1 square"),
        ([".....", ".....", ".##..", ".##..", "....."], [(2, 1, 1)], "1 square (size 1)"),
    ]
    cell = 44
    for i, (m, sqs, label) in enumerate(examples):
        a = ease(seg(p, 0.08 + i * 0.15, 0.2 + i * 0.15))
        o = (70 + i * 330, 170)
        tree_grid(d, o, m, cell, a)
        if p > 0.2 + i * 0.15:
            for s in sqs:
                outline(d, o, cell, s, fade(GOLD, seg(p, 0.2 + i * 0.15, 0.3 + i * 0.15)))
        text(d, (o[0] + cell * 2.5, o[1] + cell * 5 + 20), label, 24, fade(FG, a), anchor="ma")
    # the tilted one: two aligned squares count, the diamond does not
    a = ease(seg(p, 0.45, 0.6))
    cell2 = 40
    o = (720, 150)
    tree_grid(d, o, tilted, cell2, a)
    if p > 0.6:
        for s in [(0, 0, 4), (2, 2, 4)]:
            outline(d, o, cell2, s, fade(GOLD, seg(p, 0.6, 0.7)))
    if p > 0.72:
        ox, oy = o
        pt = lambda r, c: (ox + (c + 0.5) * cell2, oy + (r + 0.5) * cell2)
        diamond = [pt(0, 4), pt(2, 6), pt(4, 4), pt(2, 2), pt(0, 4)]
        d.line(diamond, fill=fade(RED, seg(p, 0.72, 0.8)), width=4)
    text(d, (o[0] + cell2 * 3.5, o[1] + cell2 * 7 + 20), "2 squares - the tilted red one doesn't count",
         24, fade(FG, ease(seg(p, 0.72, 0.82))), anchor="ma")
    text(d, (70, 640), "Squares must line up with the grid, and can be any size.", 30,
         fade(GOLD, ease(seg(p, 0.82, 0.92))), bold=True)


def scan_scene(img, d, p):
    header(d, DAY, TITLE)
    cell, o = 90, (90, 130)
    n = len(sample_checks)
    q = seg(p, 0.05, 0.8) * n
    i = min(n, int(q))
    done = sample_checks[:i]
    tree_grid(d, o, sample, cell)
    for r, c, k, ok in done:
        if ok:
            outline(d, o, cell, (r, c, k), GOLD, 6)
    if i < n:
        r, c, k, ok = sample_checks[i]
        outline(d, o, cell, (r, c, k), FG, 5)
        for rr, cc in [(r, c), (r, c + k), (r + k, c), (r + k, c + k)]:
            x, y = o[0] + (cc + 0.5) * cell, o[1] + (rr + 0.5) * cell
            col = FG if sample[rr][cc] == "#" else RED
            d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=col, width=4)
    # explanation + tally on the right
    x = 620
    text(d, (x, 130), "For every tree, as the top-left corner:", 26, FG)
    text(d, (x, 170), "  try every side length that fits,", 26, FG)
    text(d, (x, 210), "  and check the other three corners.", 26, FG)
    if i < n:
        r, c, k, ok = sample_checks[i]
        text(d, (x, 290), f"corner ({r}, {c})   side {k}", 30, FG, mono=True)
        text(d, (x, 335), "all trees: square!" if ok else "missing a corner", 28, GOLD if ok else RED)
    found = sum(1 for *_, ok in done if ok)
    text(d, (x, 430), f"checked {i} of {n}", 26, DIM)
    text(d, (x, 470), f"squares found: {found}", 40, GOLD if i == n else FG, bold=True)
    if i == n:
        text(d, (x, 535), "four small ones, plus one big one", 26, fade(FG, seg(p, 0.82, 0.9)))


CODE = [
    "long squares = 0;",
    "for (var r = 0; r < rows; r++)",
    "    for (var c = 0; c < cols; c++)",
    "    {",
    "        if (!Tree(r, c)) continue;          // top-left corner",
    "        for (var k = 1; r + k < rows && c + k < cols; k++)",
    "            if (Tree(r, c + k) && Tree(r + k, c) && Tree(r + k, c + k))",
    "                squares++;",
    "    }",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The core loop in C#", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (60, 140), CODE, size=23, reveal=seg(p, 0, 0.25), highlight=hl, width=1160)
    text(d, (80, 530), "Each square is counted exactly once, by its top-left corner and size.", 26,
         fade(FG, ease(seg(p, 0.6, 0.75))))
    text(d, (80, 575), "A 141 by 141 map is only about 64 thousand candidate checks: instant.", 26,
         fade(FG, ease(seg(p, 0.7, 0.85))))


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    cell, o = 4, (60, 82)
    tree_grid(d, o, problem, cell)
    k = int(ease(seg(p, 0.1, 0.8)) * len(problem_sq))
    for j, s in enumerate(problem_sq[:k]):
        recent = j >= k - 3 and k < len(problem_sq)
        outline(d, o, cell, s, GOLD if recent else mix(BG, GOLD, 0.3), 2 if recent else 1)
    x = 680
    rows = [
        ("Real input", f"{len(problem)} x {len(problem[0])}", FG),
        ("Trees", f"{trees:,}", FG),
        ("Candidates checked", f"{len(problem_checks):,}", FG),
        ("Square sizes", f"{min(s[2] for s in problem_sq)} to {max(s[2] for s in problem_sq)}", FG),
        ("Squares found", f"{k}", GOLD),
    ]
    for i, (a, b, c) in enumerate(rows):
        y = 170 + i * 70
        text(d, (x, y), a, 28, DIM, anchor="ls")
        text(d, (x + 520, y), b, 32, c, mono=True, bold=c is GOLD, anchor="rs")


def rotated_scene(img, d, p):
    header(d, DAY, TITLE)
    cell, o = 70, (70, 120)
    tree_grid(d, o, rotated, cell)
    ctr = lambda rc: (o[0] + (rc[1] + 0.5) * cell, o[1] + (rc[0] + 0.5) * cell)
    demo = (0, 2, 1, 2)
    A, B, C, D = corners(demo)
    # all six squares, faint, once the demo is done
    if p > 0.78:
        for q in rot_sample:
            if q != demo:
                poly(d, o, cell, q, fade(mix(BG, GOLD, 0.55), seg(p, 0.78, 0.88)), 3)
    if p > 0.62:
        poly(d, o, cell, demo, fade(GOLD, seg(p, 0.62, 0.7)), 6)
    arrow(d, ctr(A), ctr(B), FG, frac=ease(seg(p, 0.08, 0.2)))
    if p > 0.3:
        arrow(d, ctr(B), ctr(C), CYAN, frac=ease(seg(p, 0.3, 0.42)))
        arrow(d, ctr(A), ctr(D), CYAN, frac=ease(seg(p, 0.3, 0.42)))
    for lbl, rc, dx, dy in [("A", A, -34, -10), ("B", B, 34, -10)]:
        x, y = ctr(rc)
        text(d, (x + dx, y + dy), lbl, 30, FG, bold=True, anchor="mm")
    x = 640
    lines = [
        ("Part 2: squares can be rotated", GREEN, 0.0, 30),
        ("Pick two trees A and B. The edge from", FG, 0.08, 26),
        ("A to B is (2 across, 1 down).", FG, 0.08, 26),
        ("Turn that edge 90 degrees (cyan)", CYAN, 0.3, 26),
        ("to find the other two corners.", CYAN, 0.3, 26),
        ("Both are trees: a square!", GOLD, 0.62, 26),
        ("Only use edges pointing right and level", FG, 0.75, 26),
        ("or down, so each square counts once.", FG, 0.75, 26),
        (f"This map: {len(rot_sample)} squares, none grid-aligned.", GOLD, 0.85, 26),
    ]
    y = 120
    for i, (s_, c, t0, size) in enumerate(lines):
        if i in (1, 3, 5, 6, 8):
            y += 22
        text(d, (x, y), s_, size, fade(c, ease(seg(p, t0, t0 + 0.08))), bold=c in (GREEN, GOLD))
        y += 40


CODE2 = [
    "foreach (var a in trees)",
    "    foreach (var b in trees)",
    "    {",
    "        int dx = b.X - a.X, dy = b.Y - a.Y;",
    "        if (dx <= 0 || dy < 0) continue;",
    "        if (Tree(a.Y + dx, a.X - dy) &&",
    "            Tree(b.Y + dx, b.X - dy))",
    "            count++;",
    "    }",
]


def real2_scene(img, d, p):
    header(d, DAY, TITLE)
    cell, o = 4, (60, 82)
    tree_grid(d, o, problem, cell)
    k = int(ease(seg(p, 0.1, 0.8)) * len(problem_any))
    for q in problem_any[:k]:
        poly(d, o, cell, q, mix(BG, GOLD if q[2] == 0 else CYAN, 0.25), 1)
    for r, row in enumerate(problem):          # trees back on top of the outlines
        for c, ch in enumerate(row):
            if ch == "#":
                d.rectangle((o[0] + c * cell, o[1] + r * cell, o[0] + c * cell + cell - 1, o[1] + r * cell + cell - 1),
                            fill=GREEN)
    x = 670
    shown = problem_any[:k]
    rot = sum(1 for q in shown if q[2] != 0)
    rows = [("Grid-aligned", f"{len(shown) - rot}", GOLD), ("Rotated", f"{rot}", CYAN), ("All squares", f"{k}", FG)]
    for i, (a, b, c) in enumerate(rows):
        y = 125 + i * 52
        text(d, (x, y), a, 28, c, anchor="ls")
        text(d, (x + 540, y), b, 32, c, mono=True, bold=True, anchor="rs")
    code_block(d, (x - 10, 300), CODE2, size=19, reveal=seg(p, 0.05, 0.3), width=560)


def two_answers(d, p):
    a = ease(seg(p, 0, 0.3))
    for i, (label, value) in enumerate([("Part 1", answer), ("Part 2", answer2)]):
        x = W / 2 + (i * 2 - 1) * 250
        b = ease(seg(p, 0.1 + 0.15 * i, 0.4 + 0.15 * i))
        text(d, (x, H / 2 - 70), label, 40, fade(FG, a), anchor="mm")
        text(d, (x, H / 2 + 10), str(value), 88, fade(GOLD, b), bold=True, mono=True, anchor="mm")
    text(d, (W / 2, H / 2 + 110), "grid-aligned only  /  any rotation", 28, fade(DIM, ease(seg(p, 0.4, 0.6))),
         anchor="mm")
    _stars(d, p)


scenes = [
    Scene("Day three of Advent of Code twenty twenty six: Foggy Forest. "
          "We get a map of trees, and need to find the tell-tale squares that give away a planted forest.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("The map is a grid of trees and empty ground. We count every square that has a tree at all four corners. "
          "Squares can be any size, even two by two, but they have to line up with the grid, "
          "so a tilted diamond like the red one doesn't count.",
          puzzle_scene, pad=0.8),
    Scene("The trick is to count each square exactly once, by its top-left corner. "
          "So for every tree, try every side length that still fits on the map, and check the other three corners. "
          "On this example that finds four small squares and one big one, for a total of 5.",
          scan_scene, pad=1.0),
    Scene("In C#, that's three nested loops: over rows, over columns, and over side lengths, "
          "with a single check that the other three corners are trees.",
          code_scene),
    Scene(f"The real map is {len(problem)} by {len(problem[0])}, with {trees} trees. "
          f"Brute force only needs about sixty four thousand checks, and finds squares from size 1 all the way "
          f"up to {max(s[2] for s in problem_sq)}.",
          real_scene),
    Scene("In part two, squares can be rotated. Pick any two trees, A and B, as one edge. Turn that edge ninety degrees "
          "to find where the other two corners must be, and check for trees there. Only edges pointing right, "
          "and level or downward, are used, so each square is counted exactly once.",
          rotated_scene, pad=0.8),
    Scene(f"That's just a loop over pairs of trees. On the real map it finds the same {answer} grid-aligned squares, "
          f"plus {n_rotated} rotated ones, for {answer2} in total.",
          real2_scene),
    Scene(f"So part one is {answer}, and part two is {answer2}. That's day three!",
          lambda img, d, p: two_answers(d, p)),
]

if __name__ == "__main__":
    out = ROOT / "Day03/video/Day03.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            snapshot(s, 0.9, out.parent / "build" / f"snap{i}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
