"""Day 6 explainer video. Run from repo root: python Day06/video/make_video.py [--preview | --snap]"""
import math
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403

DAY, TITLE = 6, "Obscured Airfield"


# ---------------------------------------------------------------- solve (same idea as Program.cs)
def solve(path):
    lines = [l for l in read_input(path) if l]
    adj = {}
    for l in lines:
        a, rest = l.split("-")
        for b in rest.split(","):
            adj.setdefault(int(a), set()).add(int(b))
            adj.setdefault(int(b), set()).add(int(a))
    n = round(len(adj) ** 0.5)

    def bfs(s):
        dist, q = {s: 0}, deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist

    corners = [k for k, v in adj.items() if len(v) == 2]
    a = corners[0]
    fa = bfs(a)
    b = next(c for c in corners if fa[c] == n - 1)
    fb = bfs(b)
    rc = {i: ((fa[i] + fb[i] - (n - 1)) // 2, (fa[i] - fb[i] + (n - 1)) // 2) for i in adj}
    mid = next(i for i, p in rc.items() if p == (n // 2, n // 2))
    edges = sorted({tuple(sorted((x, y))) for x in adj for y in adj[x]})
    return dict(lines=lines, adj=adj, n=n, corners=corners, a=a, b=b, fa=fa, fb=fb, rc=rc, mid=mid, edges=edges)


def orient(sol, anchors, target):
    """Part 2: affine map P = P1 + M (g - g1) fixed by lights 1, 2, 3 (same maths as Program.cs)."""
    g1, g2, g3 = (sol["rc"][i] for i in (1, 2, 3))
    d11, d21, d12, d22 = g2[0] - g1[0], g2[1] - g1[1], g3[0] - g1[0], g3[1] - g1[1]
    (x1, y1), (x2, y2), (x3, y3) = anchors
    q11, q21, q12, q22 = x2 - x1, y2 - y1, x3 - x1, y3 - y1
    det = d11 * d22 - d12 * d21
    m = [[(q11 * d22 - q12 * d21) // det, (-q11 * d12 + q12 * d11) // det],
         [(q21 * d22 - q22 * d21) // det, (-q21 * d12 + q22 * d11) // det]]
    xy = {i: (x1 + m[0][0] * (r - g1[0]) + m[0][1] * (c - g1[1]), y1 + m[1][0] * (r - g1[0]) + m[1][1] * (c - g1[1]))
          for i, (r, c) in sol["rc"].items()}
    sol.update(M=m, xy=xy, anchors=anchors, target=target, det=m[0][0] * m[1][1] - m[0][1] * m[1][0])


S = solve(ROOT / "Day06/sample.txt")
P = solve(ROOT / "Day06/problem.txt")
orient(S, [(11, 20), (10, 22), (12, 20)], 7)
orient(P, [(47, 30), (29, 59), (56, 35)], 2026)
ANS2 = "{},{}".format(*P["xy"][2026])

# hand-picked "tangled" spots for the 9 example lights (unit square)
TANGLE = {7: (0.15, 0.2), 8: (0.85, 0.75), 6: (0.42, 0.12), 9: (0.05, 0.62), 1: (0.9, 0.3),
          4: (0.45, 0.95), 5: (0.35, 0.5), 2: (0.75, 0.05), 3: (0.6, 0.55)}
rnd = random.Random(6)
PT = {i: (rnd.random(), rnd.random()) for i in P["adj"]}


def layout(sol, tangle, box, m, rc=None):
    """Positions of all lights, morphing from the tangle (m=0) to the grid (m=1)."""
    rc = rc or sol["rc"]
    x0, y0, x1, y1 = box
    n = sol["n"]
    cell = min(x1 - x0, y1 - y0) / n
    gx0 = (x0 + x1) / 2 - cell * n / 2
    gy0 = (y0 + y1) / 2 - cell * n / 2
    out = {}
    for i, (r, c) in rc.items():
        tx, ty = tangle[i]
        tx, ty = x0 + tx * (x1 - x0), y0 + ty * (y1 - y0)
        gx, gy = gx0 + (c + 0.5) * cell, gy0 + (r + 0.5) * cell
        mm = m(i) if callable(m) else m
        out[i] = (lerp(tx, gx, mm), lerp(ty, gy, mm))
    return out, cell


def draw_graph(d, sol, pos, radius, node_color, label=True, edge_color=DIM, width=3):
    for a, b in sol["edges"]:
        d.line((*pos[a], *pos[b]), fill=edge_color, width=width)
    for i, (x, y) in pos.items():
        d.ellipse((x - radius, y - radius, x + radius, y + radius), fill=node_color(i))
        if label:
            text(d, (x, y), i, int(radius * 1.1), BG, mono=True, bold=True, anchor="mm")


EX_BOX = (640, 110, 1180, 640)
# the layout as drawn in the puzzle text
PICTURE = {v: (r, c) for r, row in enumerate([[4, 9, 2], [1, 6, 5], [3, 8, 7]]) for c, v in enumerate(row)}


def puzzle_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 90), "instruction manual", 24, DIM)
    code_block(d, (60, 130), S["lines"], size=32, reveal=seg(p, 0, 0.2), width=300)
    paragraph(d, (60, 470), "Each line: a light, a dash, then the lights it is wired to.", 24, FG, max_w=480)
    m = ease(seg(p, 0.45, 0.75))
    pos, _ = layout(S, TANGLE, EX_BOX, m, PICTURE)
    done = p > 0.8
    draw_graph(d, S, pos, 34, lambda i: GOLD if done and i == S["mid"] else GREEN,
               edge_color=mix(DIM, GREEN, m))
    if done:
        x, y = pos[S["mid"]]
        d.ellipse((x - 46, y - 46, x + 46, y + 46), outline=GOLD, width=4)
        text(d, (910, 680), f"middle light: {S['mid']}", 30, fade(GOLD, seg(p, 0.8, 0.9)), anchor="mm")


def bfs_scene(img, d, p):
    header(d, DAY, TITLE)
    a, b = S["a"], S["b"]
    text(d, (60, 95), "Corners have only 2 wires:", 28, FG)
    text(d, (60, 135), ", ".join(map(str, S["corners"])), 30, GOLD, mono=True)
    y = 200
    if p > 0.12:
        text(d, (60, y), f"BFS from corner A = {a}", 28, fade(GREEN, seg(p, 0.12, 0.2)))
        text(d, (60, y + 40), "distance = row + col", 26, fade(DIM, seg(p, 0.12, 0.2)), mono=True)
    if p > 0.5:
        text(d, (60, y + 110), f"BFS from corner B = {b}", 28, fade(BLUE, seg(p, 0.5, 0.58)))
        text(d, (60, y + 150), "distance = row + (N-1-col)", 26, fade(DIM, seg(p, 0.5, 0.58)), mono=True)
        text(d, (60, y + 190), f"(B is N-1 = {S['n'] - 1} steps from A)", 22, fade(DIM, seg(p, 0.5, 0.58)))
    pos, _ = layout(S, TANGLE, EX_BOX, 0)
    maxd = 2 * (S["n"] - 1)
    ka = maxd * seg(p, 0.15, 0.45)
    kb = maxd * seg(p, 0.55, 0.85)

    def col(i):
        if p > 0.55 and S["fb"][i] <= kb:
            return BLUE
        if S["fa"][i] <= ka:
            return GREEN
        return DIM
    draw_graph(d, S, pos, 34, col)
    for i, (x, y) in pos.items():
        if S["fa"][i] <= ka:
            text(d, (x - 40, y - 46), f"A{S['fa'][i]}", 22, GREEN, mono=True, bold=True, anchor="mm")
        if p > 0.55 and S["fb"][i] <= kb:
            text(d, (x + 40, y - 46), f"B{S['fb'][i]}", 22, BLUE, mono=True, bold=True, anchor="mm")
    for c, lbl, clr in ((a, "A", GREEN), (b, "B", BLUE)):
        if (lbl == "A" and p > 0.12) or (lbl == "B" and p > 0.5):
            x, y = pos[c]
            d.ellipse((x - 44, y - 44, x + 44, y + 44), outline=clr, width=4)


def place_scene(img, d, p):
    header(d, DAY, TITLE)
    n = S["n"]
    text(d, (60, 90), f"row = (A + B - {n - 1}) / 2", 28, GOLD, mono=True)
    text(d, (60, 130), f"col = (A - B + {n - 1}) / 2", 28, GOLD, mono=True)
    order = sorted(S["adj"], key=lambda i: S["rc"][i])
    k = seg(p, 0.1, 0.7) * len(order)
    text(d, (60, 190), "light   A   B   row col", 24, DIM, mono=True)
    for j, i in enumerate(order):
        if j >= k:
            break
        r, c = S["rc"][i]
        text(d, (60, 228 + j * 38), f"{i:>5} {S['fa'][i]:>3} {S['fb'][i]:>3}   {r:>3} {c:>3}", 24,
             GOLD if i == S["mid"] and p > 0.8 else FG, mono=True)
    pos, _ = layout(S, TANGLE, EX_BOX, lambda i: ease(clamp(k - order.index(i))))
    done = p > 0.8
    draw_graph(d, S, pos, 34, lambda i: GOLD if done and i == S["mid"] else GREEN, edge_color=GREEN)
    if done:
        text(d, (910, 680), "Rotated vs. the picture, but the middle is the middle", 24,
             fade(FG, seg(p, 0.8, 0.9)), anchor="mm")


CODE = [
    "var corners = wires.Where(kv => kv.Value.Count == 2)",
    "                   .Select(kv => kv.Key).ToList();",
    "var fromA   = Distances(corners[0]);        // BFS",
    "var cornerB = corners.First(c => fromA[c] == n - 1);",
    "var fromB   = Distances(cornerB);",
    "",
    "foreach (var id in wires.Keys)",
    "{",
    "    int r = (fromA[id] + fromB[id] - (n - 1)) / 2;",
    "    int c = (fromA[id] - fromB[id] + (n - 1)) / 2;",
    "    grid[r, c] = id;",
    "}",
    "grid[n / 2, n / 2]                           // Part 1",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The core of the C# solution", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 140), CODE, size=24, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    n, mid = P["n"], P["mid"]
    text(d, (60, 100), "Real input", 30, GREEN)
    text(d, (60, 150), f"{len(P['lines']):,} lines", 28, FG)
    text(d, (60, 190), f"{len(P['adj']):,} lights", 28, FG)
    text(d, (60, 230), f"{len(P['edges']):,} wires", 28, FG)
    if p > 0.3:
        text(d, (60, 290), f"{n} x {n} grid", 34, fade(GOLD, seg(p, 0.3, 0.4)), bold=True)
    m = ease(seg(p, 0.25, 0.7))
    box = (480, 95, 1210, 685)
    pos, cell = layout(P, PT, box, m)
    for a, b in P["edges"]:
        d.line((*pos[a], *pos[b]), fill=mix((45, 45, 80), (0, 110, 0), m), width=1)
    r = max(1.5, cell * 0.22)
    c0 = (n - 1) / 2
    for i, (x, y) in pos.items():
        rr, cc = P["rc"][i]
        t = 1 - (abs(rr - c0) + abs(cc - c0)) / (n - 1)
        col = mix(DIM, (0, int(90 + 140 * t), int(40 * t)), m)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    if p > 0.75:
        a = ease(seg(p, 0.75, 0.85))
        x, y = pos[mid]
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=fade(GOLD, a))
        d.ellipse((x - 18, y - 18, x + 18, y + 18), outline=fade(GOLD, a), width=3)
        text(d, (60, 350), f"middle: row {n // 2}, col {n // 2}", 28, fade(FG, a))
        text(d, (60, 395), f"light {mid}", 40, fade(GOLD, a), bold=True, mono=True)


def oriented_positions(sol, box, t):
    """Screen positions morphing from the Part 1 grid (t=0) to the true orientation (t=1).
    Rotations turn smoothly; mirror images flip through the middle."""
    x0, y0, x1, y1 = box
    n = sol["n"]
    cell = min(x1 - x0, y1 - y0) / n
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    xs = [v[0] for v in sol["xy"].values()]
    ys = [v[1] for v in sol["xy"].values()]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1
    start = {i: (cx + (c - (n - 1) / 2) * cell, cy + (r - (n - 1) / 2) * cell) for i, (r, c) in sol["rc"].items()}
    end = {i: (cx + (x - mx) / span * (n - 1) * cell, cy + (y - my) / span * (n - 1) * cell)
           for i, (x, y) in sol["xy"].items()}
    t = ease(t)
    # screen is (x=col, y=row), which swaps the axes, so a rotation on screen means det(M) < 0
    if sol["det"] < 0:
        # find the rotation angle from any light away from the centre
        i = next(k for k in start if abs(start[k][0] - cx) + abs(start[k][1] - cy) > 1)
        a0 = math.atan2(start[i][1] - cy, start[i][0] - cx)
        a1 = math.atan2(end[i][1] - cy, end[i][0] - cx)
        phi = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        ca, sa = math.cos(phi * t), math.sin(phi * t)
        out = {k: (cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for k, (x, y) in start.items()}
    else:
        out = {k: (lerp(start[k][0], end[k][0], t), lerp(start[k][1], end[k][1], t)) for k in start}
    return out, cell, (mx, my, span, cx, cy)


def orient_example_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 90), "Part 2: which way round?", 30, GREEN)
    text(d, (60, 140), "Pin three lights to coordinates:", 24, FG)
    for k, (x, y) in enumerate(S["anchors"]):
        text(d, (80, 185 + k * 42), f"light {k + 1}  ->  {x},{y}", 26, BLUE, mono=True)
    t = seg(p, 0.3, 0.65)
    pos, _, (mx, my, span, cx, cy) = oriented_positions(S, EX_BOX, t)
    tgt = S["target"]
    done = p > 0.7
    draw_graph(d, S, pos, 34, lambda i: ORANGE if done and i == tgt else BLUE if i in (1, 2, 3) else GREEN,
               edge_color=GREEN)
    if t >= 1:
        a = seg(p, 0.65, 0.75)
        xs = sorted({v[0] for v in S["xy"].values()})
        ys = sorted({v[1] for v in S["xy"].values()})
        for x in xs:
            sx = pos[next(i for i, v in S["xy"].items() if v[0] == x)][0]
            text(d, (sx, 112), f"x={x}", 20, fade(DIM, a), mono=True, anchor="mm")
        for y in ys:
            sy = pos[next(i for i, v in S["xy"].items() if v[1] == y)][1]
            text(d, (612, sy), f"y={y}", 20, fade(DIM, a), mono=True, anchor="rm")
    if done:
        a = ease(seg(p, 0.7, 0.8))
        x, y = pos[tgt]
        d.ellipse((x - 46, y - 46, x + 46, y + 46), outline=fade(ORANGE, a), width=4)
        tx, ty = S["xy"][tgt]
        text(d, (60, 360), f"Light {tgt} lands at", 28, fade(FG, a))
        text(d, (60, 405), f"{tx},{ty}", 44, fade(ORANGE, a), bold=True, mono=True)
        text(d, (60, 480), f"M = {S['M']}", 24, fade(DIM, a), mono=True)


def orient_real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 100), "Real input", 30, GREEN)
    for k, (x, y) in enumerate(P["anchors"]):
        text(d, (60, 150 + k * 40), f"light {k + 1}  ->  {x},{y}", 24, BLUE, mono=True)
    box = (480, 95, 1210, 685)
    pos, cell, _ = oriented_positions(P, box, seg(p, 0.15, 0.6))
    for a_, b_ in P["edges"]:
        d.line((*pos[a_], *pos[b_]), fill=(0, 90, 0), width=1)
    r = max(1.5, cell * 0.22)
    for i, (x, y) in pos.items():
        d.ellipse((x - r, y - r, x + r, y + r), fill=GREEN)
    for k in (1, 2, 3):
        x, y = pos[k]
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=BLUE)
        text(d, (x + 12, y - 14), str(k), 22, BLUE, bold=True, anchor="lm")
    if p > 0.6:
        a = ease(seg(p, 0.6, 0.72))
        text(d, (60, 290), f"M = {P['M']}", 24, fade(DIM, a), mono=True)
        text(d, (60, 325), "lights are 1 unit apart", 24, fade(DIM, a))
    if p > 0.7:
        a = ease(seg(p, 0.7, 0.8))
        x, y = pos[2026]
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=fade(ORANGE, a))
        d.ellipse((x - 18, y - 18, x + 18, y + 18), outline=fade(ORANGE, a), width=3)
        text(d, (60, 390), "light 2026 lands at", 28, fade(FG, a))
        text(d, (60, 435), ANS2, 44, fade(ORANGE, a), bold=True, mono=True)


def answers_card(d, p, items, note=""):
    a = ease(seg(p, 0, 0.3))
    for k, (label, value) in enumerate(items):
        y = H / 2 - 90 + k * 130
        text(d, (W / 2 - 40, y), label, 40, fade(FG, a), anchor="rm")
        text(d, (W / 2 + 10, y), value, 72, fade(GOLD, ease(seg(p, 0.1 + 0.15 * k, 0.4 + 0.15 * k))),
             bold=True, mono=True, anchor="lm")
    if note:
        text(d, (W / 2, H / 2 + 170), note, 26, fade(DIM, ease(seg(p, 0.4, 0.7))), anchor="mm")
    title_stars(d, p)


def title_stars(d, p):
    import random
    rnd = random.Random(7)
    for _ in range(60):
        x, y = rnd.randrange(W), rnd.randrange(H)
        tw = 0.5 + 0.5 * math.sin(p * 12 + x * 0.05 + y)
        d.point((x, y), fill=fade(GOLD, 0.25 + 0.5 * tw))


scenes = [
    Scene("Day six of Advent of Code twenty twenty six: Obscured Airfield. "
          "The airfield has a brand new grid of lights, but the wiring is all tangled up.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("The manual only tells us which lights are wired to which, in no particular order. "
          "The lights really form a square grid, and we want the one right in the middle. "
          "In the example, nine lights untangle into a three by three grid, and the middle light is 6.",
          puzzle_scene, pad=0.8),
    Scene("The trick is to find the corners first, because they are the only lights with just two wires. "
          "A breadth first search from one corner gives every light its row plus its column. "
          "A second search, from a neighbouring corner, gives the row plus the distance to the far side.",
          bfs_scene, pad=0.8),
    Scene("Two equations, two unknowns. Add and subtract the distances, divide by two, and every light "
          "drops into its exact row and column. The grid may come out rotated, but the middle is still the middle.",
          place_scene, pad=0.8),
    Scene("In C#, that's two breadth first searches and a little arithmetic. Then we just read the cell at "
          "row N over 2, column N over 2.",
          code_scene),
    Scene(f"The real manual describes {len(P['adj']):,} lights, which is a {P['n']} by {P['n']} grid. "
          f"Untangled, the light in the very middle is number {P['mid']}.",
          real_scene, pad=1.0),
    Scene("Part two: the wiring can't tell us which way round the grid goes. Three lights are pinned to "
          "coordinates, so we flip and turn our grid to match. With two difference vectors, a two by two "
          "matrix captures the rotation. In the example, light 7 lands at 12, 22.",
          orient_example_scene, pad=0.8),
    Scene(f"For the real grid, the lights turn out to be one unit apart, and light 2026 ends up at "
          f"{P['xy'][2026][0]}, {P['xy'][2026][1]}.",
          orient_real_scene, pad=0.8),
    Scene(f"So part one is {P['mid']}, and part two is {P['xy'][2026][0]}, {P['xy'][2026][1]}. That's day six!",
          lambda img, d, p: answers_card(d, p, [("Part 1", f"{P['mid']}"), ("Part 2", ANS2)],
                                         f"{P['n']} x {P['n']} grid of lights")),
]

if __name__ == "__main__":
    out = ROOT / "Day06/video/Day06.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            for q in (0.5, 0.95):
                snapshot(s, q, out.parent / "build" / f"snap{i}_{int(q * 100)}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
