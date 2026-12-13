using System.Buffers;
using System.Runtime.InteropServices;

namespace Day00;

/// <summary>
/// A rectangular map of characters, addressed [row, column] with row 0 at the top.
/// A thin wrapper over the input lines: no per-cell objects, nothing is copied.
/// </summary>
public readonly struct CharGrid
{
    /// <summary>The four orthogonal steps, clockwise from north, so the opposite of direction d is (d + 2) % 4.</summary>
    public static readonly (int DR, int DC)[] Steps = [(-1, 0), (0, 1), (1, 0), (0, -1)];

    private readonly string[] rows;

    /// <summary>Wraps <paramref name="lines"/>; every line must have the same length.</summary>
    public CharGrid(IEnumerable<string> lines)
    {
        rows = lines as string[] ?? [.. lines];
        Width = rows.Length == 0 ? 0 : rows[0].Length;
        foreach (var row in rows)
        {
            if (row.Length != Width)
            {
                throw new ArgumentException("every row of a grid must be the same length", nameof(lines));
            }
        }
    }

    /// <summary>Number of rows.</summary>
    public int Height => rows.Length;

    /// <summary>Number of columns.</summary>
    public int Width { get; }

    /// <summary>The character at row <paramref name="r"/>, column <paramref name="c"/>.</summary>
    public char this[int r, int c] => rows[r][c];

    /// <summary>The character at <paramref name="p"/>.</summary>
    public char this[(int R, int C) p] => rows[p.R][p.C];

    /// <summary>Whether (r, c) is on the map.</summary>
    public bool InBounds(int r, int c) => (uint)r < (uint)Height && (uint)c < (uint)Width;

    /// <summary>The character at (r, c), or <paramref name="outside"/> when that is off the map.</summary>
    public char At(int r, int c, char outside = '\0') => InBounds(r, c) ? rows[r][c] : outside;

    /// <summary>Every cell holding <paramref name="value"/>, in reading order.</summary>
    public IEnumerable<(int R, int C)> Find(char value)
    {
        for (var r = 0; r < Height; r++)
        {
            for (var c = rows[r].IndexOf(value); c >= 0; c = rows[r].IndexOf(value, c + 1))
            {
                yield return (r, c);
            }
        }
    }

    /// <summary>
    /// Breadth-first search: the fewest orthogonal steps from <paramref name="start"/> to every cell,
    /// only ever stepping onto cells whose character satisfies <paramref name="open"/>
    /// (the start cell itself is not tested). Unreachable and closed cells are -1.
    /// </summary>
    public int[,] Distances((int R, int C) start, Func<char, bool> open)
    {
        int h = Height, w = Width;
        var dist = new int[h, w];
        if (dist.Length == 0)
        {
            return dist;
        }

        MemoryMarshal.CreateSpan(ref dist[0, 0], dist.Length).Fill(-1);

        // Every cell is queued at most once, so a rented array of packed (r * w + c) indices is the whole queue.
        var queue = ArrayPool<int>.Shared.Rent(h * w);
        int head = 0, tail = 0;
        dist[start.R, start.C] = 0;
        queue[tail++] = start.R * w + start.C;
        while (head < tail)
        {
            var (r, c) = Math.DivRem(queue[head++], w);
            foreach (var (dr, dc) in Steps)
            {
                int nr = r + dr, nc = c + dc;
                if (!InBounds(nr, nc) || dist[nr, nc] >= 0 || !open(rows[nr][nc]))
                {
                    continue;
                }

                dist[nr, nc] = dist[r, c] + 1;
                queue[tail++] = nr * w + nc;
            }
        }

        ArrayPool<int>.Shared.Return(queue);
        return dist;
    }
}
