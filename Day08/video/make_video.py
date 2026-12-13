"""Day 8 explainer video. Run from repo root: python Day08/video/make_video.py [--preview|--snap]"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "video"))
from aocvideo import *  # noqa: E402,F403

DAY, TITLE = 8, "Word Pass"


def parse(path):
    vals = dict(l.split(":", 1) for l in read_input(path) if ":" in l)
    return vals["Seed"].strip(), int(vals["Password start"]), int(vals["Password length"])


def grow(seed, need):
    """Same algorithm as Program.cs; returns the full string and the length after each step."""
    s, lens, n = list(seed), [len(seed)], 0
    while len(s) < need:
        n += 1
        s += s[n - 1:2 * n - 1][::-1]
        lens.append(len(s))
    return "".join(s), lens


ex_seed, ex_start, ex_len = parse(ROOT / "Day08/sample.txt")
ex_full, ex_lens = grow(ex_seed, ex_start - 1 + ex_len)
re_seed, re_start, re_len = parse(ROOT / "Day08/problem.txt")
re_full, re_lens = grow(re_seed, re_start - 1 + re_len)
ex_pw = ex_full[ex_start - 1:ex_start - 1 + ex_len]
re_pw = re_full[re_start - 1:re_start - 1 + re_len]


def tile(d, x, y, s, ch, fill, txt=BG):
    d.rounded_rectangle((x, y, x + s - 4, y + s - 4), radius=max(2, s // 8), fill=fill)
    if s >= 14:
        text(d, (x + (s - 4) / 2, y + (s - 4) / 2), ch, int(s * 0.58), txt, mono=True, anchor="mm")


def strip(d, origin, full, cur, cell, cols, src=None, fill_fn=None):
    """Draw the first `cur` letters of `full` as wrapping tiles; returns xy(i) function."""
    ox, oy = origin

    def xy(i):
        return ox + (i % cols) * cell, oy + (i // cols) * cell

    for i in range(cur):
        x, y = xy(i)
        if fill_fn:
            fill, txt = fill_fn(i)
        elif src and src[0] <= i <= src[1]:
            fill, txt = GOLD, BG
        else:
            fill, txt = (PANEL if i < len(ex_seed) else (30, 70, 30)), FG
        tile(d, x, y, cell, full[i], fill, txt)
    return xy


def rule_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 95), "The input", 28, GREEN)
    code_block(d, (80, 140), read_input(ROOT / "Day08/sample.txt")[:3], size=28, reveal=seg(p, 0, 0.2), width=430)
    a = ease(seg(p, 0.2, 0.4))
    text(d, (580, 95), "The rule, on step N", 28, fade(GREEN, a))
    paragraph(d, (580, 145), "Take the N letters that start at letter N, reverse them, and add them to the end.",
              28, fade(FG, a), max_w=620)
    # A worked step 3: abcdeacb -> append "edc"
    b = ease(seg(p, 0.45, 0.6))
    text(d, (80, 345), "Example, step 3:", 28, fade(FG, b))
    word, cell, ox, oy = "abcdeacb", 64, 80, 400
    for i, ch in enumerate(word):
        fill = GOLD if 2 <= i <= 4 and p > 0.55 else PANEL
        if b > 0:
            tile(d, ox + i * cell, oy, cell, ch, fade(fill, b), BG if fill == GOLD else fade(FG, b))
    if p > 0.55:
        text(d, (ox + 3.5 * cell - 2, oy + cell + 30), "letters 3, 4, 5", 24, GOLD, anchor="mm")
    for j, ch in enumerate("edc"):
        a2 = ease(seg(p, 0.62 + j * 0.08, 0.72 + j * 0.08))
        if a2 > 0:
            tile(d, ox + (8 + j) * cell, oy, cell, ch, fade(GREEN, a2), BG)
    if p > 0.85:
        text(d, (ox + 9.5 * cell - 2, oy + cell + 30), "reversed", 24, GREEN, anchor="mm")


def grow_scene(img, d, p):
    header(d, DAY, TITLE)
    steps = len(ex_lens) - 1
    q = seg(p, 0.03, 0.95) * steps
    k = min(steps, int(q))
    f = q - k if k < steps else 0
    cell, cols, ox, oy = 46, 24, 88, 210
    cur = ex_lens[k]
    n = k + 1
    src = (n - 1, 2 * n - 2) if k < steps else None
    label = f"Step {n}: letters {n}..{2 * n - 1}, reversed" if k < steps else f"After {steps} steps"
    text(d, (80, 95), label, 34, GOLD if k < steps else GREEN)
    text(d, (80, 145), f"length {cur if k < steps else len(ex_full)}", 26, DIM)
    # ghost tiles for letters still to come, with the password target outlined in blue
    for i in range(cur, len(ex_full)):
        x, y = ox + (i % cols) * cell, oy + (i // cols) * cell
        d.rounded_rectangle((x, y, x + cell - 4, y + cell - 4), radius=5, outline=PANEL, width=2)
    for i in range(ex_start - 1, ex_start - 1 + ex_len):
        x, y = ox + (i % cols) * cell, oy + (i // cols) * cell
        d.rounded_rectangle((x - 2, y - 2, x + cell - 2, y + cell - 2), radius=6, outline=BLUE, width=2)
    text(d, (ox, oy + 3 * cell + 30), "blue = where the password will be", 24, BLUE)
    xy = strip(d, (ox, oy), ex_full, cur, cell, cols, src)
    if k < steps:
        for j in range(n):
            a = clamp((f - j / n * 0.5) / 0.5)
            if a <= 0:
                continue
            si, di = 2 * n - 2 - j, cur + j
            (sx, sy), (dx, dy) = xy(si), xy(di)
            e = ease(a)
            x = lerp(sx, dx, e)
            y = lerp(sy, dy, e) - math.sin(e * math.pi) * 90
            tile(d, int(x), int(y), cell, ex_full[di], GREEN)


def read_scene(img, d, p):
    header(d, DAY, TITLE)
    cell, cols, ox, oy = 46, 24, 88, 210
    p0, p1 = ex_start - 1, ex_start - 1 + ex_len - 1
    a = ease(seg(p, 0.15, 0.4))

    def fill_fn(i):
        if p0 <= i <= p1:
            return mix(PANEL, GOLD, a), (BG if a > 0.5 else FG)
        return PANEL, FG

    text(d, (80, 95), f"{len(ex_full)} letters: enough to reach letter {p1 + 1}", 34, GREEN)
    strip(d, (ox, oy), ex_full, len(ex_full), cell, cols, fill_fn=fill_fn)
    if p > 0.45:
        b = ease(seg(p, 0.45, 0.7))
        text(d, (W / 2, 470), f"letters {ex_start}..{p1 + 1}", 30, fade(FG, b), anchor="mm")
        text(d, (W / 2, 550), ex_pw, 72, fade(GOLD, b), mono=True, bold=True, anchor="mm")


CODE = [
    "static string Grow(string seed, long minLength)",
    "{",
    "    var sb = new StringBuilder(seed);",
    "    for (var n = 1; sb.Length < minLength; n++)",
    "        // letters n..2n-1 are indices n-1..2n-2",
    "        for (var i = 2 * n - 2; i >= n - 1; i--)",
    "            sb.Append(sb[i]);      // backwards = reversed",
    "    return sb.ToString();",
    "}",
    "",
    "Grow(seed, start - 1 + length).Substring(start - 1, length)",
]


def code_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), "The solution in C#", 30, GREEN)
    hl = min(len(CODE) - 1, int(seg(p, 0.25, 1.0) * len(CODE))) if p > 0.25 else None
    code_block(d, (80, 140), CODE, size=26, reveal=seg(p, 0, 0.25), highlight=hl, width=1120)


def real_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 90), f"Real input: seed {re_seed}, password at {re_start}..{re_start + re_len - 1}", 30, FG)
    steps = len(re_lens) - 1
    k = min(steps, int(seg(p, 0.05, 0.7) * steps))
    cur = re_lens[k]
    text(d, (80, 135), f"step {k} of {steps}   length {cur}", 26, DIM)
    cell, cols, ox, oy = 18, 64, 64, 185
    p0, p1 = re_start - 1, re_start - 1 + re_len - 1
    for i in range(len(re_full)):
        x, y = ox + (i % cols) * cell, oy + (i // cols) * cell
        if i < cur:
            if p0 <= i <= p1 and k == steps:
                fill = GOLD
            elif i < len(re_seed):
                fill = BLUE
            else:
                fill = GREEN if i >= re_lens[max(0, k - 1)] and k < steps else (30, 90, 30)
            d.rectangle((x, y, x + cell - 3, y + cell - 3), fill=fill)
        elif p0 <= i <= p1:
            d.rectangle((x, y, x + cell - 3, y + cell - 3), outline=BLUE, width=1)
    if k == steps:
        a = ease(seg(p, 0.72, 0.9))
        text(d, (W / 2, 650), f"letters {re_start}..{p1 + 1} (gold) = {re_pw}", 34, fade(GOLD, a), mono=True,
             anchor="mm")


SHIFT = 100_000_000_000_000


def chain(seed, p):
    """Part 2: follow index p back to the seed. Returns [(index, step that wrote it or 0)]."""
    out = []
    while p >= len(seed):
        m = p - len(seed)
        n = (math.isqrt(8 * m + 1) - 1) // 2 + 1
        j = m - (n - 1) * n // 2
        out.append((p, n))
        p = 2 * n - 2 - j
    out.append((p, 0))
    return out


re_chains = [chain(re_seed, re_start + SHIFT - 1 + k) for k in range(re_len)]
re_pw2 = "".join(re_seed[c[-1][0]] for c in re_chains)
assert re_pw2 == "pfvdqgbcpfvdqqfb"
assert "".join(re_seed[chain(re_seed, i)[-1][0]] for i in range(len(re_full))) == re_full


def part2_scene(img, d, p):
    header(d, DAY, TITLE)
    text(d, (80, 85), "Part 2: start + 100,000,000,000,000", 32, GOLD)
    x0, x1, ay = 80, 1200, 470
    lg = math.log10(re_start + SHIFT + re_len)

    def X(i):
        return x0 + math.log10(i + 1) / lg * (x1 - x0)

    d.line((x0, ay, x1, ay), fill=DIM, width=2)
    for e in range(0, 15, 2):
        x = X(10 ** e - 1)
        d.line((x, ay - 5, x, ay + 5), fill=DIM, width=2)
        text(d, (x, ay + 12), "1" if e == 0 else f"10^{e}", 18, DIM, mono=True, anchor="ma")
    text(d, ((x0 + x1) / 2, ay + 40), "letter position (log scale)", 20, DIM, anchor="ma")
    d.rectangle((x0, ay - 4, X(len(re_seed) - 1) + 3, ay + 4), fill=BLUE)
    c = re_chains[0]
    hops = len(c) - 1
    q = seg(p, 0.08, 0.65) * hops
    for h in range(hops):
        f = clamp(q - h)
        if f <= 0:
            break
        a, b = X(c[h][0]), X(c[h + 1][0])
        r = (a - b) / 2
        hh = min(170, r * 0.7)
        if r > 1:
            d.arc((b, ay - hh, a, ay + hh), 360 - 180 * f, 360, fill=GOLD, width=3)
    shown = min(hops, int(q)) + 1
    for h in range(shown):
        x = X(c[h][0])
        col = BLUE if h == hops else GOLD
        d.ellipse((x - 6, ay - 6, x + 6, ay + 6), fill=col)
        idx, n = c[h]
        label = f"letter {idx + 1:,}" + (f"  written by step {n:,}" if n else f"  = seed '{re_seed[idx]}'")
        text(d, (80, 135 + h * 30), label, 22, col, mono=True)
    # the password fills in
    k = int(seg(p, 0.68, 0.95) * re_len) if p > 0.66 else 0
    bw, by = 54, 590
    bx0 = W / 2 - re_len * (bw + 8) / 2
    for i in range(re_len):
        x = bx0 + i * (bw + 8)
        got = i < max(k, 1 if q >= hops else 0)
        tile(d, x, by, bw, re_pw2[i] if got else "", GOLD if got else PANEL)


def both_answers(img, d, p):
    a = ease(seg(p, 0, 0.3))
    for j, (label, val) in enumerate([("Part 1", re_pw), ("Part 2", re_pw2)]):
        y = H / 2 - 90 + j * 150
        b = ease(seg(p, 0.1 + j * 0.15, 0.4 + j * 0.15))
        text(d, (W / 2, y), label, 34, fade(FG, a), anchor="mm")
        text(d, (W / 2, y + 60), val, 72, fade(GOLD, b), bold=True, mono=True, anchor="mm")
    from aocvideo import _stars
    _stars(d, p)


scenes = [
    Scene("Day eight of Advent of Code twenty twenty six: Word Pass. To get into a neutrino facility, "
          "we need a password that's hidden inside a long string grown from a short seed.",
          lambda img, d, p: title_card(d, DAY, TITLE, p)),
    Scene("The input gives a seed, plus where the password starts and how long it is. "
          "The growing rule is: on step N, take the N letters starting at letter N, flip them around, "
          "and stick them on the end. On step three, letters three to five, c d e, get added as e d c.",
          rule_scene, pad=0.8),
    Scene("Here's the example in motion. Each step copies one more letter than the last, "
          "so the string grows faster and faster. Eleven steps is enough.",
          grow_scene, pad=1.5),
    Scene(f"Now the string is {len(ex_full)} letters long, which covers letters {ex_start} to "
          f"{ex_start + ex_len - 1}. Reading those off gives the example password, d c e a c b e d.",
          read_scene),
    Scene("In C#, a string builder does all the work. Letters never change once they're written, "
          "so we just keep appending reversed slices until the string is long enough, then take a substring.",
          code_scene),
    Scene(f"My real seed has eight letters, and the password starts at letter {re_start}. "
          f"That needs only {len(re_lens) - 1} steps and {len(re_full)} letters, so it runs instantly.",
          real_scene, pad=1.0),
    Scene("Part two moves the password out by one hundred trillion letters, far too many to build. "
          "But every letter is a copy of an earlier one. So we work out which step wrote it, jump back "
          "to where it was copied from, and repeat. Six or seven jumps always land in the seed.",
          part2_scene, pad=1.2),
    Scene("And those are the two passwords, one for each part. That's day eight!",
          both_answers),
]

if __name__ == "__main__":
    out = ROOT / "Day08/video/Day08.mp4"
    if "--snap" in sys.argv:
        (out.parent / "build").mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(scenes):
            snapshot(s, 0.9, out.parent / "build" / f"snap{i}.png")
            if i in (1, 2, 5, 6):
                snapshot(s, 0.5, out.parent / "build" / f"snap{i}_mid.png")
    else:
        render(scenes, out, preview="--preview" in sys.argv)
