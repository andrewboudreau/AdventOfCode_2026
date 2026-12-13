// Day 9: Peaceful Parlor
// https://adventofcode.com/2026/day/9
//
// Every non-obstruction tile is a trace that connects in exactly two directions,
// and connections are mutual (if I point at you, you point at me). Damaged tiles
// '.' could be any of the six shapes.
//
// Part 1 is constraint propagation: each tile keeps a set of candidate shapes,
// and we repeatedly throw away any candidate that disagrees with what its
// neighbours can still do. When a set shrinks to one shape, that trace is
// deduced. Sum the print times of every known trace.
//
// Part 2 adds a global rule: all traces must form ONE closed loop. We add a
// "no early loop" rule to the propagation (a candidate that would close a loop
// that doesn't cover the whole board is impossible) and, when propagation gets
// stuck, guess a shape for the most constrained tile and backtrack on failure.

using System.Numerics;

var board = ReadLines().ToArray();
int h = board.Length, w = board[0].Length;

// Part 1: local propagation only.
var part1 = Initial(board);
if (!Propagate(part1, loopRule: false)) throw new InvalidOperationException("Board is contradictory");
var deduced = Enumerable.Range(0, h * w).Count(i => board[i / w][i % w] == '.' && IsSingle(part1[i / w, i % w]));
Console.WriteLine($"  {h}x{w} board, {board.Sum(l => l.Count(ch => ch == '.'))} damaged, {deduced} deduced");
Score(part1).ToConsole(x => $"Part 1: {x}");

// Part 2: propagation with the loop rule, plus backtracking search.
var guesses = 0;
var solved = Solve((int[,])part1.Clone()) ?? throw new InvalidOperationException("No single-loop solution");
Console.WriteLine($"  solved with {guesses} guesses");
Score(solved).ToConsole(x => $"Part 2: {x}");

// ---------------------------------------------------------------------------

// Bitmask of the shapes each tile could be (bit i = Shape.Chars[i]); obstructions get 0.
int[,] Initial(string[] rows)
{
    var dom = new int[h, w];
    for (var r = 0; r < h; r++)
        for (var c = 0; c < w; c++)
            dom[r, c] = rows[r][c] switch { '#' => 0, '.' => Shape.All, var ch => 1 << Shape.Chars.IndexOf(ch) };
    return dom;
}

static bool IsSingle(int m) => BitOperations.PopCount((uint)m) == 1;

bool InBounds(int r, int c) => r >= 0 && r < h && c >= 0 && c < w;

// Total print time of every tile whose shape is known.
long Score(int[,] dom)
{
    long total = 0;
    for (var r = 0; r < h; r++)
        for (var c = 0; c < w; c++)
            if (IsSingle(dom[r, c]))
                total += Shape.Cost[BitOperations.TrailingZeroCount(dom[r, c])] * (1L + r + 1000L * c);
    return total;
}

// Narrows every tile's candidates until nothing changes. Returns false on a contradiction.
bool Propagate(int[,] dom, bool loopRule)
{
    var queue = new Queue<(int r, int c)>();
    for (var r = 0; r < h; r++)
        for (var c = 0; c < w; c++)
            queue.Enqueue((r, c));

    while (true)
    {
        while (queue.TryDequeue(out var cell))
        {
            var (r, c) = cell;
            var before = dom[r, c];
            if (before == 0) continue;
            var keep = before;
            for (var d = 0; d < 4; d++)
            {
                var (nr, nc) = (r + Dir.Dr[d], c + Dir.Dc[d]);
                // What can the neighbour do on the side facing us?
                var n = InBounds(nr, nc) ? dom[nr, nc] : 0;
                var opp = Dir.Opposite(d);
                var mayLink = (n & Shape.WithDir[opp]) != 0;                      // some candidate points at us
                var mayNot = n == 0 || (n & ~Shape.WithDir[opp] & Shape.All) != 0; // some candidate doesn't
                if (!mayLink) keep &= ~Shape.WithDir[d];   // we must not point at it
                if (!mayNot) keep &= Shape.WithDir[d];     // we must point at it
            }
            if (keep == before) continue;
            if (keep == 0) return false;
            dom[r, c] = keep;
            Requeue(queue, r, c);
        }
        if (!loopRule) return true;
        // Local rules are exhausted; apply the global loop rule and go round again if it removed anything.
        var changed = PruneEarlyLoops(dom);
        if (changed == null) return false;
        if (changed.Count == 0) return true;
        foreach (var (r, c) in changed) Requeue(queue, r, c);
    }
}

void Requeue(Queue<(int, int)> queue, int r, int c)
{
    queue.Enqueue((r, c));
    for (var d = 0; d < 4; d++)
        if (InBounds(r + Dir.Dr[d], c + Dir.Dc[d])) queue.Enqueue((r + Dir.Dr[d], c + Dir.Dc[d]));
}

// A link is "forced" when every candidate of the tile uses it. Join tiles along forced links into
// path pieces; a forced loop smaller than the whole board is a contradiction (returns null), and any
// candidate whose extra links would close such a loop is removed. Returns the tiles that changed.
List<(int r, int c)>? PruneEarlyLoops(int[,] dom)
{
    var traces = 0;
    foreach (var m in dom) if (m != 0) traces++;
    var dsu = new Dsu(h * w);
    for (var r = 0; r < h; r++)
        for (var c = 0; c < w; c++)
            for (var d = 1; d <= 2; d++)   // right and down cover every link once
            {
                if (dom[r, c] == 0 || !Forced(dom[r, c], d)) continue;
                var (nr, nc) = (r + Dir.Dr[d], c + Dir.Dc[d]);
                if (!dsu.Union(r * w + c, nr * w + nc) && dsu.Size(r * w + c) != traces) return null;
            }

    var changed = new List<(int, int)>();
    Span<int> roots = stackalloc int[3];
    for (var r = 0; r < h; r++)
        for (var c = 0; c < w; c++)
        {
            var m = dom[r, c];
            if (m == 0 || IsSingle(m)) continue;
            var keep = m;
            for (var s = 0; s < 6; s++)
            {
                if ((m >> s & 1) == 0) continue;
                // Links this shape would add on top of the forced ones, and the pieces they touch.
                roots[0] = dsu.Find(r * w + c);
                int count = 1, size = dsu.Size(r * w + c);
                var closes = false;
                for (var d = 0; d < 4; d++)
                {
                    if ((Shape.Links[s] >> d & 1) == 0 || Forced(m, d)) continue;
                    var other = dsu.Find((r + Dir.Dr[d]) * w + c + Dir.Dc[d]);
                    if (roots[..count].Contains(other)) closes = true;
                    else { roots[count++] = other; size += dsu.Size(other); }
                }
                if (closes && size != traces) keep &= ~(1 << s);
            }
            if (keep == m) continue;
            if (keep == 0) return null;
            dom[r, c] = keep;
            changed.Add((r, c));
        }
    return changed;
}

static bool Forced(int m, int d) => (m & ~Shape.WithDir[d] & Shape.All) == 0;

// Depth-first search: propagate, then guess the tile with the fewest candidates.
int[,]? Solve(int[,] dom)
{
    if (!Propagate(dom, loopRule: true)) return null;
    int best = -1, bestCount = 7;
    for (var i = 0; i < h * w; i++)
    {
        var n = BitOperations.PopCount((uint)dom[i / w, i % w]);
        if (n > 1 && n < bestCount) (best, bestCount) = (i, n);
    }
    if (best < 0) return dom;   // every tile decided, and the loop rule guarantees a single loop
    var m = dom[best / w, best % w];
    for (var s = 0; s < 6; s++)
    {
        if ((m >> s & 1) == 0) continue;
        guesses++;
        var next = (int[,])dom.Clone();
        next[best / w, best % w] = 1 << s;
        if (Solve(next) is { } done) return done;
    }
    return null;
}

// Directions: 0 = up, 1 = right, 2 = down, 3 = left.
static class Dir
{
    public static readonly int[] Dr = [-1, 0, 1, 0];
    public static readonly int[] Dc = [0, 1, 0, -1];
    public static int Opposite(int d) => (d + 2) % 4;
}

static class Shape
{
    public const string Chars = "|-F7LJ";
    public static readonly long[] Cost = [2, 3, 5, 7, 11, 13];
    // Which directions each shape connects to (bit d = Dir d).
    public static readonly int[] Links = [0b0101, 0b1010, 0b0110, 0b1100, 0b0011, 0b1001];
    public const int All = 0b111111;
    // WithDir[d] = bitmask of the shapes that connect in direction d.
    public static readonly int[] WithDir = Enumerable.Range(0, 4)
        .Select(d => Enumerable.Range(0, 6).Where(s => (Links[s] >> d & 1) != 0).Sum(s => 1 << s))
        .ToArray();
}

// Union-find with component sizes.
class Dsu(int n)
{
    readonly int[] parent = Enumerable.Range(0, n).ToArray();
    readonly int[] size = Enumerable.Repeat(1, n).ToArray();
    public int Find(int x) { while (parent[x] != x) x = parent[x] = parent[parent[x]]; return x; }
    public int Size(int x) => size[Find(x)];
    // Returns false if a and b were already joined.
    public bool Union(int a, int b)
    {
        a = Find(a); b = Find(b);
        if (a == b) return false;
        if (size[a] < size[b]) (a, b) = (b, a);
        parent[b] = a; size[a] += size[b];
        return true;
    }
}
