"""Day 9 explainer video. Run from repo root: python Day09/video/make_video.py [--preview|--snap]"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403
from PIL import Image, ImageDraw  # noqa: E402

DAY, TITLE = 9, "Peaceful Parlor"

# Directions 0 up, 1 right, 2 down, 3 left; shapes exactly as in Program.cs.
DR, DC = [-1, 0, 1, 0], [0, 1, 0, -1]
CHARS = "|-F7LJ"
COST = [2, 3, 5, 7, 11, 13]
LINKS = [0b0101, 0b1010, 0b0110, 0b1100, 0b0011, 0b1001]
ALL = 0b111111
WITH = [sum(1 << s for s in range(6) if LINKS[s] >> d & 1) for d in range(4)]


def single(m):
    return m and not (m & (m - 1))


def shape(m):
    return m.bit_length() - 1


def solve(board):
    """Constraint propagation; returns the initial domains and the list of (index, new_domain) changes."""
    h, w = len(board), len(board[0])
    init = [0 if ch == "#" else ALL if ch == "." else 1 << CHARS.index(ch) for row in board for ch in row]
    dom, queue, events, qi = list(init), list(range(h * w)), [], 0
    while qi < len(queue):
        i = queue[qi]; qi += 1
        r, c = divmod(i, w)
        before = keep = dom[i]
        if not before:
            continue
        for k in range(4):
            nr, nc = r + DR[k], c + DC[k]
            n = dom[nr * w + nc] if 0 <= nr < h and 0 <= nc < w else 0
            opp = (k + 2) % 4
            if not n & WITH[opp]:
                keep &= ~WITH[k]
            if not (n == 0 or n & ~WITH[opp] & ALL):
                keep &= WITH[k]
        if keep in (before, 0):
            continue
        dom[i] = keep
        events.append((i, keep))
        for k in range(4):
            nr, nc = r + DR[k], c + DC[k]
            if 0 <= nr < h and 0 <= nc < w:
                queue.append(nr * w + nc)
    return init, events


def score(dom, w):
    return sum(COST[shape(m)] * (1 + i // w + 1000 * (i % w)) for i, m in enumerate(dom) if single(m))


def apply(init, events, k):
    dom = list(init)
    for i, m in events[:k]:
        dom[i] = m
    return dom


ex = [l for l in read_input(ROOT / "Day09/sample.txt") if l]
real = [l for l in read_input(ROOT / "Day09/problem.txt") if l]
ex_init, ex_events = solve(ex)
re_init, re_events = solve(real)
ex_total = score(apply(ex_init, ex_events, len(ex_events)), len(ex[0]))
re_final = apply(re_init, re_events, len(re_events))
re_total = score(re_final, len(real[0]))
re_damaged = sum(row.count(".") for row in real)
re_deduced = sum(1 for i, m in enumerate(re_final) if single(m) and re_init[i] == ALL)



def solve2(board, dom):
    """Part 2: local rules + the single-loop rule, starting from Part 1's domains. Returns (events, final)."""
    h, w = len(board), len(board[0])
    dom, events = list(dom), []
    T = sum(1 for m in dom if m)

    def nb(i, k):
        r, c = divmod(i, w)
        r, c = r + DR[k], c + DC[k]
        return r * w + c if 0 <= r < h and 0 <= c < w else -1

    def forced(m, k):
        return m and not m & ~WITH[k] & ALL

    def local(queue):
        qi = 0
        while qi < len(queue):
            i = queue[qi]; qi += 1
            before = keep = dom[i]
            if not before:
                continue
            for k in range(4):
                j = nb(i, k)
                n = dom[j] if j >= 0 else 0
                opp = (k + 2) % 4
                if not n & WITH[opp]:
                    keep &= ~WITH[k]
                if n and not n & ~WITH[opp] & ALL:
                    keep &= WITH[k]
            if keep in (before, 0):
                continue
            dom[i] = keep
            events.append((i, keep))
            queue += [j for k in range(4) if (j := nb(i, k)) >= 0]

    def loop_rule():
        par, size = list(range(h * w)), [1] * (h * w)

        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x
        for i in range(h * w):
            for k in (1, 2):
                if forced(dom[i], k):
                    a, b = find(i), find(nb(i, k))
                    if a != b:
                        par[b] = a
                        size[a] += size[b]
        changed = []
        for i in range(h * w):
            m = dom[i]
            if not m or single(m):
                continue
            keep = m
            for sh in range(6):
                if not m >> sh & 1:
                    continue
                roots, sz, closes = {find(i)}, size[find(i)], False
                for k in range(4):
                    if LINKS[sh] >> k & 1 and not forced(m, k):
                        o = find(nb(i, k))
                        if o in roots:
                            closes = True
                        else:
                            roots.add(o)
                            sz += size[o]
                if closes and sz != T:
                    keep &= ~(1 << sh)
            if keep != m:
                dom[i] = keep
                events.append((i, keep))
                changed.append(i)
        return changed

    queue = list(range(h * w))
    while True:
        local(queue)
        ch = loop_rule()
        if not ch:
            break
        queue = ch + [j for i in ch for k in range(4) if (j := nb(i, k)) >= 0]
    assert all(m == 0 or single(m) for m in dom), "propagation alone did not solve the board"
    return events, dom


def loop_order(board, dom):
    """Position (0..1) of each tile along the finished loop, for rainbow colouring."""
    h, w = len(board), len(board[0])
    T = sum(1 for m in dom if m)
    pos = {}
    start = next(i for i, m in enumerate(dom) if m)
    prev, cur = -1, start
    while True:
        pos[cur] = len(pos) / T
        r, c = divmod(cur, w)
        nxt = [(r + DR[k]) * w + c + DC[k] for k in range(4) if LINKS[shape(dom[cur])] >> k & 1]
        prev, cur = cur, (nxt[0] if nxt[0] != prev else nxt[1])
        if cur == start:
            break
    assert len(pos) == T
    return pos


def hue(t):
    import colorsys
    return tuple(int(255 * v) for v in colorsys.hsv_to_rgb(t, 0.7, 1.0))


ex_p1 = apply(ex_init, ex_events, len(ex_events))
ex_events2, ex_final2 = solve2(ex, ex_p1)
ex_total2 = score(ex_final2, len(ex[0]))
re_events2, re_final2 = solve2(real, re_final)
re_total2 = score(re_final2, len(real[0]))
assert (ex_total2, re_total2) == (662985, 8701547557)
re_loop = loop_order(real, re_final2)

GIVEN_C, DED_C, OBST_C, STUB_C = (153, 153, 187), GREEN, (51, 51, 102), (47, 111, 47)


def arm(d, cx, cy, k, hw, r0, r1, col):
    """Filled bar of half-width hw from distance r0 to r1 out of the tile centre in direction k."""
    if DC[k]:
        xa, xb = sorted((cx + DC[k] * r0, cx + DC[k] * r1))
        d.rectangle((xa, cy - hw, xb - 1, cy + hw - 1), fill=col)
    else:
        ya, yb = sorted((cy + DR[k] * r0, cy + DR[k] * r1))
        d.rectangle((cx - hw, ya, cx + hw - 1, yb - 1), fill=col)


def draw_tile(d, x, y, s, m, given, flash=0.0, labels=False, color=None):
    """One board tile at (x, y) of size s with domain m."""
    if flash > 0:
        d.rectangle((x, y, x + s - 1, y + s - 1), fill=fade(GOLD, flash * 0.8))
    if not m:
        g = 1 if s > 4 else 0
        d.rectangle((x + g, y + g, x + s - 1 - g, y + s - 1 - g), fill=OBST_C)
        return
    cx, cy = x + s / 2, y + s / 2
    if single(m):
        col = color or (GIVEN_C if given else DED_C)
        hw = max(1, s * 0.14)
        d.rectangle((cx - hw, cy - hw, cx + hw - 1, cy + hw - 1), fill=col)
        for k in range(4):
            if LINKS[shape(m)] >> k & 1:
                arm(d, cx, cy, k, hw, 0, s / 2, col)
        return
    hw = max(0.5, s * 0.1)
    for k in range(4):   # sides every remaining candidate connects to
        if not m & ~WITH[k] & ALL:
            arm(d, cx, cy, k, hw, s / 4, s / 2, STUB_C)
    if labels:
        cands = "".join(ch for k, ch in enumerate(CHARS) if m >> k & 1)
        text(d, (cx, cy), cands, int(s * 0.18), DIM, mono=True, anchor="mm")
    elif s > 3:
        d.point((cx, cy), fill=DIM)


def draw_board(d, origin, board, init, dom, s, labels=False, flashes=None, frame=True, colors=None):
    ox, oy = origin
    h, w = len(board), len(board[0])
    if frame:
        d.rectangle((ox - 2, oy - 2, ox + w * s + 1, oy + h * s + 1), outline=PANEL, width=2)
    for i, m in enumerate(dom):
        r, c = divmod(i, w)
        draw_tile(d, ox + c * s, oy + r * s, s, m, single(init[i]), (flashes or {}).get(i, 0), labels,
                  (colors or {}).get(i))


def tiles_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "Tiles", 30, GREEN)
    legend = [("#", "obstruction", 0), (".", "damaged: shape unknown", ALL)] + \
             [(ch, f"connects {desc}", 1 << k) for k, (ch, desc) in
              enumerate(zip(CHARS, ["up + down", "left + right", "down + right", "down + left", "up + right",
                                    "up + left"]))]
    for j, (ch, desc, m) in enumerate(legend):
        a = ease(seg(p, 0.03 + j * 0.035, 0.1 + j * 0.035))
        y = 140 + j * 52
        text(d, (80, y), ch, 32, fade(GOLD, a), mono=True)
        if m != ALL:
            draw_tile(d, 120, y + 2, 38, m, True)
        text(d, (180, y + 4), desc, 26, fade(FG, a))
    b = ease(seg(p, 0.4, 0.55))
    text(d, (640, 90), "Example board", 30, fade(GREEN, b))
    if b > 0:
        draw_board(d, (660, 150), ex, ex_init, ex_init, 72, labels=False)
    c = ease(seg(p, 0.6, 0.8))
    paragraph(d, (80, 575), "Every trace connects in exactly two directions, and both tiles must agree on a link.",
              26, fade(FG, c), max_w=520)


def deduce_scene(img, d, p):
    header(d, DAY, TITLE)
    k = int(seg(p, 0.08, 0.85) * len(ex_events))
    dom = apply(ex_init, ex_events, k)
    flashes = {}
    for j in range(max(0, k - 6), k):
        i, m = ex_events[j]
        if single(m):
            flashes[i] = (j - k + 7) / 7
    draw_board(d, (80, 110), ex, ex_init, dom, 90, labels=True, flashes=flashes)
    x = 700
    text(d, (x, 110), "Throw out a candidate if it...", 28, GREEN)
    rules = ["points at the edge or an obstruction",
             "points at a tile that can't point back",
             "ignores a tile that must point at it"]
    for j, r in enumerate(rules):
        text(d, (x, 165 + j * 46), f"- {r}", 25, FG)
    text(d, (x, 330), "Repeat until nothing changes.", 26, DIM)
    ded = sum(1 for i, m in enumerate(dom) if single(m) and ex_init[i] == ALL)
    text(d, (x, 420), f"changes applied: {k} / {len(ex_events)}", 26, FG)
    text(d, (x, 465), f"tiles deduced: {ded}", 26, GREEN)
    text(d, (x, 540), "small letters = shapes still possible", 22, DIM)
    text(d, (x, 572), "green stubs = sides it must connect to", 22, STUB_C)


def score_scene(img, d, p):
    header(d, DAY, TITLE)
    dom = apply(ex_init, ex_events, len(ex_events))
    draw_board(d, (80, 110), ex, ex_init, dom, 90)
    x = 700
    text(d, (x, 100), "Print time of a tile", 30, GREEN)
    a = ease(seg(p, 0.05, 0.25))
    for j, (ch, cost) in enumerate(zip(CHARS, COST)):
        text(d, (x + j * 82, 160), ch, 34, fade(GOLD, a), mono=True)
        text(d, (x + j * 82, 205), str(cost), 26, fade(FG, a), mono=True)
    b = ease(seg(p, 0.25, 0.45))
    text(d, (x, 275), "x (1 + row + 1000 x column)", 30, fade(FG, b), mono=True)
    text(d, (x, 325), "rows and columns count from 0", 22, fade(DIM, b))
    # highlight the top-right J... use the bottom-right J of the example as a worked tile
    w = len(ex[0])
    i = len(dom) - 1
    r, c = divmod(i, w)
    cc = ease(seg(p, 0.45, 0.6))
    if cc > 0:
        d.rectangle((80 + c * 90 - 2, 110 + r * 90 - 2, 80 + c * 90 + 91, 110 + r * 90 + 91), outline=fade(GOLD, cc),
                    width=3)
        text(d, (x, 390), f"bottom-right J: 13 x (1 + {r} + {1000 * c}) = {13 * (1 + r + 1000 * c):,}", 26,
             fade(GOLD, cc))
    e = ease(seg(p, 0.65, 0.85))
    text(d, (x, 470), "Sum over known + deduced traces:", 26, fade(FG, e))
    text(d, (x, 520), f"{ex_total:,}", 56, fade(GOLD, e), mono=True, bold=True)


CODE = [
    "while (queue.TryDequeue(out var cell)) {",
    "    var keep = dom[r, c];",
    "    for (var d = 0; d < 4; d++) {",
    "        var n = neighbour domain (0 for edge or #);",
    "        if (no candidate of n points back)  keep &= ~WithDir[d];",
    "        if (every candidate of n points back) keep &= WithDir[d];",
    "    }",
    "    if (keep changed) {",
    "        dom[r, c] = keep;          // 6-bit set of shapes",
    "        enqueue the 4 neighbours;  // they may shrink too",
    "    }",
    "}",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The propagation loop in C# (simplified)", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 140), CODE, size=24, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


class BoardCache:
    """Keeps a rendered image of the real board and applies events incrementally (frames come in order)."""

    def __init__(self, s):
        self.s, self.k = s, 0
        self.img = Image.new("RGB", (len(real[0]) * s, len(real) * s), BG)
        self.dom = list(re_init)
        draw_board(ImageDraw.Draw(self.img), (0, 0), real, re_init, self.dom, s, frame=False)

    def at(self, k):
        if k < self.k:
            self.__init__(self.s)
        d = ImageDraw.Draw(self.img)
        w, s = len(real[0]), self.s
        for i, m in re_events[self.k:k]:
            self.dom[i] = m
            r, c = divmod(i, w)
            d.rectangle((c * s, r * s, c * s + s - 1, r * s + s - 1), fill=BG)
            draw_tile(d, c * s, r * s, s, m, single(re_init[i]))
        self.k = k
        return self.img


cache = BoardCache(4)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    k = int(seg(p, 0.05, 0.8) * len(re_events))
    bimg = cache.at(k)
    ox, oy = 70, 92
    img.paste(bimg, (ox, oy))
    d.rectangle((ox - 2, oy - 2, ox + bimg.width + 1, oy + bimg.height + 1), outline=PANEL, width=2)
    dom = cache.dom
    ded = sum(1 for i, m in enumerate(dom) if single(m) and re_init[i] == ALL)
    x = 700
    text(d, (x, 100), f"Real input: {len(real)} x {len(real[0])}", 32, FG)
    text(d, (x, 160), f"damaged tiles: {re_damaged:,}", 26, FG)
    text(d, (x, 205), f"deduced: {ded:,}", 26, GREEN)
    text(d, (x, 250), f"still unknown: {re_damaged - ded:,}", 26, DIM)
    text(d, (x, 295), f"changes: {k:,} / {len(re_events):,}", 26, DIM)
    text(d, (x, 380), "print time so far", 24, DIM)
    text(d, (x, 415), f"{score(dom, len(real[0])):,}", 46, GOLD, mono=True, bold=True)


def part2_scene(img, d, p):
    header(d, DAY, TITLE)
    k = int(seg(p, 0.1, 0.8) * len(ex_events2))
    dom = apply(ex_p1, ex_events2, k)
    colors = {i: CYAN for i, m in ex_events2[:k] if single(m)}
    if p > 0.85:
        pos = loop_order(ex, ex_final2)
        colors = {i: hue(t) for i, t in pos.items()}
    draw_board(d, (80, 110), ex, ex_init, dom, 90, labels=True, colors=colors)
    x = 700
    text(d, (x, 110), "Part 2: one single closed loop", 30, GOLD)
    paragraph(d, (x, 170), "A shape whose links would close a loop smaller than the whole board is impossible.",
              26, FG, max_w=520)
    paragraph(d, (x, 290), "Alternate this rule with the local rules until every tile is solved.", 26, DIM,
              max_w=520)
    text(d, (x, 420), "cyan = deduced by the loop rule", 22, CYAN)
    a = ease(seg(p, 0.82, 0.95))
    text(d, (x, 490), "example print time", 24, fade(DIM, a))
    text(d, (x, 525), f"{ex_total2:,}", 56, fade(GOLD, a), mono=True, bold=True)


class LoopBoard:
    img = None


def real2_scene(img, d, p):
    header(d, DAY, TITLE)
    s, w = 4, len(real[0])
    if LoopBoard.img is None:
        LoopBoard.img = Image.new("RGB", (w * s, len(real) * s), BG)
        bd = ImageDraw.Draw(LoopBoard.img)
        for i, m in enumerate(re_final2):
            r, c = divmod(i, w)
            draw_tile(bd, c * s, r * s, s, m, False, color=hue(re_loop[i]) if m else None)
    # reveal the loop along its length
    t = seg(p, 0.05, 0.7)
    ox, oy = 70, 92
    canvas = Image.new("RGB", LoopBoard.img.size, BG)
    mask = Image.new("L", LoopBoard.img.size, 0)
    md = ImageDraw.Draw(mask)
    for i, pos in re_loop.items():
        if pos <= t:
            r, c = divmod(i, w)
            md.rectangle((c * s, r * s, c * s + s - 1, r * s + s - 1), fill=255)
    canvas.paste(LoopBoard.img, (0, 0), mask)
    img.paste(canvas, (ox, oy))
    d.rectangle((ox - 2, oy - 2, ox + canvas.width + 1, oy + canvas.height + 1), outline=PANEL, width=2)
    x = 700
    text(d, (x, 100), "Real input, part 2", 32, FG)
    text(d, (x, 160), f"loop rule changes: {len(re_events2):,}", 26, CYAN)
    text(d, (x, 205), f"loop length: {len(re_loop):,} tiles", 26, FG)
    text(d, (x, 250), "guesses needed: 0", 26, GREEN)
    a = ease(seg(p, 0.7, 0.9))
    text(d, (x, 335), "full board print time", 24, fade(DIM, a))
    text(d, (x, 370), f"{re_total2:,}", 46, fade(GOLD, a), mono=True, bold=True)


def both_answers(img, d, p):
    a = ease(seg(p, 0, 0.3))
    for j, (label, val) in enumerate([("Part 1", re_total), ("Part 2", re_total2)]):
        y = H / 2 - 90 + j * 150
        b = ease(seg(p, 0.1 + j * 0.15, 0.4 + j * 0.15))
        text(d, (W / 2, y), label, 34, fade(FG, a), anchor="mm")
        text(d, (W / 2, y + 60), str(val), 72, fade(GOLD, b), bold=True, mono=True, anchor="mm")
    from aocvideo import _stars
    _stars(d, p)


scenes = [
    Scene("Day nine of Advent of Code twenty twenty six: Peaceful Parlor. The ice cream machine's circuit board "
          "is damaged, and we have to work out what shape the broken traces must have been.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("Each tile is an obstruction, a damaged tile, or a trace shaped like a pipe: straight, or one of four "
          "corners. Every trace connects in exactly two directions, and links always go both ways.",
          tiles_scene, pad=0.8),
    Scene("Give each damaged tile all six shapes as candidates. Then throw out any candidate that points at the "
          "edge or an obstruction, points at a neighbour that can't point back, or ignores a neighbour that "
          "must point at it. When only one shape is left, that tile is solved, so we recheck its neighbours. "
          "We stop when nothing changes.",
          deduce_scene, pad=1.5),
    Scene("Each shape has a base print time, which is multiplied by one, plus the row, plus a thousand times "
          "the column. Adding that up over all the known traces gives 290,521 for the example.",
          score_scene),
    Scene("In C#, each tile's candidates are a six bit mask. A work queue holds tiles to check, and whenever a "
          "mask shrinks, its four neighbours go back on the queue.",
          code_scene),
    Scene(f"The real board is {len(real)} by {len(real[0])}, with {re_damaged:,} damaged tiles. "
          f"Propagation pins down {re_deduced:,} of them, and the rest stay ambiguous.",
          real_scene, pad=1.5),
    Scene("Part two says all the traces must form one single closed loop. So any shape that would close a smaller "
          "loop is impossible. Mixing that rule with the local rules solves the whole board.",
          part2_scene, pad=1.0),
    Scene(f"On the real board, no guessing is needed at all. The result is one loop through all "
          f"{len(re_loop):,} traces.",
          real2_scene, pad=1.2),
    Scene("And those are the total print times for both parts. That's day nine!",
          both_answers),
]

if __name__ == "__main__":
    out = ROOT / "Day09/video/Day09.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            snapshot(s, 0.9, out.parent / "build" / f"snap{i}.png")
            if i in (2, 5, 6, 7):
                snapshot(s, 0.4, out.parent / "build" / f"snap{i}_mid.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
