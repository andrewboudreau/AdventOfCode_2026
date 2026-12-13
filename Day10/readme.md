# Day 10: Icy Expanse

[Puzzle Link](https://adventofcode.com/2026/day/10) · [Visualization](visualize.html) · [Video](video/Day10.mp4)

## Problem

The input is a set of small grid mazes ("regions") separated by blank lines. Each region has walls, open floor, some robots and some shelters. One instruction moves one robot one tile up, down, left or right; robots can't walk through walls or share a tile. For each region, find the fewest instructions that leave every robot in its own shelter.

### Part 1
Multiply together the per-region minimum instruction counts.

### Part 2
Now every instruction is broadcast to all robots in the region at once. Each robot moves if it can and stays put if a wall is in the way. A robot sitting in a shelter still obeys any instruction it can follow, so it may have to come back later. Find the fewest broadcasts that get every robot onto a shelter at the same moment, and multiply the region minimums again.

## Solution

Two building blocks:

1. **Breadth-first search** from each robot gives its exact step distance to every shelter.
2. **Min-cost assignment**: pair robots with distinct shelters so the total distance is as small as possible. With at most a dozen or so shelters per region, a DP over the bitmask of shelters already used is plenty.

```csharp
var cost = Robots.Select(robot =>
{
    var dist = Map.Distances(robot, ch => ch != '#');   // BFS, -1 = unreachable
    return Shelters.Select(s => dist[s.R, s.C] < 0 ? Inf : dist[s.R, s.C]).ToArray();
}).ToArray();

// best[mask] = cheapest way to put robots 0..k-1 (k = bits in mask) into exactly the shelters in mask
for (var mask = 0; mask < 1 << m; mask++)
{
    var i = int.PopCount(mask);
    if (best[mask] >= Inf || i >= n) continue;
    for (var j = 0; j < m; j++)
        if ((mask & (1 << j)) == 0)
            best[mask | 1 << j] = Math.Min(best[mask | 1 << j], best[mask] + cost[i][j]);
}
```

**Why robots blocking each other doesn't matter:** the assignment total is a lower bound (each move changes it by at most one). It's also achievable. Walk a robot along its shortest path; if another robot is in the way, swap their target shelters and carry on with the blocking robot. The blocker is one step closer to the target, so the total never goes up. Robots are interchangeable, so the swap is free.

In the actual input every robot sits in its own walled-off compartment with exactly one shelter, so the answer is just the sum of each robot's BFS distance. The general version above costs almost nothing extra and is ready for a Part 2 twist.

The answer for the real input is about 4·10<sup>10</sup>, so the product is a `long`.

### Part 2: search over all robots at once

Each robot becomes a tiny automaton: its states are the tiles of its compartment, and each of U/D/L/R moves it (or leaves it in place at a wall). We need the shortest instruction word that leaves *every* automaton on a shelter at once. That's a BFS over joint states (one position per robot). With 12 robots of 17 tiles each, though, there are up to 17<sup>12</sup> ≈ 6·10<sup>14</sup> joint states. A plain BFS was still searching at depth 21 after 26 million states.

The fix is an exact lower bound. For every **pair** of robots, a backward BFS over that pair's joint states (at most 1151² for the biggest maze) gives the exact number of broadcasts the two of them alone would need from any position. A full state can't finish faster than its worst pair, so `h(state) = max over pairs` is admissible. The search is then a BFS that only keeps states with `depth + h ≤ limit`. It starts with `limit = h(start)` and raises the limit by one whenever the bounded search runs dry. The first goal found is optimal.

```csharp
int Bound(int[] pos)
{
    var h = 0;
    foreach (var (a, b, dist) in pairs)
        h = Math.Max(h, dist[pos[a] * robots[b].Size + pos[b]]);   // (unreachable handled separately)
    return h;
}
...
if (depth + 1 + Bound(next) > limit) continue;   // can't finish in time: prune
```

With the pair bounds the whole real input takes well under a second. The 12-robot region only expands about a thousand states. The joint state is packed into a `long` (mixed radix, one digit per robot). Robots never collide here because each one is alone in its compartment (the code checks this).

Checked independently: a Python plain BFS gives the same 26, 30, 68 and 554 for the four smaller regions. For the 12-robot region, the same pruned search with single-robot bounds and with triple bounds agrees on 24.

## Visualization

[`visualize.html`](visualize.html) takes the regions one at a time. For each robot a green BFS wavefront floods out layer by layer until it reaches a shelter. Then the shortest path is traced in gold and the robot walks it. The side panel keeps a running product of the finished region totals. Click a region to jump to it. Switch the **Part** selector to *Part 2* (or open `visualize.html#part2`) to watch the shortest broadcast sequence play out. All robots move together, leaving trails, and the instruction string scrolls along in the side panel. Robots light up gold while they're standing on a shelter.

## Video

[`video/Day10.mp4`](video/Day10.mp4) is a narrated walkthrough, generated by [`video/make_video.py`](video/make_video.py).

## Answers
- Part 1: `40609382400`
- Part 2: `705219840`
