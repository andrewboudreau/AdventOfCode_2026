"""Day 1 explainer video. Run from repo root: python Day01/video/make_video.py [--preview]"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403

DAY, TITLE = 1, "Dusty Shed"
sample = [int(x) for x in read_input(ROOT / "Day01/sample.txt") if x]
problem = [int(x) for x in read_input(ROOT / "Day01/problem.txt") if x]


def tally_scene(img, d, p):
    header(d, DAY, TITLE)
    k = int(ease(seg(p, 0.05, 0.85)) * len(sample))
    # the list on the left, consumed one by one
    text(d, (60, 90), "input", 24, DIM)
    for i, v in enumerate(sample):
        col, row = divmod(i, 11)
        x, y = 60 + col * 90, 130 + row * 50
        c = DIM if i < k else FG
        if i == k:
            c = GOLD
        text(d, (x, y), v, 30, c, mono=True)
    # live tally on the right
    counts = Counter(sample[:k])
    order = sorted(set(sample))
    text(d, (330, 90), "tally", 24, DIM)
    items = [(str(v), counts.get(v, 0)) for v in order]
    mx = max(Counter(sample).values())
    for i, (lbl, v) in enumerate(items):
        y = 140 + i * 72
        text(d, (430, y + 22), lbl, 30, FG, mono=True, anchor="rm")
        for j in range(v):
            d.rounded_rectangle((450 + j * 64, y, 450 + j * 64 + 54, y + 46), radius=6,
                                fill=PALETTE[order.index(int(lbl)) % len(PALETTE)])
        if v:
            text(d, (450 + mx * 64 + 20, y + 22), f"x{v}", 28, FG, anchor="lm")


def top3_scene(img, d, p):
    header(d, DAY, TITLE)
    c = Counter(sample).most_common()
    items = [(str(k), v) for k, v in c]
    hl = {0, 1, 2} if p > 0.35 else None
    bar_chart(d, (80, 110, 900, 520), items, p=seg(p, 0, 0.3), colors=[GOLD] * len(items), highlight=hl)
    if p > 0.45:
        a = ease(seg(p, 0.45, 0.7))
        ids = [k for k, _ in c[:3]]
        text(d, (W / 2, 590), " x ".join(map(str, ids)) + " =", 44, fade(FG, a), mono=True, anchor="mm")
        text(d, (W / 2, 655), f"{ids[0] * ids[1] * ids[2]}", 56, fade(GOLD, ease(seg(p, 0.6, 0.85))),
             mono=True, bold=True, anchor="mm")


CODE = [
    "var counts = ReadLines()",
    "    .Select(int.Parse)          // \"57\" -> 57",
    "    .CountBy(id => id)          // (57, 6), (43, 5) ...",
    "    .OrderByDescending(kv => kv.Value)",
    "    .ToList();",
    "",
    "var most  = counts.Take(3);      // Part 1",
    "var least = counts.TakeLast(3);  // Part 2",
    "",
    "Product(most);   // 57 x 43 x 76",
    "Product(least);  // 78 x 45 x 55",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 100), "The whole solution in C#", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 160), CODE, size=26, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    c = Counter(problem).most_common(12)
    text(d, (80, 95), f"Real input: {len(problem):,} IDs, {len(set(problem)):,} distinct", 30, FG)
    bar_chart(d, (80, 150, 1150, 640), [(str(k), v) for k, v in c], p=seg(p, 0.05, 0.5),
              colors=[GOLD] * 3 + [GREEN] * 9, highlight={0, 1, 2} if p > 0.55 else None)


ids = [k for k, _ in Counter(problem).most_common(3)]
answer = ids[0] * ids[1] * ids[2]
low = [k for k, _ in Counter(problem).most_common()[-3:]]
answer2 = low[0] * low[1] * low[2]


def part2_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "Part 2: the three LEAST common IDs", 30, CYAN)
    c = Counter(sample).most_common()
    items = [(str(k), v) for k, v in c]
    n = len(items)
    hl = {n - 3, n - 2, n - 1} if p > 0.3 else None
    bar_chart(d, (80, 150, 900, 520), items, p=seg(p, 0, 0.25), colors=[CYAN] * n, highlight=hl)
    if p > 0.4:
        a = ease(seg(p, 0.4, 0.6))
        lo = [k for k, _ in c[-3:]]
        text(d, (W / 2, 590), " x ".join(map(str, lo)) + " =", 44, fade(FG, a), mono=True, anchor="mm")
        text(d, (W / 2, 655), f"{lo[0] * lo[1] * lo[2]}", 56, fade(CYAN, ease(seg(p, 0.55, 0.8))),
             mono=True, bold=True, anchor="mm")


def final_card(img, d, p):
    a = ease(seg(p, 0, 0.3))
    text(d, (W / 2, 170), "Day 1 answers", 40, fade(FG, a), anchor="mm")
    text(d, (W / 2, 270), "Part 1", 30, fade(DIM, a), anchor="mm")
    text(d, (W / 2, 330), f"{answer}", 72, fade(GOLD, ease(seg(p, 0.1, 0.4))), bold=True, mono=True, anchor="mm")
    text(d, (W / 2, 440), "Part 2", 30, fade(DIM, ease(seg(p, 0.3, 0.5))), anchor="mm")
    text(d, (W / 2, 500), f"{answer2}", 72, fade(CYAN, ease(seg(p, 0.4, 0.7))), bold=True, mono=True, anchor="mm")
    text(d, (W / 2, 600), f"{ids[0]} x {ids[1]} x {ids[2]}   |   {low[0]} x {low[1]} x {low[2]}", 26,
         fade(DIM, ease(seg(p, 0.5, 0.8))), mono=True, anchor="mm")

scenes = [
    Scene("Day one of Advent of Code twenty twenty six: Dusty Shed. The elves are loading an old Christmas train, "
          "and they need to find the three most common container IDs in a long list.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("The idea is simple. Walk the list once, and keep a tally of how many times each ID shows up. "
          "In the example, fifty seven keeps appearing, and so do forty three and seventy six.",
          tally_scene, pad=0.8),
    Scene("Then sort the tallies from most to least common, and keep the top three. "
          "Fifty seven, forty three and seventy six. Multiply them together, and you get one hundred eighty six "
          "thousand, two hundred seventy six.",
          top3_scene),
    Scene("Part two flips the question: now we want the three least common IDs. "
          "The tallies are already sorted, so we just take from the other end. "
          "In the example that is forty five, seventy eight and fifty five, for a product of one hundred ninety three "
          "thousand and fifty.",
          part2_scene),
    Scene("In C#, both parts share one LINQ pipeline. Parse each line, use Count By to group and count the IDs, "
          "and sort by count. Take three from the front for part one, take the last three for part two, "
          "and multiply the IDs together.",
          code_scene),
    Scene(f"On the real input there are {len(problem)} IDs. The leaders are {ids[0]}, {ids[1]} and {ids[2]}. "
          "Notice that the second and third place IDs are tied, which is fine, because together they are "
          "still clearly ahead of the rest.",
          real_scene),
    Scene(f"Multiply them, and the answer to part one is {answer:,}. At the other end, {low[2]} and {low[1]} "
          f"appear only once and {low[0]} twice, giving {answer2:,} for part two. That's day one!",
          final_card),
]

if __name__ == "__main__":
    out = ROOT / "Day01/video/Day01.mp4"
    if "--snap" in sys.argv:
        for i, s in enumerate(scenes):
            snapshot(s, 0.9, out.parent / "build" / f"snap{i}.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
