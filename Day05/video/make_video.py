"""Day 5 explainer video. Run from repo root: python Day05/video/make_video.py [--snap|--preview]"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403

DAY, TITLE = 5, "Rhythmic Factory"


def parse(path):
    return re.findall(r"\[([^\]]+)\]", " ".join(read_input(path)))


def make(label):
    if label == "oct":
        return lambda v: int(oct(v)[2:])
    if label == "bksp":
        return lambda v: v // 10
    if label[0] == "*":
        a = int(label[1:]); return lambda v: v * a
    if label[0] == "/":
        a = int(label[1:]); return lambda v: v // a
    if "->" in label:
        a, b = label.split("->"); return lambda v: int(str(v).replace(a, b))
    return lambda v: int(str(v) + label)


def bfs(labels, presses=3):
    """Returns layers (values first reached at each depth, sorted) and parent links."""
    fs = [make(l) for l in labels]
    seen, frontier, layers, parent = {0}, [0], [[0]], {}
    for _ in range(presses):
        nxt = []
        for v in frontier:
            for bi, f in enumerate(fs):
                r = f(v)
                if r not in seen:
                    seen.add(r); nxt.append(r); parent[r] = (v, bi)
        layers.append(sorted(nxt))
        frontier = nxt
    return layers, parent


sample = parse(ROOT / "Day05/sample.txt")
problem = parse(ROOT / "Day05/problem.txt")
s_layers, s_parent = bfs(sample)
p_layers, p_parent = bfs(problem)
s_answer = sum(sum(l) for l in s_layers)
answer = sum(sum(l) for l in p_layers)
BCOL = [GREEN, GOLD, BLUE, RED, CYAN, ORANGE, PURPLE, (255, 136, 204), (170, 255, 119)]


def key(d, x, y, label, a=1.0, color=GREEN, size=30, lit=False):
    w = text_width(f"[{label}]", size, True) + 24
    d.rounded_rectangle((x, y, x + w, y + size + 20), radius=8, fill=fade((60, 60, 20) if lit else PANEL, a),
                        outline=fade(color, a), width=2)
    text(d, (x + w / 2, y + (size + 20) / 2), f"[{label}]", size, fade(GOLD if lit else FG, a), mono=True,
         anchor="mm")
    return x + w


def display(d, cx, cy, value, a=1.0, w=300):
    """The microwave screen."""
    d.rounded_rectangle((cx - w / 2, cy - 45, cx + w / 2, cy + 45), radius=10, fill=fade((10, 30, 10), a),
                        outline=fade(GREEN, a), width=3)
    text(d, (cx + w / 2 - 20, cy), value, 56, fade(GREEN, a), mono=True, bold=True, anchor="rm")


# ---------------------------------------------------------------- scenes
RULES = [("[A]", "append the digits of A", "0 -> 3 -> 33"),
         ("[*A]", "multiply by A", "123 -> 1353  (*11)"),
         ("[/A]", "divide by A, round down", "118 -> 16  (/7)"),
         ("[A->B]", "replace every digit A with B", "101 -> 808  (1->8)"),
         ("[oct]", "write it in octal", "123 -> 173"),
         ("[bksp]", "delete the last digit", "26 -> 2 -> 0")]


def rules_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "The display starts at 0. The buttons:", 28, FG)
    for i, (k, desc, ex) in enumerate(RULES):
        a = ease(seg(p, 0.05 + i * 0.1, 0.2 + i * 0.1))
        y = 160 + i * 72
        text(d, (80, y), k, 32, fade(GOLD, a), mono=True, bold=True)
        text(d, (260, y + 2), desc, 30, fade(FG, a))
        text(d, (800, y + 4), ex, 26, fade(DIM, a), mono=True)
    if p > 0.75:
        text(d, (80, 600), "Goal: sum every distinct value reachable in at most 3 presses",
             28, fade(GREEN, seg(p, 0.75, 0.9)))


DEMO = [(None, 0), ("9", 9), ("*9", 81), ("1->9", 89)]


def demo_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "Example buttons", 26, DIM)
    step = min(3, int(seg(p, 0.15, 0.85) * 4))
    lit = DEMO[step][0]
    x = 80
    for i, l in enumerate(sample):
        x = key(d, x, 140, l, color=BCOL[i], lit=(l == lit)) + 18
    display(d, W / 2, 330, DEMO[step][1], w=360)
    # press history underneath
    hist = ["0"] + [f"[{DEMO[k][0]}] {DEMO[k][1]}" for k in range(1, step + 1)]
    text(d, (W / 2, 450), "  ->  ".join(hist), 32, FG, mono=True, anchor="mm")
    text(d, (W / 2, 520), f"{step} press{'es' if step != 1 else ''}", 28, DIM, anchor="mm")


def layered(d, box, layers, parent, labels, p, size=28, show=None):
    """Draw BFS layers as columns of value boxes, revealed column by column with p."""
    x0, y0, x1, y1 = box
    n = len(layers)
    colw = (x1 - x0) / n
    pos = {}
    for dpt, layer in enumerate(layers):
        cnt = len(layer)
        hgt = min(size + 14, (y1 - y0) / max(cnt, 1))
        for i, v in enumerate(layer):
            pos[v] = (x0 + colw * (dpt + 0.5), y0 + (y1 - y0) / 2 + (i - (cnt - 1) / 2) * hgt, hgt)
    for dpt, layer in enumerate(layers):
        a = ease(seg(p, dpt * 0.22, dpt * 0.22 + 0.2)) if show is None else show
        cx = x0 + colw * (dpt + 0.5)
        text(d, (cx, y0 - 30), "start" if dpt == 0 else f"{dpt} press{'es' if dpt > 1 else ''}", 22,
             fade(DIM, a), anchor="mm")
        for v in layer:
            x, y, hgt = pos[v]
            if dpt > 0:
                pv, bi = parent[v]
                px, py, _ = pos[pv]
                d.line((px + 41, py, x - 41, y), fill=fade(BCOL[bi % len(BCOL)], a * 0.55), width=2)
    for dpt, layer in enumerate(layers):
        a = ease(seg(p, dpt * 0.22, dpt * 0.22 + 0.2)) if show is None else show
        fs = int(min(size, pos[layer[0]][2] * 0.7)) if layer else size
        for v in layer:
            x, y, hgt = pos[v]
            bw = max(80, text_width(v, fs, True) + 16)
            d.rounded_rectangle((x - bw / 2, y - hgt / 2 + 2, x + bw / 2, y + hgt / 2 - 2), radius=5,
                                fill=fade(PANEL, a), outline=fade(GREEN, a), width=1)
            text(d, (x, y), v, fs, fade(FG, a), mono=True, anchor="mm")


def bfs_scene(img, d, p):
    header(d, DAY, TITLE)
    layered(d, (60, 140, 1000, 680), s_layers, s_parent, sample, seg(p, 0, 0.85))
    a = ease(seg(p, 0.8, 0.95))
    text(d, (1130, 300), "distinct", 26, fade(DIM, a), anchor="mm")
    text(d, (1130, 345), sum(map(len, s_layers)), 48, fade(FG, a), mono=True, bold=True, anchor="mm")
    text(d, (1130, 430), "sum", 26, fade(DIM, a), anchor="mm")
    text(d, (1130, 480), s_answer, 56, fade(GOLD, a), mono=True, bold=True, anchor="mm")


CODE = [
    "var seen = new HashSet<long> { 0 };",
    "var frontier = new List<long> { 0 };",
    "for (int round = 0; round < 3; round++)",
    "{",
    "    var next = new List<long>();",
    "    foreach (var value in frontier)",
    "        foreach (var press in buttons)     // Func<long, long>",
    "        {",
    "            long result = press(value);",
    "            if (seen.Add(result))            // new value?",
    "                next.Add(result);",
    "        }",
    "    frontier = next;",
    "}",
    "seen.Sum();",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "Breadth-first search in C#", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 140), CODE, size=22, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "Real input", 26, DIM)
    x = 80
    for i, l in enumerate(problem):
        x = key(d, x, 125, l, color=BCOL[i % len(BCOL)], size=24) + 12
    counts = [len(l) for l in p_layers]
    items = [("start" if i == 0 else f"{i} press" + ("es" if i > 1 else ""), c) for i, c in enumerate(counts)]
    text(d, (80, 225), "New values found in each round", 24, DIM)
    bar_chart(d, (80, 260, 1150, 560), items, p=seg(p, 0.1, 0.6), colors=[GREEN] * len(items))
    if p > 0.6:
        a = ease(seg(p, 0.6, 0.8))
        text(d, (W / 2, 620), f"{sum(counts)} distinct values, largest {max(max(l) for l in p_layers)}", 30,
             fade(FG, a), anchor="mm")


# ---------------------------------------------------------------- part 2
def bfs_capped(labels, limit=9999):
    """Unlimited presses; presses that would exceed `limit` do nothing. Returns {value: depth}."""
    fs = [make(l) for l in labels]
    depth, frontier, d = {0: 0}, [0], 0
    while frontier:
        d += 1
        nxt = []
        for v in frontier:
            for f in fs:
                r = f(v)
                if r <= limit and r not in depth:
                    depth[r] = d; nxt.append(r)
        frontier = nxt
    return depth


p2_depth = bfs_capped(problem)
answer2 = sum(p2_depth)
s2_answer = sum(bfs_capped(sample))
max_d = max(p2_depth.values())
p2_order = sorted(p2_depth, key=lambda v: (p2_depth[v], v))


def depth_color(dd):
    t = dd / max_d
    return mix(mix(GREEN, GOLD, min(1, t * 2)), RED, max(0, t * 2 - 1))


def part2_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "Part 2: any number of presses, but at most 4 digits", 28, GOLD)
    cs, gx, gy = 5, 110, 150
    d.rectangle((gx - 1, gy - 1, gx + 100 * cs, gy + 100 * cs), fill=PANEL)
    k = int(ease(seg(p, 0.1, 0.8)) * len(p2_order))
    for v in p2_order[:k]:
        r, c = divmod(v, 100)
        d.rectangle((gx + c * cs, gy + r * cs, gx + c * cs + cs - 1, gy + r * cs + cs - 1),
                    fill=depth_color(p2_depth[v]))
    text(d, (gx - 8, gy), "0", 18, DIM, mono=True, anchor="ra")
    text(d, (gx - 8, gy + 100 * cs), "9999", 18, DIM, mono=True, anchor="rb")
    text(d, (gx, gy + 100 * cs + 12), "every screen value 0 to 9999, coloured by presses needed", 20, DIM)
    # rounds legend on the right
    cur = max([p2_depth[v] for v in p2_order[:k]], default=0)
    x = 680
    text(d, (x, 160), "new values per round", 24, DIM)
    counts = [sum(1 for v in p2_depth.values() if v == dd) for dd in range(max_d + 1)]
    mx = max(counts)
    for dd, c in enumerate(counts):
        y = 200 + dd * 30
        shown = sum(1 for v in p2_order[:k] if p2_depth[v] == dd)
        text(d, (x + 30, y + 10), dd, 18, FG, mono=True, anchor="rm")
        if shown:
            d.rounded_rectangle((x + 45, y + 2, x + 45 + max(8, 380 * shown / mx), y + 20), radius=3,
                                fill=depth_color(dd))
            text(d, (x + 55 + max(8, 380 * shown / mx), y + 10), shown, 18, FG, mono=True, anchor="lm")
    if p > 0.8:
        a = ease(seg(p, 0.8, 0.95))
        text(d, (x, 200 + (max_d + 1) * 30 + 20), f"{len(p2_depth):,} of 10,000 values reachable", 26,
             fade(GREEN, a))


def two_answers(img, d, p):
    a = ease(seg(p, 0, 0.3))
    for k, (label, value) in enumerate([("Part 1", answer), ("Part 2", answer2)]):
        cx = W / 2 + (k - 0.5) * 560
        text(d, (cx, H / 2 - 70), label, 40, fade(FG, a), anchor="mm")
        text(d, (cx, H / 2 + 10), value, 80, fade(GOLD, ease(seg(p, 0.15 + k * 0.15, 0.45 + k * 0.15))),
             bold=True, mono=True, anchor="mm")
    text(d, (W / 2, H / 2 + 110), "3 presses, then as many as you like (up to 9999)", 28,
         fade(DIM, ease(seg(p, 0.4, 0.7))), anchor="mm")


scenes = [
    Scene("Day five of Advent of Code twenty twenty six: Rhythmic Factory. The elves can't work out their fancy "
          "microwave, so we're going to find every number it can show.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("The screen starts at zero, and the buttons are strange. They can append digits, multiply, divide and "
          "round down, swap one digit for another, rewrite the number in octal, or backspace. "
          "We want the sum of every distinct number reachable in at most three presses.",
          rules_scene, pad=0.8),
    Scene("With the example buttons, pressing nine, then times nine, then replace one with nine, "
          "takes the screen from zero to nine, to eighty one, to eighty nine.",
          demo_scene, pad=0.8),
    Scene("So search breadth first. Press every button on zero, then every button on each new value, and once more. "
          "A set throws away repeats. The example reaches 22 distinct values, which add up to 4268.",
          bfs_scene, pad=1.0),
    Scene("In C#, each button becomes a function from long to long. Three rounds of pressing every button on the "
          "frontier, and the hash set's Add method tells us whether a value is new.",
          code_scene),
    Scene(f"The real microwave has {len(problem)} buttons. The search finds {len(p_layers[1])}, then "
          f"{len(p_layers[2])}, then {len(p_layers[3])} new values, so the numbers stay tiny and it runs instantly.",
          real_scene),
    Scene("For part two, there's no limit on presses, but the screen has only four digits, and a press that would "
          "go past 9999 does nothing. So there are at most ten thousand values, and the same search simply runs "
          f"until nothing new appears. The real input reaches {len(p2_depth)} of them, after {max_d} rounds.",
          part2_scene, pad=1.0),
    Scene(f"Part one is {answer:,}, and part two is {answer2:,}. That's day five!", two_answers),
]

if __name__ == "__main__":
    out = ROOT / "Day05/video/Day05.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            for q in (0.35, 0.9):
                snapshot(s, q, out.parent / "build" / f"snap{i}_{int(q * 100)}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
