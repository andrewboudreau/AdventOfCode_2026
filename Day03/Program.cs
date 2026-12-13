// Day 3: Foggy Forest
// https://adventofcode.com/2026/day/3
//
// Part 1: count axis-aligned squares (any size >= 1) whose four corners are all
// trees. Every such square is identified by its top-left corner (r, c) and its
// side length k, so try every tree as a top-left corner and every k that still
// fits on the map, and check the other three corners.
//
// Part 2: squares may be rotated. A square on grid points is fixed by one corner A
// and one edge vector v = (dx, dy); the other corners are A + v, A + v + p and A + p,
// where p = (-dy, dx) is v turned 90 degrees. Of a square's four edge vectors
// (v turned 0, 90, 180, 270 degrees) exactly one has dx > 0 and dy >= 0, so
// demanding that picks each square exactly once. Try every ordered pair of trees
// (A, B) with B - A in that quarter, and look up the remaining two corners.

var map = ReadLines().Where(l => l.Length > 0).ToArray();
int rows = map.Length, cols = map.Max(l => l.Length);

bool Tree(int r, int c) => r >= 0 && c >= 0 && r < rows && c < map[r].Length && map[r][c] == '#';

// ---------------------------------------------------------------- Part 1
long squares = 0;
var bySize = new SortedDictionary<int, long>();    // side length -> count (for the summary)

for (var r = 0; r < rows; r++)
    for (var c = 0; c < map[r].Length; c++)
    {
        if (!Tree(r, c)) continue;                  // top-left corner
        for (var k = 1; r + k < rows && c + k < cols; k++)
            if (Tree(r, c + k) && Tree(r + k, c) && Tree(r + k, c + k))
            {
                squares++;
                bySize[k] = bySize.GetValueOrDefault(k) + 1;
            }
    }

var trees = Enumerable.Range(0, rows)
    .SelectMany(r => Enumerable.Range(0, map[r].Length).Where(c => map[r][c] == '#').Select(c => (X: c, Y: r)))
    .ToList();

Console.WriteLine($"  {rows}x{cols} map, {trees.Count} trees");
foreach (var (k, n) in bySize.Take(10))
    Console.WriteLine($"  side {k,3}: {n} squares");
if (bySize.Count > 10) Console.WriteLine($"  ... {bySize.Count} different sizes in total");

squares.ToConsole(x => $"Part 1: {x}");

// ---------------------------------------------------------------- Part 2
// x = column, y = row (pointing down); the 90-degree turn just has to be consistent.
long anyRotation = 0, tilted = 0;
foreach (var a in trees)
    foreach (var b in trees)
    {
        int dx = b.X - a.X, dy = b.Y - a.Y;
        if (dx <= 0 || dy < 0) continue;            // one canonical edge per square
        if (Tree(a.Y + dx, a.X - dy) && Tree(b.Y + dx, b.X - dy))
        {
            anyRotation++;
            if (dy != 0) tilted++;
        }
    }

Console.WriteLine($"  {anyRotation - tilted} grid-aligned + {tilted} rotated");
anyRotation.ToConsole(x => $"Part 2: {x}");
