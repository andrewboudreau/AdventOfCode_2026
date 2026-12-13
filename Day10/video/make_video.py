"""Day 10 explainer video. Run from repo root: python Day10/video/make_video.py [--snap|--preview]"""
import itertools
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403
from aocvideo import _stars  # noqa: E402

DAY, TITLE = 10, "Icy Expanse"

WALL = (42, 58, 102)
FLOOR = (21, 21, 46)


def regions_of(path):
    return [b.split("\n") for b in Path(path).read_text().strip().split("\n\n")]


def solve(region):
    """Per robot: BFS distances, nearest shelter, shortest path. (Every robot in the inputs has its own
    walled compartment with one shelter, so the nearest shelter is also the optimal assignment.)"""
    h, w = len(region), len(region[0])
    robots = [(r, c) for r in range(h) for c in range(w) if region[r][c] == "@"]
    out = []
    for start in robots:
        dist = {start: 0}
        q = deque([start])
        while q:
            r, c = q.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                n = (r + dr, c + dc)
                if 0 <= n[0] < h and 0 <= n[1] < w and region[n[0]][n[1]] != "#" and n not in dist:
                    dist[n] = dist[(r, c)] + 1
                    q.append(n)
        shelter = min((p for p in dist if region[p[0]][p[1]] == "S"), key=dist.get)
        path, cur = [shelter], shelter
        while dist[cur]:
            r, c = cur
            cur = next(n for n in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if dist.get(n) == dist[cur] - 1)
            path.append(cur)
        out.append({"start": start, "dist": dist, "d": dist[shelter], "path": path[::-1], "shelter": shelter})
    return out


sample = regions_of(ROOT / "Day10/sample.txt")
problem = regions_of(ROOT / "Day10/problem.txt")
sample_plans = [solve(r) for r in sample]
problem_plans = [solve(r) for r in problem]
sample_totals = [sum(p["d"] for p in pl) for pl in sample_plans]
problem_totals = [sum(p["d"] for p in pl) for pl in problem_plans]


def product(xs):
    out = 1
    for x in xs:
        out *= x
    return out


answer = product(problem_totals)

# ---------------------------------------------------------------- Part 2: broadcast mode
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ARROW = "UDLR"


def broadcast(region):
    """Shortest broadcast word: BFS over joint robot states, pruned by exact pair lower bounds.
    Returns (letters, steps) with steps[k] = robot grid positions after k instructions."""
    robots = [(r, c) for r, row in enumerate(region) for c, ch in enumerate(row) if ch == "@"]
    autos = []
    for st in robots:
        tiles, idx = [st], {st: 0}
        for q in tiles:
            for dr, dc in DIRS:
                n = (q[0] + dr, q[1] + dc)
                if region[n[0]][n[1]] != "#" and n not in idx:
                    idx[n] = len(tiles)
                    tiles.append(n)
        nxt = [[idx.get((q[0] + dr, q[1] + dc), i) for dr, dc in DIRS] for i, q in enumerate(tiles)]
        acc = {i for i, q in enumerate(tiles) if region[q[0]][q[1]] == "S"}
        autos.append((tiles, nxt, acc))

    def pair_table(a, b):
        rev = {}
        for i in range(len(a[0])):
            for j in range(len(b[0])):
                for d in range(4):
                    rev.setdefault((a[1][i][d], b[1][j][d]), []).append((i, j))
        dist = {(i, j): 0 for i in a[2] for j in b[2]}
        q = deque(dist)
        while q:
            s_ = q.popleft()
            for pr in rev.get(s_, ()):
                if pr not in dist:
                    dist[pr] = dist[s_] + 1
                    q.append(pr)
        return dist

    n = len(autos)
    pairs = [(a, b, pair_table(autos[a], autos[b])) for a, b in itertools.combinations(range(n), 2)]

    def bound(st):
        return max((t.get((st[a], st[b]), 10 ** 9) for a, b, t in pairs), default=0)

    start = tuple(0 for _ in autos)
    limit = bound(start)
    while True:
        parent, layer, depth, goal = {start: None}, [start], 0, None
        while layer and goal is None:
            nl = []
            for st in layer:
                if all(x in a[2] for a, x in zip(autos, st)):
                    goal = st
                    break
                for d in range(4):
                    m = tuple(a[1][x][d] for a, x in zip(autos, st))
                    if m not in parent and depth + 1 + bound(m) <= limit:
                        parent[m] = (st, d)
                        nl.append(m)
            layer, depth = nl, depth + 1
        if goal is not None:
            break
        limit += 1
    word, st = [], goal
    while parent[st]:
        st, d = parent[st]
        word.append(d)
    word.reverse()
    steps, cur = [[a[0][0] for a in autos]], start
    for d in word:
        cur = tuple(a[1][x][d] for a, x in zip(autos, cur))
        steps.append([a[0][x] for a, x in zip(autos, cur)])
    return "".join(ARROW[d] for d in word), steps


bc_example = broadcast(sample[0])
sample_totals2 = [len(broadcast(r)[0]) for r in sample]
problem_totals2 = [len(broadcast(r)[0]) for r in problem]
answer2 = product(problem_totals2)


def draw_region(d, origin, region, cell, plans=None, flood=-1, paths=0.0, walk=0.0, gap=None):
    """flood = BFS layer shown (-1 none); paths 0..1 reveal of gold paths; walk 0..1 robots along paths."""
    ox, oy = origin
    gap = (1 if cell >= 8 else 0) if gap is None else gap
    for r, row in enumerate(region):
        for c, ch in enumerate(row):
            x, y = ox + c * cell, oy + r * cell
            d.rectangle((x, y, x + cell - 1 - gap, y + cell - 1 - gap), fill=WALL if ch == "#" else FLOOR)
    plans = plans or []
    if flood >= 0:
        for pl in plans:
            for (r, c), k in pl["dist"].items():
                if k <= min(flood, pl["d"]):
                    front = k == min(flood, pl["d"]) and flood <= pl["d"]
                    col = (170, 255, 170) if front else mix(FLOOR, GREEN, max(0.3, 0.8 - (flood - k) * 0.05))
                    x, y = ox + c * cell, oy + r * cell
                    d.rectangle((x, y, x + cell - 1 - gap, y + cell - 1 - gap), fill=col)

    def centre(p):
        return ox + p[1] * cell + (cell - gap) / 2, oy + p[0] * cell + (cell - gap) / 2

    if paths > 0:
        for pl in plans:
            n = int(round(paths * pl["d"]))
            pts = [centre(p) for p in pl["path"][: n + 1]]
            if len(pts) > 1:
                d.line(pts, fill=GOLD, width=max(2, int(cell * 0.3)), joint="curve")
    for r, row in enumerate(region):
        for c, ch in enumerate(row):
            if ch == "S":
                x, y = ox + c * cell, oy + r * cell
                m = max(1, int(cell * 0.12))
                d.rectangle((x + m, y + m, x + cell - 1 - gap - m, y + cell - 1 - gap - m), outline=GOLD,
                            width=max(1, int(cell * 0.12)))
    rad = max(2, cell * 0.36)
    robots = [pl["path"][min(pl["d"], int(walk * pl["d"]))] for pl in plans] if plans else \
        [(r, c) for r, row in enumerate(region) for c, ch in enumerate(row) if ch == "@"]
    for i, p in enumerate(robots):
        x, y = centre(p)
        home = plans and walk >= 1
        d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=GREEN if home else (255, 255, 255))


# ---------------------------------------------------------------- scenes
def puzzle_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "Example region 1", 28, GREEN)
    reg = sample[0]
    cell = 52
    ox = (W - cell * len(reg[0])) // 2
    draw_region(d, (ox, 150), reg, cell)
    y = 150 + cell * len(reg) + 30
    a = ease(seg(p, 0.2, 0.5))
    # legend
    lx = 200
    d.rectangle((lx, y + 4, lx + 28, y + 32), fill=WALL)
    text(d, (lx + 40, y + 18), "crystal (wall)", 26, fade(FG, a), anchor="lm")
    d.ellipse((lx + 290, y + 4, lx + 318, y + 32), fill=fade((255, 255, 255), a))
    text(d, (lx + 330, y + 18), "robot", 26, fade(FG, a), anchor="lm")
    d.rectangle((lx + 470, y + 4, lx + 498, y + 32), outline=fade(GOLD, a), width=4)
    text(d, (lx + 510, y + 18), "shelter", 26, fade(FG, a), anchor="lm")
    text(d, (W / 2, y + 80), "Fewest single steps to get every robot into its own shelter?", 30,
         fade(GOLD, ease(seg(p, 0.5, 0.8))), anchor="mm")


def bfs_scene(img, d, p):
    header(d, DAY, TITLE)
    reg, plans = sample[0], sample_plans[0]
    cell = 52
    ox = (W - cell * len(reg[0])) // 2
    maxd = max(pl["d"] for pl in plans)
    if p < 0.5:
        stage, flood = "Breadth-first search: flood outward one step at a time", int(seg(p, 0.03, 0.45) * (maxd + 1))
        flood = min(flood, maxd)
    else:
        stage, flood = "Trace the shortest path back, then walk it", maxd
    text(d, (80, 90), stage, 28, GREEN)
    draw_region(d, (ox, 150), reg, cell, plans, flood=flood if p < 0.62 else -1,
                paths=ease(seg(p, 0.5, 0.62)), walk=ease(seg(p, 0.64, 0.85)))
    y = 150 + cell * len(reg) + 40
    if p < 0.5:
        text(d, (W / 2, y + 10), f"distance {flood}", 34, GOLD, mono=True, anchor="mm")
    else:
        ds = [pl["d"] for pl in sorted(plans, key=lambda q: q["start"][1])]
        a = ease(seg(p, 0.55, 0.7))
        text(d, (W / 2, y + 10), " + ".join(map(str, ds)) + " =", 40, fade(FG, a), mono=True, anchor="mm")
        text(d, (W / 2, y + 75), f"{sum(ds)} moves", 52, fade(GOLD, ease(seg(p, 0.8, 0.92))), mono=True,
             bold=True, anchor="mm")


def example_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "All three example regions", 28, GREEN)
    cell, y = 18, 140
    for i, (reg, plans) in enumerate(zip(sample, sample_plans)):
        a = seg(p, 0.08 + i * 0.18, 0.28 + i * 0.18)
        draw_region(d, (90, y), reg, cell, plans, paths=ease(a), walk=ease(a))
        mid = y + cell * len(reg) / 2
        if a > 0:
            text(d, (620, mid), f"{len(plans)} robots", 28, fade(FG, a), anchor="lm")
            text(d, (800, mid), f"{sample_totals[i]} moves", 36, fade(GOLD, a), mono=True, bold=True, anchor="lm")
        y += cell * len(reg) + 28
    a = ease(seg(p, 0.7, 0.9))
    s = " x ".join(map(str, sample_totals))
    text(d, (W / 2, 668), f"{s} = {product(sample_totals)}", 44, fade(GOLD, a), mono=True, bold=True, anchor="mm")


CODE = [
    "foreach (var region in ReadRecords().Select(r => new Region(r)))",
    "    part1 *= region.MinTotalMoves();",
    "",
    "// MinTotalMoves:",
    "var cost = Robots.Select(robot => {",
    "    var dist = Distances(robot);          // BFS from the robot",
    "    return Shelters.Select(s => dist[s]); // steps to each shelter",
    "});",
    "// cheapest robot -> distinct shelter pairing",
    "best[mask | 1 << j] = Min(best[mask | 1 << j], best[mask] + cost[i][j]);",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The C# solution", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (60, 145), CODE, size=22, reveal=seg(p, 0, 0.25), highlight=hl, width=1160)
    paragraph(d, (80, 520), "Robots are interchangeable: if one blocks another, it can just take over the "
              "blocked robot's job, so traffic jams never cost extra moves.", 26, DIM, max_w=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 90), f"Real input: {len(problem)} regions", 28, GREEN)
    # table of regions on the left
    for i, (reg, plans) in enumerate(zip(problem, problem_plans)):
        a = seg(p, 0.05 + i * 0.1, 0.15 + i * 0.1)
        y = 175 + i * 62
        text(d, (60, y), f"#{i + 1}", 28, fade(DIM, a), mono=True, anchor="lm")
        text(d, (120, y), f"{len(reg[0])}x{len(reg)}, {len(plans)} robots", 26, fade(FG, a), anchor="lm")
        text(d, (470, y), f"{problem_totals[i]}", 30, fade(GOLD, a), mono=True, bold=True, anchor="rm")
    # biggest region on the right with its paths
    big = max(range(len(problem)), key=lambda i: len(problem[i]) * len(problem[i][0]))
    reg = problem[big]
    cell = min(700 // len(reg[0]), 540 // len(reg))
    ox = 530 + (720 - cell * len(reg[0])) // 2
    a = ease(seg(p, 0.45, 0.85))
    draw_region(d, (ox, 110), reg, cell, problem_plans[big], paths=a, walk=a, gap=0)
    text(d, (ox + cell * len(reg[0]) / 2, 110 + cell * len(reg) + 22),
         f"region {big + 1}: {problem_totals[big]} moves", 24, DIM, anchor="mm")
    a = ease(seg(p, 0.8, 0.95))
    text(d, (60, 500), " x ".join(map(str, problem_totals[:3])) + " x", 28, fade(FG, a), mono=True)
    text(d, (60, 540), " x ".join(map(str, problem_totals[3:])) + " =", 28, fade(FG, a), mono=True)
    text(d, (60, 590), f"{answer:,}", 40, fade(GOLD, a), mono=True, bold=True)


def broadcast_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "Part 2: broadcast mode, every robot gets the same instruction", 28, GREEN)
    reg = sample[0]
    word, steps = bc_example
    cell = 46
    ox, oy = (W - cell * len(reg[0])) // 2, 140
    k = min(len(word), int(seg(p, 0.08, 0.88) * (len(word) + 1)))
    draw_region(d, (ox, oy), reg, cell)
    # erase starting robots, then draw trails and current robots
    for r, row in enumerate(reg):
        for c, ch in enumerate(row):
            if ch == "@":
                d.rectangle((ox + c * cell, oy + r * cell, ox + c * cell + cell - 2, oy + r * cell + cell - 2), fill=FLOOR)

    def centre(q):
        return ox + q[1] * cell + (cell - 1) / 2, oy + q[0] * cell + (cell - 1) / 2

    for i in range(len(steps[0])):
        pts = [centre(steps[s][i]) for s in range(k + 1)]
        if len(pts) > 1:
            d.line(pts, fill=mix(FLOOR, GREEN, 0.6), width=8, joint="curve")
    rad = cell * 0.34
    for q in steps[k]:
        x, y = centre(q)
        home = reg[q[0]][q[1]] == "S"
        d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(120, 255, 120) if home else (255, 255, 255))
    # the instruction word, current letter highlighted
    y = oy + cell * len(reg) + 40
    size = 34
    total_w = text_width(word, size, mono=True)
    x = (W - total_w) / 2
    cw = total_w / len(word)
    for i, ch in enumerate(word):
        col = GREEN if i < k else DIM
        if i == k - 1:
            d.rectangle((x + i * cw - 2, y - 4, x + (i + 1) * cw + 2, y + size + 6), fill=(60, 60, 30))
            col = GOLD
        text(d, (x + i * cw, y), ch, size, col, mono=True)
    text(d, (W / 2, y + 85), f"{k} / {len(word)} instructions", 30, GOLD if k == len(word) else FG, anchor="mm")


def search_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 90), "Search all robots at once", 30, GREEN)
    lines = [
        ("state", "where every robot is, all together"),
        ("BFS", "one broadcast per step, until all are home"),
        ("prune", "skip states that can't finish in time, using"),
        ("", "exact answers for every PAIR of robots"),
    ]
    for i, (a, b) in enumerate(lines):
        al = ease(seg(p, 0.03 + i * 0.1, 0.15 + i * 0.1))
        y = 160 + i * 52
        text(d, (60, y), a, 28, fade(GOLD, al), mono=True, anchor="lm")
        text(d, (190, y), b, 28, fade(FG, al), anchor="lm")
    y0 = 400
    text(d, (60, y0), "region", 24, DIM)
    text(d, (260, y0), "part 1", 24, DIM, anchor="ra")
    text(d, (420, y0), "part 2", 24, DIM, anchor="ra")
    for i, (a, b) in enumerate(zip(problem_totals, problem_totals2)):
        al = ease(seg(p, 0.45 + i * 0.07, 0.55 + i * 0.07))
        y = y0 + 40 + i * 38
        text(d, (60, y), f"#{i + 1}", 26, fade(DIM, al), mono=True)
        text(d, (260, y), f"{a}", 26, fade(FG, al), mono=True, anchor="ra")
        text(d, (420, y), f"{b}", 26, fade(GOLD, al), mono=True, bold=True, anchor="ra")
    al = ease(seg(p, 0.85, 0.97))
    text(d, (560, y0 + 120), " x ".join(map(str, problem_totals2)) + " =", 30, fade(FG, al), mono=True)
    text(d, (560, y0 + 170), f"{answer2:,}", 44, fade(GOLD, al), mono=True, bold=True)


def final_card(img, d, p):
    a = ease(seg(p, 0, 0.3))
    for i, (label, val, note) in enumerate((("Part 1", answer, "sum of each robot's walk"),
                                             ("Part 2", answer2, "broadcast mode"))):
        x = W / 2 + (i * 2 - 1) * 300
        al = ease(seg(p, 0.1 + i * 0.2, 0.4 + i * 0.2))
        text(d, (x, H / 2 - 70), label, 40, fade(FG, a), anchor="mm")
        text(d, (x, H / 2 + 5), f"{val}", 58, fade(GOLD, al), bold=True, mono=True, anchor="mm")
        text(d, (x, H / 2 + 75), note, 26, fade(DIM, al), anchor="mm")
    _stars(d, p)


scenes = [
    Scene("Day ten of Advent of Code twenty twenty six: Icy Expanse. Robots on a frozen lake need to hide in "
          "shelters, as quickly as possible.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("Each region is a little maze: blue walls, white robots, and gold shelters. One instruction moves one "
          "robot one step. What's the fewest instructions that get every robot into its own shelter?",
          puzzle_scene),
    Scene("Breadth first search finds the shortest walk. Starting at a robot, flood outward one step at a time, "
          "until the wave reaches a shelter. Then trace the path back and walk it. In the first example that's "
          "eight, eight and twelve steps, for twenty eight moves in total.",
          bfs_scene, pad=0.8),
    Scene("Doing the same for every region of the example gives twenty eight, thirty six and forty eight. "
          "Multiply them together, and you get forty eight thousand, three hundred eighty four.",
          example_scene),
    Scene("In C sharp, a breadth first search from every robot gives its distance to every shelter, and then we "
          "pick the cheapest pairing of robots and shelters.",
          code_scene),
    Scene(f"The real input has {len(problem)} regions, the biggest a ninety seven by forty nine maze. "
          f"Multiply the five minimums, and part one is {answer:,}.",
          real_scene, pad=0.8),
    Scene("In part two, every instruction goes to all robots at once, and a robot that would hit a wall just "
          "stays put. Robots can wait in a shelter, but they leave it if they can move. In the first example, "
          f"{len(bc_example[0])} broadcasts is the minimum.",
          broadcast_scene, pad=0.8),
    Scene("Now the state is every robot's position together, and we breadth first search over that. With twelve "
          "robots that's far too many states, so we prune with a lower bound: the exact answer for each pair of "
          "robots on its own. Then the search only takes a fraction of a second.",
          search_scene, pad=0.8),
    Scene(f"Part two is {answer2:,}. That's day ten!", final_card),
]

if __name__ == "__main__":
    out = ROOT / "Day10/video/Day10.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            for q in (0.3, 0.9):
                snapshot(s, q, out.parent / "build" / f"snap{i}_{int(q * 10)}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
