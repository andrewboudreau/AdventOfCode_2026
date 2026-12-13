# Day 9: Peaceful Parlor

[Puzzle Link](https://adventofcode.com/2026/day/9) · [Visualization](visualize.html) · [Video](video/Day09.mp4)

## Problem

The input is a grid sketch of a damaged circuit board. Each tile is an obstruction (`#`), an intact trace (`|`, `-`, or one of the corners `F`, `7`, `L`, `J`, like pipe pieces), or a damaged tile (`.`) whose shape is unknown. Every non-obstruction tile is really a trace that connects in exactly two directions. Work out which damaged tiles can only have one possible shape.

### Part 1
Each trace shape has a base print time (2, 3, 5, 7, 11, 13 for `| - F 7 L J`), multiplied by `1 + row + 1000 × column` (counting from 0). Add this up over every intact or deduced trace. Obstructions and tiles that can't be pinned down add nothing.

### Part 2
All the traces together must form one single closed loop. Fill in every damaged tile so that this holds, then add up the print time of the whole board.

## Solution

This is constraint propagation. Each tile keeps a 6-bit set of shapes it could still be: intact traces start with one, damaged tiles start with all six, and obstructions have none. Links go both ways, so for each side of a tile we look at what the neighbour on that side can still do:

- if **no** candidate of the neighbour points back at us (or it's the edge or an obstruction), drop every candidate of ours that points at it;
- if **every** candidate of the neighbour points back at us, drop every candidate of ours that doesn't point at it.

A work queue drives this. Whenever a tile's set shrinks, its four neighbours are queued again, and the loop runs until nothing changes. Tiles left with exactly one shape are counted.

```csharp
while (queue.TryDequeue(out var cell))
{
    var (r, c) = cell;
    var before = dom[r, c];
    if (before == 0) continue;
    var keep = before;
    for (var d = 0; d < 4; d++)
    {
        var (nr, nc) = (r + Dir.Dr[d], c + Dir.Dc[d]);
        var n = nr >= 0 && nr < h && nc >= 0 && nc < w ? dom[nr, nc] : 0;
        var opp = Dir.Opposite(d);
        var mayLink = (n & Shape.WithDir[opp]) != 0;
        var mayNot = n == 0 || (n & ~Shape.WithDir[opp] & Shape.All) != 0;
        if (!mayLink) keep &= ~Shape.WithDir[d];
        if (!mayNot) keep &= Shape.WithDir[d];
    }
    if (keep == before) continue;
    dom[r, c] = keep;
    // ...enqueue the four neighbours
}
```

The total uses `long`, since column factors reach about 139,000 and the real total is in the billions.

**How much deducing counts?** You can reason harder than this, for example by trying each candidate and seeing whether it leads to a contradiction somewhere else on the board. On the larger example, that trial-and-error approach pins down more tiles and gives 2,080,566 instead of the expected 1,853,455. Plain neighbour-by-neighbour propagation reproduces all three example answers (290,521, 50,104 and 1,853,455), so that's the intended rule. On the real input, a weaker version that only uses fully solved neighbours gives the same total as the version above, so the answer doesn't depend on that detail.

### Part 2: the single-loop rule

Part 2 starts from Part 1's result and adds a global rule to the propagation, the same idea used when solving Slitherlink or loop puzzles by hand:

- A link is **forced** when every candidate of a tile uses it. Join tiles along forced links into path pieces with a union-find structure.
- If forced links already close a loop that doesn't include every trace, that's a contradiction.
- For each undecided tile, look at each candidate's links that aren't forced yet. If adding them would join a path piece to itself, the candidate would close an early loop, so remove it. The exception is when the loop would contain every trace, because that's the finished board.

After this rule removes candidates, the local rules run again, and the two alternate until nothing changes. A depth-first search that guesses the tile with the fewest candidates is there as a fallback. In practice no guessing is needed: the loop rule plus local propagation solve all the examples and the real board outright (about 2,000 more changes on the real input). Because every rule only removes impossible shapes, the solution is the only one there is. A separate Python solver confirms this: its search, capped at two solutions, finds exactly one. It also checks that every trace links both ways and that a walk around the loop visits all 19,040 traces. The examples reproduce 662,985 and 2,663,193 (and 50,104 for the small loop).

Extra examples are in `sample2.txt` (the small loop) and `sample3.txt` (the larger board).

## Visualization

[`visualize.html`](visualize.html) replays every change the propagation makes, in queue order. Intact traces are grey-blue, deduced traces turn green with a gold flash, and damaged tiles show stubs on the sides they're already known to connect to. On the small examples each tile also lists the shapes still possible. The panel keeps a running print-time total. In **Part 2** mode (the default) the replay continues past Part 1 with the loop rule. Those deductions show in cyan, and once the board is solved the whole loop is recoloured as a rainbow along its length.

## Video

[`video/Day09.mp4`](video/Day09.mp4) is a narrated walkthrough, generated by [`video/make_video.py`](video/make_video.py).

## Answers
- Part 1: `8072985006`
- Part 2: `8701547557`
