"""Day 12 explainer video. Run from repo root: python Day12/video/make_video.py [--snap | --preview]"""
import heapq
import sys
from collections import deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403

DAY, TITLE = 12, "Unfathomable Workshop"
EXPANSIONS, START = 8, "T"
INF = float("inf")
DR = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # doors: 0 N, 1 E, 2 S, 3 W


# ---------------------------------------------------------------- solver (same idea as Program.cs)
def parse(path):
    lines = [l for l in read_input(path) if l.strip()]
    n = len(lines[1])
    rooms = {}
    for i in range(0, len(lines), 1 + 2 * n):
        rooms[lines[i].split('"')[1]] = (lines[i + 1:i + 1 + n], lines[i + 1 + n:i + 1 + 2 * n])
    return n, rooms


def maze_table(m):
    s, h = len(m), len(m) // 2
    doors = [(0, h), (h, s - 1), (s - 1, h), (h, 0)]
    out = []
    for d0 in doors:
        dist, q = {d0: 0}, deque([d0])
        while q:
            r, c = q.popleft()
            for dr, dc in DR:
                rr, cc = r + dr, c + dc
                if 0 <= rr < s and 0 <= cc < s and m[rr][cc] == "." and (rr, cc) not in dist:
                    dist[(rr, cc)] = dist[(r, c)] + 1
                    q.append((rr, cc))
        out.append([dist.get(d, INF) for d in doors])
    return out


def dijkstra(plan, tables, sources):
    n = len(plan)
    dist, pred = {s: 0 for s in sources}, {}
    pq = [(0, s) for s in sources]
    heapq.heapify(pq)
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, INF):
            continue
        r, c, a = u
        t = tables[plan[r][c]]
        nxt = [((r, c, b), t[a][b]) for b in range(4)]
        rr, cc = r + DR[a][0], c + DR[a][1]
        if 0 <= rr < n and 0 <= cc < n:
            nxt.append(((rr, cc, (a + 2) % 4), 1))
        for v, w in nxt:
            if d + w < dist.get(v, INF):
                dist[v], pred[v] = d + w, u
                heapq.heappush(pq, (d + w, v))
    return dist, pred


def solve(n, rooms):
    plan = rooms[START][0]
    tables = {k: maze_table(v[1]) for k, v in rooms.items()}
    levels, all_tables = [], []
    for k in range(EXPANSIONS + 1):
        dist, pred = dijkstra(plan, tables, [(i, 0, 3) for i in range(n)])
        end = min(((i, n - 1, 1) for i in range(n)), key=lambda v: dist.get(v, INF))
        path = [end]
        while path[-1] in pred:
            path.append(pred[path[-1]])
        levels.append(dist[end])
        all_tables.append((tables, path[::-1]))
        mids = lambda s: [(0, n // 2, 0), (n // 2, n - 1, 1), (n - 1, n // 2, 2), (n // 2, 0, 3)][s]
        nt = {}
        for name, (p, _) in rooms.items():
            nt[name] = []
            for a in range(4):
                dd, _ = dijkstra(p, tables, [mids(a)])
                nt[name].append([dd.get(mids(b), INF) for b in range(4)])
        tables = nt
    return levels, all_tables


def names_grid(n, rooms, exp):
    g = rooms[START][0]
    for _ in range(exp):
        g = ["".join(rooms[ch][0][i] for ch in row) for row in g for i in range(n)]
    return g


def cell_map(n, rooms, names):
    return ["".join(rooms[names[r // n][c // n]][1][r % n][c % n] for c in range(len(names) * n))
            for r in range(len(names) * n)]


def bfs_path(cells):
    M = len(cells)
    dist, par = {}, {}
    q = deque()
    for r in range(M):
        if cells[r][0] == ".":
            dist[(r, 0)] = 0
            q.append((r, 0))
    while q:
        u = q.popleft()
        if u[1] == M - 1:
            path = [u]
            while path[-1] in par:
                path.append(par[path[-1]])
            return path[::-1]
        for dr, dc in DR:
            v = (u[0] + dr, u[1] + dc)
            if 0 <= v[0] < M and 0 <= v[1] < M and cells[v[0]][v[1]] == "." and v not in dist:
                dist[v], par[v] = dist[u] + 1, u
                q.append(v)


sn, srooms = parse(ROOT / "Day12/sample.txt")
pn, prooms = parse(ROOT / "Day12/problem.txt")
s_levels, s_tables = solve(sn, srooms)
p_levels, p_tables = solve(pn, prooms)
s_cells0 = cell_map(sn, srooms, names_grid(sn, srooms, 0))
s_path0 = bfs_path(s_cells0)
s_names1 = names_grid(sn, srooms, 1)
s_cells1 = cell_map(sn, srooms, s_names1)
s_path1 = bfs_path(s_cells1)
p_cells0 = cell_map(pn, prooms, names_grid(pn, prooms, 0))
p_path0 = bfs_path(p_cells0)
answer = p_levels[-1]
assert s_levels[0] == 40 and s_levels[-1] == 19472200 and len(s_path0) - 1 == 40


# ---------------------------------------------------------------- drawing helpers
WALL, FLOOR = (22, 22, 46), (60, 60, 100)


def map_image(cells, path, k, px):
    """Render a cell map to a PIL image (px pixels per cell); first k path cells in gold."""
    M = len(cells)
    im = Image.new("RGB", (M, M), WALL)
    pix = im.load()
    for r in range(M):
        row = cells[r]
        for c in range(M):
            if row[c] == ".":
                pix[c, r] = FLOOR
    for (r, c) in path[:k]:
        pix[c, r] = GOLD
    return im.resize((int(M * px), int(M * px)), Image.NEAREST)


def room_lines(d, origin, size, n_rooms, color=(90, 90, 150)):
    x, y = origin
    for i in range(n_rooms + 1):
        t = size * i / n_rooms
        d.line((x + t, y, x + t, y + size), fill=color, width=1)
        d.line((x, y + t, x + size, y + t), fill=color, width=1)


def door_pt(x, y, B, a):
    ins = max(2, B * 0.08)
    return [(x + B / 2, y + ins), (x + B - ins, y + B / 2), (x + B / 2, y + B - ins), (x + ins, y + B / 2)][a]


def curve(x, y, B, a, b, steps=12):
    (ax, ay), (bx, by) = door_pt(x, y, B, a), door_pt(x, y, B, b)
    cx, cy = x + B / 2, y + B / 2
    return [((1 - t) ** 2 * ax + 2 * (1 - t) * t * cx + t * t * bx, (1 - t) ** 2 * ay + 2 * (1 - t) * t * cy + t * t * by)
            for t in (i / steps for i in range(steps + 1))]


def gadget_view(d, origin, size, plan, tables, path, k, labels=True):
    """T's plan drawn as 4-door blocks; door links dim, first k path steps in gold."""
    n = len(plan)
    B = size / n
    ox, oy = origin
    for r in range(n):
        for c in range(n):
            x, y = ox + c * B, oy + r * B
            d.rectangle((x + 2, y + 2, x + B - 2, y + B - 2), fill=PANEL, outline=(50, 50, 90))
            if labels:
                text(d, (x + B / 2, y + B / 2), plan[r][c], int(B * 0.3), DIM, mono=True, anchor="mm")
            t = tables[plan[r][c]]
            for a in range(4):
                for b in range(a + 1, 4):
                    if t[a][b] < INF:
                        d.line(curve(x, y, B, a, b), fill=(100, 100, 170), width=max(2, int(B * 0.04)))
    for i in range(1, min(k, len(path))):
        (r1, c1, a1), (r2, c2, a2) = path[i - 1], path[i]
        if (r1, c1) == (r2, c2):
            pts = curve(ox + c1 * B, oy + r1 * B, B, a1, a2)
        else:
            pts = [door_pt(ox + c1 * B, oy + r1 * B, B, a1), door_pt(ox + c2 * B, oy + r2 * B, B, a2)]
        d.line(pts, fill=GOLD, width=max(4, int(B * 0.07)), joint="curve")


def char_grid(d, origin, rows, size, color=FG):
    x, y = origin
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            text(d, (x + c * size + size / 2, y + r * size + size / 2), ch, int(size * 0.8), color, mono=True,
                 anchor="mm")


# ---------------------------------------------------------------- scenes
def example_scene(img, d, p):
    header(d, DAY, TITLE)
    plan, maze = srooms[START]
    text(d, (60, 92), 'Room "T"', 28, GREEN)
    text(d, (60, 140), "plan", 22, DIM)
    char_grid(d, (60, 172), plan, 34, GOLD)
    text(d, (60, 360), "maze", 22, DIM)
    grid(d, (60, 392), maze, cell=34, colors={"#": (70, 70, 110), ".": (15, 15, 35)}, gap=3)
    text(d, (60, 590), "one door in the middle", 22, DIM)
    text(d, (60, 618), "of every side", 22, DIM)
    # the 25x25 map with the shortest crossing drawn in
    a = ease(seg(p, 0.1, 0.3))
    if a > 0:
        k = int(ease(seg(p, 0.35, 0.85)) * len(s_path0))
        im = map_image(s_cells0, s_path0, k, 22)
        img.paste(im, (420, 92))
        room_lines(d, (420, 92), 550, 5)
        text(d, (1000, 120), "T's plan, every", 26, FG)
        text(d, (1000, 154), "room as its maze", 26, FG)
        text(d, (1000, 210), "25 x 25 cells", 26, DIM)
        if k:
            text(d, (1000, 300), "shortest", 26, FG)
            text(d, (1000, 334), "left to right:", 26, FG)
            text(d, (1000, 380), f"{k - 1} steps", 44, GOLD, bold=True)


def expand_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 90), "One expansion: every name becomes that room's plan", 28, GREEN)
    a = ease(seg(p, 0.02, 0.2))
    char_grid(d, (60, 150), s_names1, 20, fade(GOLD, a))
    for i in range(6):
        t = 500 * i / 5
        d.line((60 + t, 150, 60 + t, 650), fill=fade((90, 90, 150), a), width=1)
        d.line((60, 150 + t, 560, 150 + t), fill=fade((90, 90, 150), a), width=1)
    text(d, (640, 150), "example map width (cells)", 24, DIM)
    shown = int(seg(p, 0.15, 0.7) * (EXPANSIONS + 1) + 0.999)
    for e in range(shown):
        y = 190 + e * 40
        text(d, (640, y), f"{e} expansion{'s' if e != 1 else ''}", 26, FG)
        text(d, (1180, y), f"{sn ** (e + 2):,}", 26, GOLD if e == EXPANSIONS else FG, mono=True, anchor="ra")
    if p > 0.75:
        b = ease(seg(p, 0.75, 0.9))
        text(d, (640, 580), "real input (19 x 19 rooms):", 26, fade(FG, b))
        text(d, (640, 620), f"{pn ** 10:,} cells wide", 30, fade(RED, b), bold=True, mono=True)


def idea_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 86), "Each block of rooms acts like ONE room with 4 doors", 28, GREEN)
    # left: one expansion as real cells, with block outlines
    k1 = int(ease(seg(p, 0.05, 0.4)) * len(s_path1))
    img.paste(map_image(s_cells1, s_path1, k1, 3.6), (60, 140))
    room_lines(d, (60, 140), 450, 5, color=(150, 150, 220))
    text(d, (285, 610), "125 x 125 cells, 1 expansion", 22, DIM, anchor="ma")
    if k1:
        text(d, (285, 640), f"BFS: {k1 - 1} steps", 26, GOLD, anchor="ma")
    # right: the same map as 5 x 5 four-door blocks
    if p > 0.3:
        tables, path = s_tables[1]
        k2 = int(ease(seg(p, 0.4, 0.65)) * len(path)) + 1
        gadget_view(d, (590, 140), 450, srooms[START][0], tables, path, k2)
        text(d, (815, 610), "5 x 5 blocks, door-to-door tables", 22, DIM, anchor="ma")
        if k2 > 1:
            text(d, (815, 640), f"Dijkstra: {s_levels[1]} steps", 26, GOLD, anchor="ma")
    if p > 0.7:
        a = ease(seg(p, 0.7, 0.8))
        text(d, (1080, 150), "level by level", 22, fade(DIM, a))
        for e, v in enumerate(s_levels):
            if p > 0.7 + e * 0.025:
                text(d, (1080, 190 + e * 40), f"{e}", 24, DIM, mono=True)
                text(d, (1220, 190 + e * 40), f"{v:,}", 24, GOLD if e == EXPANSIONS else FG, mono=True,
                     anchor="ra")


CODE = [
    "while (pq.TryDequeue(out var u, out long d))",
    "{",
    "    var g = gadgets[plan[u.r][u.c]];",
    "    for (int b = 0; b < 4; b++)    // walk through this block",
    "        if (g[u.door, b] < Inf)",
    "            Relax(u.r, u.c, b, d + g[u.door, b]);",
    "",
    "    var (dr, dc) = CharGrid.Steps[u.door];  // into the neighbour",
    "    Relax(u.r + dr, u.c + dc, (u.door + 2) % 4, d + 1);",
    "}",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 100), "One Dijkstra per room, door and level", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 160), CODE, size=26, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 86), f"Real input: {len(prooms)} room types, each {pn} x {pn}", 28, GREEN)
    k = int(ease(seg(p, 0.05, 0.45)) * len(p_path0))
    img.paste(map_image(p_cells0, p_path0, k, 1.4), (60, 136))
    text(d, (313, 652), "no expansions: 361 x 361 cells", 22, DIM, anchor="ma")
    text(d, (640, 136), "expansions", 22, DIM)
    text(d, (1220, 136), "fewest steps", 22, DIM, anchor="ra")
    for e, v in enumerate(p_levels):
        if p > 0.3 + e * 0.05:
            y = 176 + e * 48
            text(d, (640, y), f"{e}", 28, FG, mono=True)
            text(d, (1220, y), f"{v:,}", 28, GOLD if e == EXPANSIONS else FG, mono=True, anchor="ra")


scenes = [
    Scene("Day twelve of Advent of Code twenty twenty six: Unfathomable Workshop. This time the "
          "map of the workshop is folded into itself, over and over.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("Every room type has two pictures: a plan made of other room names, and a small maze with one door in the "
          "middle of each side. Take room T's plan, swap each name for its maze, and the shortest walk from the left "
          "edge to the right edge of the example takes 40 steps.",
          example_scene, pad=0.8),
    Scene("The catch is that before swapping in the mazes, every name gets replaced by its own plan, eight times over. "
          "The example ends up almost ten million cells wide, and the real input over six trillion.",
          expand_scene),
    Scene("The trick is that a whole block of rooms behaves like one big room. It only connects to the outside through "
          "the middle door on each side, so a tiny table of door to door distances describes it completely. "
          "Each level's tables come from the level below, and for the example that ends at 19,472,200, which matches.",
          idea_scene, pad=0.8),
    Scene("In C#, a Dijkstra node is a square of the plan plus one of its four doors. From a door you can walk through "
          "the block to another door, using its table, or step into the neighbour's facing door for one step.",
          code_scene),
    Scene(f"The real input has {len(prooms)} room types, each nineteen by nineteen. Nine rounds of small searches "
          "climb all the way up the levels in well under a second.",
          real_scene),
    Scene(f"The fewest steps across the fully expanded workshop is {answer:,}. That's day twelve!",
          lambda img, d, p: answer_card(d, p, "Part 1", f"{answer}", "steps across a 6 trillion cell wide workshop")),
]

if __name__ == "__main__":
    out = ROOT / "Day12/video/Day12.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            snapshot(s, 0.9, out.parent / "build" / f"snap{i}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
