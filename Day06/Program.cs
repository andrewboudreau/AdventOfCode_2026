// Day 6: Obscured Airfield
// https://adventofcode.com/2026/day/6
//
// The lights form an N x N grid, but we only get the wiring (an undirected
// graph). Rebuild the grid layout from graph distances, then read off the
// light in the middle.
//
// In a grid graph the shortest-path distance between two lights is their
// Manhattan distance. Corners are the only lights with exactly 2 wires. Put
// corner A at (0,0) and pick a corner B that is N-1 steps away (an adjacent
// corner, so B sits at (0,N-1)). Then for any light at (r,c):
//     distA = r + c
//     distB = r + (N-1-c)
// which solves to r = (distA + distB - (N-1)) / 2, c = (distA - distB + (N-1)) / 2.

using System.Runtime.InteropServices;

// --- parse: "5-7,6,2" -> light 5 is wired to 7, 6 and 2 (undirected)
Dictionary<int, HashSet<int>> wires = [];
void Connect(int a, int b)
{
    (CollectionsMarshal.GetValueRefOrAddDefault(wires, a, out _) ??= []).Add(b);
    (CollectionsMarshal.GetValueRefOrAddDefault(wires, b, out _) ??= []).Add(a);
}

foreach (var line in ReadLines())
{
    var (id, rest) = line.Split('-');
    foreach (var other in rest.Split(','))
        Connect(int.Parse(id), int.Parse(other));
}

int n = (int)Math.Round(Math.Sqrt(wires.Count));
if (n * n != wires.Count)
    throw new InvalidOperationException($"{wires.Count} lights is not a square grid");

// --- breadth-first search: number of wires from `start` to every light
Dictionary<int, int> Distances(int start)
{
    var dist = new Dictionary<int, int> { [start] = 0 };
    var queue = new Queue<int>([start]);
    while (queue.TryDequeue(out var cur))
        foreach (var next in wires[cur])
            if (dist.TryAdd(next, dist[cur] + 1))
                queue.Enqueue(next);
    return dist;
}

var corners = wires.Where(kv => kv.Value.Count == 2).Select(kv => kv.Key).ToList();
var cornerA = corners[0];
var fromA = Distances(cornerA);
var cornerB = corners.First(c => fromA[c] == n - 1);
var fromB = Distances(cornerB);

// --- place every light on the grid
var grid = new int[n, n];
var placed = new Dictionary<int, (int R, int C)>();
foreach (var id in wires.Keys)
{
    int r = (fromA[id] + fromB[id] - (n - 1)) / 2;
    int c = (fromA[id] - fromB[id] + (n - 1)) / 2;
    if (grid[r, c] != 0) throw new InvalidOperationException($"two lights at ({r},{c})");
    grid[r, c] = id;
    placed[id] = (r, c);
}

// sanity check: every wire must join two orthogonally adjacent cells
foreach (var (a, others) in wires)
    foreach (var b in others)
        if (Math.Abs(placed[a].R - placed[b].R) + Math.Abs(placed[a].C - placed[b].C) != 1)
            throw new InvalidOperationException($"wire {a}-{b} is not between neighbours");

Console.WriteLine($"  {wires.Count} lights, {n} x {n} grid, corners {string.Join(", ", corners)}");

grid[n / 2, n / 2].ToConsole(x => $"Part 1: {x}");

// --- Part 2: orient the grid so lights 1, 2, 3 land on given coordinates.
// Our (row, col) layout is correct up to rotation/reflection (and the real
// spacing), so the true position is an affine map  P = P1 + M * (g - g1)
// with M a 2x2 integer matrix. Two difference vectors pin M down:
//     M * [g2-g1 | g3-g1] = [P2-P1 | P3-P1]   =>   M = Q * D^-1
// The example (a 3x3 grid) uses its own anchor coordinates and asks for light 7.
var (anchors, target) = n == 3
    ? (new (long X, long Y)[] { (11, 20), (10, 22), (12, 20) }, 7)
    : (new (long X, long Y)[] { (47, 30), (29, 59), (56, 35) }, 2026);

var (g1, g2, g3) = (placed[1], placed[2], placed[3]);
long d11 = g2.R - g1.R, d21 = g2.C - g1.C;          // D = [g2-g1 | g3-g1]
long d12 = g3.R - g1.R, d22 = g3.C - g1.C;
long q11 = anchors[1].X - anchors[0].X, q21 = anchors[1].Y - anchors[0].Y;   // Q = [P2-P1 | P3-P1]
long q12 = anchors[2].X - anchors[0].X, q22 = anchors[2].Y - anchors[0].Y;
long det = d11 * d22 - d12 * d21;
if (det == 0) throw new InvalidOperationException("lights 1, 2, 3 are in a line");

// M = Q * adj(D) / det(D), which must come out as whole numbers
long Div(long v) => v % det == 0 ? v / det : throw new InvalidOperationException("anchors don't fit a grid");
long m11 = Div(q11 * d22 - q12 * d21), m12 = Div(-q11 * d12 + q12 * d11);
long m21 = Div(q21 * d22 - q22 * d21), m22 = Div(-q21 * d12 + q22 * d11);

// M must be a rotation/reflection scaled by the light spacing: orthogonal columns of equal length
if (m11 * m12 + m21 * m22 != 0 || m11 * m11 + m21 * m21 != m12 * m12 + m22 * m22)
    throw new InvalidOperationException("anchors would bend the grid");

var (tr, tc) = (placed[target].R - g1.R, placed[target].C - g1.C);
var p2 = (X: anchors[0].X + m11 * tr + m12 * tc, Y: anchors[0].Y + m21 * tr + m22 * tc);
Console.WriteLine($"  orientation matrix [[{m11},{m12}],[{m21},{m22}]], light {target} at grid ({placed[target].R},{placed[target].C})");

p2.ToConsole(p => $"Part 2: {p.X},{p.Y}");
