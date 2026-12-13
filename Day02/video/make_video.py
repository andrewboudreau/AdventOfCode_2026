"""Day 2 explainer video. Run from repo root: python Day02/video/make_video.py [--snap | --preview]"""
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403
from aocvideo import _stars  # noqa: E402

DAY, TITLE = 2, "Fulminating Farmland"
CYCLE = "roygbv"
COLORS = {"r": RED, "o": ORANGE, "y": GOLD, "g": GREEN, "b": BLUE, "v": PURPLE}
NAMES = {"r": "red", "o": "orange", "y": "yellow", "g": "green", "b": "blue", "v": "violet"}

sample = "".join(read_input(ROOT / "Day02/sample.txt")).strip()
problem = "".join(read_input(ROOT / "Day02/problem.txt")).strip()


def hops(prog):
    """Hop lengths: forward distance to the next waypoint of each colour (same colour = 6)."""
    at, out = 0, []
    for ch in prog:
        t = CYCLE.index(ch)
        out.append((t - at) % 6 or 6)
        at = t
    return out


def rearrange(prog):
    """Part 2: before each move take the remaining colour giving the longest hop (6, then 5, ...)."""
    left = Counter(prog)
    at, out = 0, ""
    for _ in prog:
        for dist in range(6, 0, -1):
            c = CYCLE[(at + dist) % 6]
            if left[c]:
                left[c] -= 1
                out += c
                at = CYCLE.index(c)
                break
    return out


P2_EXAMPLE = "rybryb"
sample_hops = hops(sample)
problem_hops = hops(problem)
answer = sum(problem_hops)
answer2 = sum(hops(rearrange(problem)))


def two_answers(d, p):
    a = ease(seg(p, 0, 0.3))
    for i, (label, value) in enumerate([("Part 1", answer), ("Part 2", answer2)]):
        x = W / 2 + (i * 2 - 1) * 250
        b = ease(seg(p, 0.1 + 0.15 * i, 0.4 + 0.15 * i))
        text(d, (x, H / 2 - 70), label, 40, fade(FG, a), anchor="mm")
        text(d, (x, H / 2 + 10), str(value), 88, fade(GOLD, b), bold=True, mono=True, anchor="mm")
    text(d, (W / 2, H / 2 + 110), "as written  /  greedily rearranged", 28, fade(DIM, ease(seg(p, 0.4, 0.6))),
         anchor="mm")
    _stars(d, p)


def waypoint(d, x, y, ch, r=19, alpha=1.0):
    d.ellipse((x - r, y - r, x + r, y + r), fill=fade(COLORS[ch], alpha))
    text(d, (x, y), ch, int(r * 1.1), BG, mono=True, bold=True, anchor="mm")


def robot(d, x, y, color=FG):
    d.rounded_rectangle((x - 13, y - 22, x + 13, y), radius=6, fill=FG)
    d.rectangle((x - 7, y - 16, x - 3, y - 12), fill=BG)
    d.rectangle((x + 3, y - 16, x + 7, y - 12), fill=BG)
    d.line((x, y - 22, x, y - 32), fill=FG, width=3)
    d.ellipse((x - 5, y - 39, x + 5, y - 29), fill=color)


def track(d, y, n, x0=70, sp=48, upto=None, alpha=1.0):
    for i in range(n):
        dim = upto is not None and i <= upto
        waypoint(d, x0 + i * sp, y, CYCLE[i % 6], alpha=alpha * (0.45 if dim else 1))


# ------------------------------------------------------------------ scenes
def puzzle_scene(img, d, p):
    header(d, DAY, TITLE)
    a = ease(seg(p, 0, 0.15))
    text(d, (70, 95), "The waypoints repeat the same six colours, forever:", 28, fade(FG, a))
    track(d, 205, 24, alpha=a)
    if p > 0.15:
        robot(d, 70, 178, RED)
        text(d, (70, 240), "start", 20, fade(DIM, seg(p, 0.15, 0.25)), anchor="ma")
    b = ease(seg(p, 0.3, 0.45))
    text(d, (70, 290), "The robot's program is a list of colours, for example:", 28, fade(FG, b))
    for i, ch in enumerate(sample):
        x = 120 + i * 70
        d.rounded_rectangle((x - 28, 345, x + 28, 401), radius=8, fill=fade(PANEL, b))
        text(d, (x, 373), ch, 38, fade(COLORS[ch], b), mono=True, bold=True, anchor="mm")
    c = ease(seg(p, 0.5, 0.65))
    paragraph(d, (70, 450), "Each instruction means: move forward to the very next waypoint of that colour. "
              "If the robot is already standing on that colour, it has to go a whole lap of 6.", 28,
              fade(FG, c), max_w=1120)
    e = ease(seg(p, 0.75, 0.9))
    text(d, (70, 600), "Question: how far does the robot travel in total?", 32, fade(GOLD, e), bold=True)


def draw_walk(d, prog, prog_hops, p, sp=50, x0=60, y=330, n=24, prog_y=450, label="program"):
    """Robot hopping along the track running `prog`; p in [0,1] covers all hops. Returns hops completed."""
    ends = [0]
    for h in prog_hops:
        ends.append(ends[-1] + h)
    q = clamp(p) * len(prog)
    k = min(len(prog), int(q))
    t = ease(q - k) if k < len(prog) else 0
    pos = ends[k] + (ends[k + 1] - ends[k]) * t if k < len(prog) else ends[k]
    track(d, y, n, x0, sp, upto=pos)
    # arcs for completed hops (and the one in flight)
    for i in range(min(len(prog), k + 1)):
        frac = 1 if i < k else t
        if frac <= 0:
            continue
        a, b = x0 + ends[i] * sp, x0 + ends[i + 1] * sp
        r = (b - a) / 2
        box = (a, y - 30 - r, b, y - 30 + r)
        d.arc(box, 180, 180 + 180 * frac, fill=COLORS[prog[i]], width=4)
        if i < k:
            text(d, ((a + b) / 2, y - 42 - r), f"+{prog_hops[i]}", 26, GOLD, bold=True, anchor="mb")
    # robot hopping
    lift = math.sin(math.pi * t) * 40 if k < len(prog) else 0
    robot(d, x0 + pos * sp, y - 26 - lift, COLORS[prog[k]] if k < len(prog) else GOLD)
    # program with the current instruction highlighted
    text(d, (60, prog_y), label, 22, DIM)
    for i, ch in enumerate(prog):
        x = 90 + i * 64
        d.rounded_rectangle((x - 26, prog_y + 40, x + 26, prog_y + 92), radius=8,
                            fill=(50, 50, 95) if i == k else PANEL)
        text(d, (x, prog_y + 66), ch, 34, COLORS[ch] if i >= k else DIM, mono=True, bold=True, anchor="mm")
    # running sum
    done = prog_hops[:k]
    expr = " + ".join(map(str, done)) if done else "0"
    sx = 90 + len(prog) * 64 + 20
    text(d, (sx, prog_y + 50), "distance", 22, DIM)
    text(d, (sx, prog_y + 80), f"{expr} = {sum(done)}", 36, GOLD if k == len(prog) else FG, mono=True, bold=True)
    return k


def walk_scene(img, d, p):
    header(d, DAY, TITLE)
    draw_walk(d, sample, sample_hops, seg(p, 0.05, 0.85))


def greedy_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (60, 85), "Part 2: rearrange greedily - always take the longest hop available", 28, GREEN)
    order = rearrange(P2_EXAMPLE)
    order_hops = hops(order)
    k = draw_walk(d, order, order_hops, seg(p, 0.08, 0.85), sp=36, x0=50, y=400, n=34, prog_y=480,
                  label="rearranged program")
    # the pool of instructions still unused, and what each would be worth right now
    used = list(order[:k])
    text(d, (60, 140), "left:", 24, DIM)
    x = 130
    for ch in P2_EXAMPLE:
        gone = ch in used
        if gone:
            used.remove(ch)
        d.rounded_rectangle((x, 132, x + 40, 174), radius=6, fill=PANEL)
        text(d, (x + 20, 153), ch, 28, DIM if gone else COLORS[ch], mono=True, bold=True, anchor="mm")
        if gone:
            d.line((x + 6, 168, x + 34, 138), fill=DIM, width=2)
        x += 50
    if k < len(order):
        at = CYCLE.index(order[k - 1]) if k else 0
        rest = sorted(set(order[k:]), key=lambda c: -((CYCLE.index(c) - at) % 6 or 6))
        text(d, (520, 140), "options:", 24, DIM)
        x = 620
        for i, ch in enumerate(rest):
            dist = (CYCLE.index(ch) - at) % 6 or 6
            s_ = f"{ch} +{dist}"
            text(d, (x, 140), s_, 28, GOLD if i == 0 else FG, mono=True, bold=i == 0)
            x += text_width(s_, 28, True) + 40


def wheel_scene(img, d, p):
    header(d, DAY, TITLE)
    cx, cy, R = 330, 390, 200
    a = ease(seg(p, 0, 0.2))
    for i, ch in enumerate(CYCLE):
        ang = -math.pi / 2 + i * math.tau / 6
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        waypoint(d, x, y, ch, r=40, alpha=a)
        text(d, (cx + (R + 70) * math.cos(ang), cy + (R + 70) * math.sin(ang)), str(i), 26,
             fade(DIM, a), mono=True, anchor="mm")
    text(d, (cx, cy), "lap of 6", 28, fade(DIM, a), anchor="mm")
    # example: from blue (4) to orange (1) is (1 - 4) mod 6 = 3 steps
    b = seg(p, 0.25, 0.55)
    if b > 0:
        start, steps = 4, 3
        pts = []
        for j in range(int(40 * b) + 1):
            ang = -math.pi / 2 + (start + steps * j / 40) * math.tau / 6
            pts.append((cx + (R - 62) * math.cos(ang), cy + (R - 62) * math.sin(ang)))
        if len(pts) > 1:
            d.line(pts, fill=FG, width=5)
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            ang = math.atan2(y2 - y1, x2 - x1)
            tip = [(x2 + 16 * math.cos(ang), y2 + 16 * math.sin(ang)),
                   (x2 + 12 * math.cos(ang + 2.3), y2 + 12 * math.sin(ang + 2.3)),
                   (x2 + 12 * math.cos(ang - 2.3), y2 + 12 * math.sin(ang - 2.3))]
            d.polygon(tip, fill=FG)
        text(d, (cx, cy + 40), f"+{round(steps * b)}" if b < 1 else "+3", 30, GOLD, bold=True, anchor="mm")
    x = 680
    rows = [
        ("Number the colours 0 to 5.", FG, False, 0.2),
        ("steps = (target - current) mod 6", GOLD, True, 0.3),
        ("blue 4 -> orange 1:  (1 - 4) mod 6 = 3", FG, False, 0.45),
        ("If that gives 0, it's the same colour,", FG, False, 0.65),
        ("so the robot goes a full lap: 6.", GOLD, False, 0.72),
    ]
    for i, (s, c, mono, t0) in enumerate(rows):
        text(d, (x, 170 + i * 70), s, 28, fade(c, ease(seg(p, t0, t0 + 0.1))), mono=mono, bold=c is GOLD)


CODE = [
    "const string Colors = \"roygbv\";",
    "",
    "long total = 0;",
    "var at = 0;                              // start on red",
    "foreach (var c in program)",
    "{",
    "    var target = Colors.IndexOf(c);",
    "    var step = (target - at + 6) % 6;",
    "    if (step == 0) step = 6;             // same colour: full lap",
    "    total += step;",
    "    at = target;",
    "}",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The core loop in C#", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 140), CODE, size=24, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), f"Real input: one line of {len(problem):,} instructions", 30, FG)
    # a strip of the start of the program
    for i, ch in enumerate(problem[:56]):
        text(d, (80 + i * 20, 152), ch, 24, fade(COLORS[ch], seg(p, 0, 0.15)), mono=True, bold=True)
    text(d, (80 + 56 * 20 + 6, 152), "...", 24, DIM, mono=True)
    c = Counter(problem_hops)
    items = [(f"+{k}", c[k]) for k in range(1, 7)]
    text(d, (80, 200), "How long each hop was", 24, DIM)
    bar_chart(d, (80, 240, 1100, 620), items, p=seg(p, 0.15, 0.6), colors=[GREEN] * 5 + [GOLD])
    if p > 0.65:
        text(d, (W / 2, 665), f"Add them all up: {answer:,}", 36, fade(GOLD, ease(seg(p, 0.65, 0.85))),
             bold=True, anchor="mm")


scenes = [
    Scene("Day two of Advent of Code twenty twenty six: Fulminating Farmland. "
          "A farm robot follows a long trail of coloured waypoints, and we need to work out how far it travels.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("The waypoints repeat red, orange, yellow, green, blue, violet, over and over, and the robot starts on red. "
          "Its program is a list of colours. Each one sends it forward to the very next waypoint of that colour, "
          "so if it's already on that colour, it has to go a whole lap of six.",
          puzzle_scene, pad=0.8),
    Scene("Here's the example program, O B B V B. One step to orange, three to blue, a full six to the next blue, "
          "one to violet, and five back round to blue. That's a total of 16.",
          walk_scene, pad=1.0),
    Scene("To compute each hop, number the colours zero to five. The distance is the target minus the current "
          "position, modulo six. The only catch is a result of zero: that means the same colour, "
          "so the robot travels six instead.",
          wheel_scene),
    Scene("In C#, that's one loop. Look up the target colour, take the difference modulo six, bump a zero up to six, "
          "add it to the total, and move the robot there.",
          code_scene),
    Scene(f"The real program is a single line of {len(problem)} instructions. Hops of every length show up, "
          f"and the full laps of six are actually the most common. Adding them all up gives {answer}.",
          real_scene),
    Scene("In part two we may shuffle the program. Before every move, the robot takes the remaining instruction "
          "that sends it furthest: its own colour for a full lap, then the colour just behind it, and so on. "
          "R Y B R Y B becomes R R B B Y Y, for a total of 32.",
          greedy_scene, pad=0.8),
    Scene(f"Part one is {answer}, and part two is {answer2}. That's day two!",
          lambda img, d, p: two_answers(d, p)),
]

if __name__ == "__main__":
    out = ROOT / "Day02/video/Day02.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            snapshot(s, 0.9, out.parent / "build" / f"snap{i}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
