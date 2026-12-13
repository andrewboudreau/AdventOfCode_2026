// Day 12: Unfathomable Workshop
// https://adventofcode.com/2026/day/12
//
// The workshop is a fractal: room T's plan is expanded 8 times (every room name
// replaced by that room's own n x n plan) and then every name is swapped for its
// n x n maze. For the real input that is a 19^10 x 19^10 grid, far too big to BFS.
//
// Key observation: every maze has exactly one door per side, in the middle, and
// (verified at every level below) a block of n^k x n^k rooms only connects to the
// outside world through the door in the middle of each of its four sides; all
// other doors on its border lead into dead-end pockets. So every block, at every
// level, behaves like a single "super room" with 4 doors, summarised by a 4x4
// table of door-to-door distances. Level k tables are built from level k-1 tables
// with a tiny Dijkstra over the n x n plan, so the whole thing is 9 small searches
// per room type instead of a search over 10^25 cells.

const int Expansions = 8;   // recursive expansions applied to the starting room
const char StartRoom = 'T'; // the workshop is a single recursive deployment of T

var rooms = ParseRooms(ReadLines().ToList());
int n = rooms[StartRoom].Plan.Length;

// Level 0: the door-to-door distances inside each mundane maze (plain BFS).
var gadgets = rooms.ToDictionary(kv => kv.Key, kv => MazeDistances(kv.Value.Maze));

// The workshop after e expansions is T's plan with level-e blocks in every cell.
for (int level = 0; ; level++)
{
    long crossing = CrossLeftToRight(rooms[StartRoom].Plan, gadgets);
    Console.WriteLine($"  {level} expansion(s): {Pow(n, level + 2):N0} cells wide, fewest steps {crossing:N0}");
    if (level == Expansions)
    {
        crossing.ToConsole(x => $"Part 1: {x}");
        break;
    }
    gadgets = LevelUp(rooms, gadgets, n);
}

// ------------------------------------------------------------------ helpers

// Door order used everywhere: 0 = North, 1 = East, 2 = South, 3 = West.
// Gadget[a, b] = fewest steps from door cell a to door cell b (Inf = no path).

static Dictionary<char, Room> ParseRooms(List<string> lines)
{
    // ReadLines skips blank lines, so each room is: header, n plan rows, n maze rows.
    int n = lines[1].Length;
    var rooms = new Dictionary<char, Room>();
    for (int i = 0; i < lines.Count; i += 1 + 2 * n)
    {
        char name = lines[i].Split('"')[1][0];
        rooms[name] = new Room(lines[(i + 1)..(i + 1 + n)].ToArray(), lines[(i + 1 + n)..(i + 1 + 2 * n)].ToArray());
    }
    return rooms;
}

// BFS inside one maze from each of its four middle doors.
static long[,] MazeDistances(string[] maze)
{
    int m = maze.Length, h = m / 2;
    (int r, int c)[] doors = [(0, h), (h, m - 1), (m - 1, h), (h, 0)];
    var result = new long[4, 4];
    for (int a = 0; a < 4; a++)
    {
        if (maze[doors[a].r][doors[a].c] != '.') throw new InvalidDataException("door not in the middle");
        var dist = new int[m, m];
        foreach (var i in Enumerable.Range(0, m * m)) dist[i / m, i % m] = -1;
        var queue = new Queue<(int r, int c)>([doors[a]]);
        dist[doors[a].r, doors[a].c] = 0;
        while (queue.TryDequeue(out var p))
            foreach (var (dr, dc) in Steps)
            {
                int r = p.r + dr, c = p.c + dc;
                if (r < 0 || c < 0 || r >= m || c >= m || maze[r][c] != '.' || dist[r, c] >= 0) continue;
                dist[r, c] = dist[p.r, p.c] + 1;
                queue.Enqueue((r, c));
            }
        for (int b = 0; b < 4; b++)
            result[a, b] = dist[doors[b].r, doors[b].c] < 0 ? Inf : dist[doors[b].r, doors[b].c];
    }
    return result;
}

// Dijkstra over an n x n plan where each cell is a 4-door gadget. Nodes are
// (row, col, door); moving through a gadget costs its table entry, stepping from
// a door into the facing door of the neighbouring cell costs 1.
static long[,,] Dijkstra(string[] plan, Dictionary<char, long[,]> gadgets, IEnumerable<(int r, int c, int door)> sources)
{
    int n = plan.Length;
    var dist = new long[n, n, 4];
    foreach (var i in Enumerable.Range(0, n * n * 4)) dist[i / (4 * n), i / 4 % n, i % 4] = Inf;
    var pq = new PriorityQueue<(int r, int c, int door), long>();
    foreach (var s in sources) { dist[s.r, s.c, s.door] = 0; pq.Enqueue(s, 0); }

    while (pq.TryDequeue(out var u, out long d))
    {
        if (d > dist[u.r, u.c, u.door]) continue;
        var g = gadgets[plan[u.r][u.c]];
        for (int b = 0; b < 4; b++)   // walk through this cell to another of its doors
            if (g[u.door, b] < Inf) Relax(u.r, u.c, b, d + g[u.door, b]);
        var (dr, dc) = Steps[u.door];  // step out through this door into the neighbour
        int nr = u.r + dr, nc = u.c + dc;
        if (nr >= 0 && nc >= 0 && nr < n && nc < n) Relax(nr, nc, (u.door + 2) % 4, d + 1);
    }
    return dist;

    void Relax(int r, int c, int door, long nd)
    {
        if (nd >= dist[r, c, door]) return;
        dist[r, c, door] = nd;
        pq.Enqueue((r, c, door), nd);
    }
}

// The cells (and outward-facing doors) along one side of an n x n plan.
static (int r, int c, int door)[] Border(int n, int side) => side switch
{
    0 => [.. Enumerable.Range(0, n).Select(i => (0, i, 0))],
    1 => [.. Enumerable.Range(0, n).Select(i => (i, n - 1, 1))],
    2 => [.. Enumerable.Range(0, n).Select(i => (n - 1, i, 2))],
    _ => [.. Enumerable.Range(0, n).Select(i => (i, 0, 3))],
};

// Build level k+1 gadgets: each room's plan filled with level-k gadgets, measured
// between the middle doors of its four sides.
static Dictionary<char, long[,]> LevelUp(Dictionary<char, Room> rooms, Dictionary<char, long[,]> gadgets, int n)
{
    var next = new Dictionary<char, long[,]>();
    var border = Enumerable.Range(0, 4).SelectMany(s => Border(n, s)).ToArray();
    foreach (var (name, room) in rooms)
    {
        // Sanity check of the key observation: an off-centre border door must not
        // reach any other border door, otherwise a 4-door summary would be wrong.
        foreach (var src in border.Where(p => !IsMiddle(p, n)))
        {
            var dist = Dijkstra(room.Plan, gadgets, [src]);
            if (border.Any(q => q != src && dist[q.r, q.c, q.door] < Inf))
                throw new InvalidOperationException($"room {name}: off-centre door {src} is not a dead end");
        }

        var table = new long[4, 4];
        for (int a = 0; a < 4; a++)
        {
            var dist = Dijkstra(room.Plan, gadgets, [Border(n, a)[n / 2]]);
            for (int b = 0; b < 4; b++)
            {
                var (r, c, door) = Border(n, b)[n / 2];
                table[a, b] = dist[r, c, door];
            }
        }
        next[name] = table;
    }
    return next;
}

static bool IsMiddle((int r, int c, int door) p, int n) => p.door % 2 == 0 ? p.c == n / 2 : p.r == n / 2;

// Fewest steps from any west door in the left column to any east door in the
// right column of the plan (the outer edge of the whole workshop).
static long CrossLeftToRight(string[] plan, Dictionary<char, long[,]> gadgets)
{
    int n = plan.Length;
    var dist = Dijkstra(plan, gadgets, Border(n, 3));
    return Border(n, 1).Min(p => dist[p.r, p.c, p.door]);
}

static long Pow(long b, int e) => e == 0 ? 1 : b * Pow(b, e - 1);

record Room(string[] Plan, string[] Maze);

static partial class Program
{
    const long Inf = long.MaxValue / 4;
    static readonly (int dr, int dc)[] Steps = [(-1, 0), (0, 1), (1, 0), (0, -1)];
}
