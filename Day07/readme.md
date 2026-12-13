# Day 7: Lava Flows

[Puzzle Link](https://adventofcode.com/2026/day/7) · [Visualization](visualize.html) · [Video](video/Day07.mp4)

## Problem

An emergency shovel is hidden somewhere, and the directions to it are a long list of named 2D locations. Each location is described in one of three ways: at fixed coordinates, as an offset from another location, or as the exact midpoint of two other locations. The list is full of unrelated entries.

### Part 1
Work out the coordinates of the location called `SHOVEL`.

### Part 2
The buried barrel sits under "a giant X". It turns out there is a location literally named `X` in the instructions. Find its coordinates.

## Solution

The obvious approach is to recurse from `SHOVEL`, but the real input has traps: 183 of its 609 names are described more than once, and some descriptions depend on names that are never defined (like the example's `G is +0,-0 from H`). A blind recursion could follow a dead end.

So instead it resolves everything to a **fixpoint**. Sweep the list over and over; any rule whose inputs are already known fills in its location. Stop when a sweep learns nothing new.

```csharp
for (bool progress = true; progress; sweeps++)
{
    progress = false;
    foreach (var rule in rules)
    {
        if (rule.TryResolve(known) is not { } pos) continue;
        if (known.TryGetValue(rule.Name, out var old))
        {
            if (old != pos) throw new InvalidOperationException(...);   // repeats must agree
            continue;
        }
        known[rule.Name] = pos;
        progress = true;
    }
}

known["SHOVEL"].ToConsole(p => $"Part 1: {p.X},{p.Y}");
```

Each line is parsed with one regex into a `Rule` record, and `TryResolve` returns the implied position or `null` if its inputs aren't known yet. Coordinates are `long`, and the code throws if a midpoint ever lands off a whole coordinate.

On the real input, 230 locations can be placed in 13 sweeps (12 of them productive). Every location that is described more than once comes out the same each time, and every midpoint is a whole number, so the answer has no ambiguity. Allowing reverse inference too (working out an offset's source, or a midpoint's other end) places more locations but leaves the `SHOVEL` in the same spot. `SHOVEL`'s derivation tree has 141 locations and is 20 steps deep.

### Part 2

`X is between CPFV and VRTKCV`, but `CPFV` is never defined, and the only other line that mentions it (`RRJ is between CPFV and VRTKCV`) only tells us `X = RRJ`. No amount of sweeping, even with reverse inference, gets there. But every instruction is a **linear equation** in the unknown coordinates, and the same equation holds for x and for y:

| instruction | equation |
|---|---|
| `N is at x,y` | `N = (x, y)` |
| `N is dx,dy from A` | `N - A = (dx, dy)` |
| `N is between A and B` | `2N - A - B = (0, 0)` |

So Part 2 does exact Gaussian elimination over the rationals (a tiny `BigInteger` fraction type), one equation at a time, keeping every pivot row fully reduced. A location is pinned down when its row mentions nothing but itself:

```csharp
foreach (var rule in rules)
{
    var eq = rule.ToEquation();
    foreach (var v in eq.Terms.Keys.ToList())                 // remove known pivots
        if (pivots.TryGetValue(v, out var row) && eq.Terms.TryGetValue(v, out var f))
            eq.SubtractScaled(row, f);
    if (eq.Terms.Count == 0) { /* redundant: check 0 = 0 */ continue; }
    var pivot = eq.Terms.Keys.First();
    eq.Scale(Q.One / eq.Terms[pivot]);
    foreach (var other in pivots.Values)                       // keep fully reduced
        if (other.Terms.TryGetValue(pivot, out var g)) other.SubtractScaled(eq, g);
    pivots[pivot] = eq;
}
```

All 804 equations turn out to be independent (902 unknowns, counting names that are referenced but never defined), and 607 locations are pinned down, X among them. Pinning X takes almost the whole system: the unique combination of instructions that yields X uses 613 of the 804 lines, with weights like 1/8 and 1/16 from nested midpoints. The program also checks that the linear solve agrees with Part 1's sweep on all 230 swept locations. A separate exact solve in Python with sympy's rational RREF gives the same `X`.

I also checked the other reading of the hint, that the located points might draw an X shape on the map. They don't, and `X` is the only name in the file that uses the letter X, so the named location is clearly what's meant.

## Visualization

[`visualize.html`](visualize.html) replays the sweeps rule by rule. Each newly located place appears on a map (green = fixed, blue = offset, purple = midpoint) with a line back to where it came from, and the side panel streams the instructions being checked. When the sweeps settle, the chain of instructions leading to the `SHOVEL` is traced in gold. Part 2 then feeds the instructions one at a time into the elimination. Each location appears the moment the equations so far pin it down (dark green = already found in Part 1, cyan = only reachable by algebra), until the red X lights up.

## Video

[`video/Day07.mp4`](video/Day07.mp4) is a narrated walkthrough, generated by [`video/make_video.py`](video/make_video.py).

## Answers
- Part 1: `10353,11370`
- Part 2: `12465,15292`
