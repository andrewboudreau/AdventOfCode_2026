// Day 10: Icy Expanse
// https://adventofcode.com/2026/day/10
//
// Each region is a maze of paths (.), crystals (#), robots (@) and shelters (S).
// For every region, find the fewest single-step moves that put every robot in
// its own shelter, then multiply those minimums together.
//
// Approach: BFS from every robot gives its distance to every shelter. The answer
// for a region is the cheapest way to pair robots with distinct shelters (a
// min-cost assignment). Robots blocking each other never costs extra moves:
// robots are interchangeable, so if one is in the way, it can simply take over
// the blocked robot's job (see readme). In the real input every robot sits in
// its own walled-off compartment with exactly one shelter, so this boils down
// to "sum of BFS distances", but the general version is barely longer.
//
// Part 2 (broadcast mode): every instruction goes to all robots in the region at
// once; a robot that would hit a wall just stays put. Find the shortest
// instruction sequence that leaves every robot on a shelter at the same moment.
// That's a BFS over the joint state (one position per robot), which is far too
// big to explore blindly with 12 robots, so it is pruned with an exact lower
// bound: for every PAIR of robots, precompute (by backward BFS over the pair's
// joint states) how many broadcasts that pair alone still needs. The largest
// pair bound is admissible, and a bounded BFS that only keeps states with
// depth + bound <= limit, raising the limit until a goal is found, is exact.

var regions = ReadRecords(lines => new Region(lines)).ToList();

long part1 = 1;
foreach (var region in regions)
{
    var best = region.MinTotalMoves();
    Console.WriteLine($"  {region.Robots.Count,2} robots, {region.Width}x{region.Height}: {best} moves");
    part1 *= best;
}

part1.ToConsole(x => $"Part 1: {x}");

long part2 = 1;
foreach (var region in regions)
{
    var best = region.MinBroadcasts();
    Console.WriteLine($"  {region.Robots.Count,2} robots, {region.Width}x{region.Height}: {best} broadcasts");
    part2 *= best;
}

part2.ToConsole(x => $"Part 2: {x}");

/// <summary>
/// One robot's little world for Part 2: the tiles of its compartment, where each
/// direction takes it from each tile, and which tiles are shelters.
/// </summary>
class Robot
{
    public int Size => Shelter.Length;
    public int[,] Next = new int[0, 4];   // Next[tile, dir] (stays put when blocked)
    public bool[] Shelter = [];
    public List<int>[,] Prev = new List<int>[0, 4]; // reverse of Next, for backward BFS
}

class Region
{
    public string[] Map { get; }
    public int Width => Map[0].Length;
    public int Height => Map.Length;
    public List<(int R, int C)> Robots { get; } = [];
    public List<(int R, int C)> Shelters { get; } = [];

    public Region(string[] map)
    {
        Map = map;
        for (var r = 0; r < Height; r++)
            for (var c = 0; c < Width; c++)
                if (map[r][c] == '@') Robots.Add((r, c));
                else if (map[r][c] == 'S') Shelters.Add((r, c));
    }

    static readonly (int DR, int DC)[] Steps = [(-1, 0), (1, 0), (0, -1), (0, 1)];

    bool Open(int r, int c) => r >= 0 && c >= 0 && r < Height && c < Width && Map[r][c] != '#';

    /// <summary>Breadth-first search: steps from start to every tile (-1 = unreachable).</summary>
    public int[,] Distances((int R, int C) start)
    {
        var dist = new int[Height, Width];
        for (var r = 0; r < Height; r++)
            for (var c = 0; c < Width; c++)
                dist[r, c] = -1;

        var queue = new Queue<(int R, int C)>();
        dist[start.R, start.C] = 0;
        queue.Enqueue(start);
        while (queue.TryDequeue(out var p))
        {
            foreach (var (dr, dc) in Steps)
            {
                var (nr, nc) = (p.R + dr, p.C + dc);
                if (Open(nr, nc) && dist[nr, nc] < 0)
                {
                    dist[nr, nc] = dist[p.R, p.C] + 1;
                    queue.Enqueue((nr, nc));
                }
            }
        }
        return dist;
    }

    /// <summary>
    /// Fewest moves to put every robot in a distinct shelter: a min-cost assignment of
    /// robots to shelters, solved with a DP over the set of shelters already taken.
    /// </summary>
    public long MinTotalMoves()
    {
        const long Inf = long.MaxValue / 4;
        var n = Robots.Count;
        var m = Shelters.Count;
        if (m > 20) throw new NotSupportedException("too many shelters for the bitmask DP");

        // cost[i][j] = BFS distance from robot i to shelter j
        var cost = Robots.Select(robot =>
        {
            var dist = Distances(robot);
            return Shelters.Select(s => dist[s.R, s.C] < 0 ? Inf : dist[s.R, s.C]).ToArray();
        }).ToArray();

        // best[mask] = cheapest way to put robots 0..k-1 (k = bits in mask) into exactly the shelters in mask
        var best = new long[1 << m];
        Array.Fill(best, Inf);
        best[0] = 0;
        for (var mask = 0; mask < 1 << m; mask++)
        {
            var i = int.PopCount(mask);
            if (best[mask] >= Inf || i >= n) continue;
            for (var j = 0; j < m; j++)
                if ((mask & (1 << j)) == 0)
                    best[mask | 1 << j] = Math.Min(best[mask | 1 << j], best[mask] + cost[i][j]);
        }

        var answer = Enumerable.Range(0, 1 << m)
            .Where(mask => int.PopCount(mask) == n)
            .Min(mask => best[mask]);
        return answer >= Inf ? throw new InvalidOperationException("no way to shelter every robot") : answer;
    }

    // ------------------------------------------------------------------ Part 2

    /// <summary>Flood-fill the robot's compartment and build its move table (tile 0 = start).</summary>
    Robot BuildRobot((int R, int C) start)
    {
        var tiles = new List<(int R, int C)> { start };
        var index = new Dictionary<(int, int), int> { [start] = 0 };
        for (var i = 0; i < tiles.Count; i++)
            foreach (var (dr, dc) in Steps)
            {
                var n = (tiles[i].R + dr, tiles[i].C + dc);
                if (Open(n.Item1, n.Item2) && index.TryAdd(n, tiles.Count)) tiles.Add(n);
            }
        if (tiles.Count(t => Map[t.R][t.C] == '@') > 1)
            throw new NotSupportedException("two robots share a compartment; broadcast collisions not modelled");

        var robot = new Robot
        {
            Next = new int[tiles.Count, 4],
            Shelter = tiles.Select(t => Map[t.R][t.C] == 'S').ToArray(),
            Prev = new List<int>[tiles.Count, 4],
        };
        for (var t = 0; t < tiles.Count; t++)
            for (var d = 0; d < 4; d++)
                robot.Prev[t, d] = [];
        for (var t = 0; t < tiles.Count; t++)
            for (var d = 0; d < 4; d++)
            {
                var n = (tiles[t].R + Steps[d].DR, tiles[t].C + Steps[d].DC);
                var to = index.TryGetValue(n, out var j) ? j : t;
                robot.Next[t, d] = to;
                robot.Prev[to, d].Add(t);
            }
        return robot;
    }

    /// <summary>
    /// Exact number of broadcasts robots a and b need, from every joint state
    /// (index = posA * b.Size + posB), until both stand on shelters. -1 = never.
    /// </summary>
    static int[] PairDistances(Robot a, Robot b)
    {
        var dist = new int[a.Size * b.Size];
        Array.Fill(dist, -1);
        var queue = new Queue<int>();
        for (var i = 0; i < a.Size; i++)
            for (var j = 0; j < b.Size; j++)
                if (a.Shelter[i] && b.Shelter[j]) { dist[i * b.Size + j] = 0; queue.Enqueue(i * b.Size + j); }

        while (queue.TryDequeue(out var s))
        {
            var (i, j) = (s / b.Size, s % b.Size);
            for (var d = 0; d < 4; d++)
                foreach (var pi in a.Prev[i, d])
                    foreach (var pj in b.Prev[j, d])
                    {
                        var p = pi * b.Size + pj;
                        if (dist[p] < 0) { dist[p] = dist[s] + 1; queue.Enqueue(p); }
                    }
        }
        return dist;
    }

    /// <summary>Fewest broadcast instructions until every robot is on a shelter at the same time.</summary>
    public long MinBroadcasts()
    {
        var robots = Robots.Select(BuildRobot).ToArray();
        var n = robots.Length;

        // lower-bound tables: every pair (or the robot with itself, if it's alone)
        var pairs = new List<(int A, int B, int[] Dist)>();
        for (var a = 0; a < n; a++)
            for (var b = a + (n > 1 ? 1 : 0); b < n; b++)
                pairs.Add((a, b, PairDistances(robots[a], robots[b])));

        int Bound(int[] pos)
        {
            var h = 0;
            foreach (var (a, b, dist) in pairs)
            {
                var d = dist[pos[a] * robots[b].Size + pos[b]];
                if (d < 0) return int.MaxValue / 2;
                h = Math.Max(h, d);
            }
            return h;
        }

        // joint state packed into a long (mixed radix: one digit per robot)
        var radix = robots.Select(r => (long)r.Size).ToArray();
        _ = radix.Aggregate(1L, (p, r) => checked(p * r)); // throws if the joint state doesn't fit
        long Pack(int[] pos) { long k = 0; for (var i = n - 1; i >= 0; i--) k = k * radix[i] + pos[i]; return k; }
        void Unpack(long k, int[] pos) { for (var i = 0; i < n; i++) { pos[i] = (int)(k % radix[i]); k /= radix[i]; } }

        var cur = new int[n];
        var next = new int[n];
        var start = new int[n]; // every robot starts on tile 0 of its own compartment
        var limit = Bound(start);
        if (limit >= int.MaxValue / 2) throw new InvalidOperationException("robots can never all be sheltered");

        while (true)
        {
            // breadth-first, but only through states that could still finish within `limit`
            var seen = new HashSet<long> { Pack(start) };
            var layer = new List<long> { Pack(start) };
            for (var depth = 0; layer.Count > 0; depth++)
            {
                var nextLayer = new List<long>();
                foreach (var key in layer)
                {
                    Unpack(key, cur);
                    if (Enumerable.Range(0, n).All(i => robots[i].Shelter[cur[i]]))
                        return depth;
                    for (var d = 0; d < 4; d++)
                    {
                        for (var i = 0; i < n; i++) next[i] = robots[i].Next[cur[i], d];
                        if (depth + 1 + Bound(next) > limit) continue;
                        var k = Pack(next);
                        if (seen.Add(k)) nextLayer.Add(k);
                    }
                }
                layer = nextLayer;
            }
            limit++; // nothing within the limit: allow one more instruction and retry
        }
    }
}
