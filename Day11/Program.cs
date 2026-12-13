// Day 11: Sprawling Warehouse
// https://adventofcode.com/2026/day/11
//
// A tiny one-register machine. Each line is either
//     acc = acc + X      (add)
//     acc = X - acc      (subtract from X, which also flips the sign of acc)
// optionally followed by "if acc < Y" / "if acc > Y". Start the accumulator at
// the item number 2026, run every line once from top to bottom, and the final
// accumulator is the location ID.
//
// Part 2 runs the other way: which (unbounded, possibly negative) starting
// values end at 2026? Every instruction maps a range of values to a range of
// values, so instead of single numbers we push a histogram through the program:
// count(v) = how many starting values currently have acc == v. It starts as
// "1 everywhere" and stays a short list of constant-count ranges. At the end,
// count(2026) is the answer.
//
// Constants in the real input go up to ~10^14, so everything is a long.

const long ItemNumber = 2026;

var program = ReadLines().Select(Instruction.Parse).ToList();

var location = Run(program, ItemNumber);

var before = Trace(program, ItemNumber);
var fired = Enumerable.Range(0, program.Count).Count(i => program[i].Applies(before[i]));
Console.WriteLine($"  {program.Count} instructions, {fired} of them fired");
location.ToConsole(x => $"Part 1: {x}");

var histogram = Histogram(program);
Console.WriteLine($"  final histogram has {histogram.Count} ranges");
histogram.Where(s => s.Lo <= ItemNumber && ItemNumber <= s.Hi)
    .Sum(s => s.Count)
    .ToConsole(x => $"Part 2: {x}");

// Run the whole program once on a starting accumulator value.
static long Run(IEnumerable<Instruction> program, long acc) =>
    program.Aggregate(acc, (a, ins) => ins.Execute(a));

// Accumulator value *before* each instruction (handy for debugging / visualizing).
static long[] Trace(IReadOnlyList<Instruction> program, long acc)
{
    var before = new long[program.Count];
    for (var i = 0; i < program.Count; i++)
    {
        before[i] = acc;
        acc = program[i].Execute(acc);
    }
    return before;
}

// Push "every integer, once" through the program. Returns disjoint ranges of final
// accumulator values with how many starting values land on each value in the range.
static List<Segment> Histogram(IReadOnlyList<Instruction> program)
{
    var segments = new List<Segment> { new(-Segment.Inf, Segment.Inf, 1) };
    foreach (var ins in program)
    {
        var (fireLo, fireHi) = ins.FiresOn;
        var pieces = new List<Segment>();
        foreach (var s in segments)
        {
            // the part where the guard holds is transformed, the rest is left alone
            var lo = Math.Max(s.Lo, fireLo);
            var hi = Math.Min(s.Hi, fireHi);
            if (lo <= hi) pieces.Add(ins.Map(s with { Lo = lo, Hi = hi }));
            if (s.Lo < fireLo) pieces.Add(s with { Hi = Math.Min(s.Hi, fireLo - 1) });
            if (s.Hi > fireHi) pieces.Add(s with { Lo = Math.Max(s.Lo, fireHi + 1) });
        }
        segments = Segment.Normalize(pieces);
    }
    return segments;
}

/// <summary>Every accumulator value in [Lo, Hi] is currently reached by exactly Count starting values.</summary>
readonly record struct Segment(long Lo, long Hi, long Count)
{
    // Stand-in for infinity; the program's constants (~10^14) can never push it near overflow. Range ends
    // that start at +-Inf drift by the constants applied, so counts are exact only for values within
    // Inf - sum(|X|) of zero, which covers 2026 by a wide margin.
    public const long Inf = long.MaxValue / 4;

    /// <summary>Overlapping pieces add up: sweep the boundaries and rebuild disjoint segments.</summary>
    public static List<Segment> Normalize(IEnumerable<Segment> pieces)
    {
        var delta = new SortedDictionary<long, long>();
        foreach (var p in pieces.Where(p => p.Lo <= p.Hi))
        {
            delta[p.Lo] = delta.GetValueOrDefault(p.Lo) + p.Count;
            delta[p.Hi + 1] = delta.GetValueOrDefault(p.Hi + 1) - p.Count;
        }

        var result = new List<Segment>();
        var keys = delta.Keys.ToList();
        long count = 0;
        for (var i = 0; i + 1 < keys.Count; i++)
        {
            count = checked(count + delta[keys[i]]);
            if (count == 0) continue;
            var (lo, hi) = (keys[i], keys[i + 1] - 1);
            if (result.Count > 0 && result[^1].Count == count && result[^1].Hi == lo - 1)
                result[^1] = result[^1] with { Hi = hi };
            else
                result.Add(new(lo, hi, count));
        }
        return result;
    }
}

enum Op { Add, SubtractFrom }
enum Cond { Always, LessThan, GreaterThan }

/// <summary>One line of the logistics software: an operation plus an optional guard.</summary>
readonly record struct Instruction(Op Op, long X, Cond Cond, long Y)
{
    public static Instruction Parse(string line)
    {
        // "acc = acc + 48 if acc < 460"  /  "acc = 1538 - acc"
        var parts = line.Split(" if acc ");
        var rhs = parts[0]["acc = ".Length..];

        var (op, x) = rhs.StartsWith("acc + ", StringComparison.Ordinal)
            ? (Op.Add, long.Parse(rhs["acc + ".Length..]))
            : (Op.SubtractFrom, long.Parse(rhs[..rhs.IndexOf(" - acc", StringComparison.Ordinal)]));

        if (parts.Length == 1)
            return new(op, x, Cond.Always, 0);

        var cond = parts[1][0] == '<' ? Cond.LessThan : Cond.GreaterThan;
        return new(op, x, cond, long.Parse(parts[1][2..]));
    }

    public bool Applies(long acc) => Cond switch
    {
        Cond.LessThan => acc < Y,
        Cond.GreaterThan => acc > Y,
        _ => true,
    };

    public long Execute(long acc) => !Applies(acc) ? acc
        : Op == Op.Add ? acc + X : X - acc;

    /// <summary>The range of accumulator values for which this instruction runs.</summary>
    public (long Lo, long Hi) FiresOn => Cond switch
    {
        Cond.LessThan => (-Segment.Inf, Y - 1),
        Cond.GreaterThan => (Y + 1, Segment.Inf),
        _ => (-Segment.Inf, Segment.Inf),
    };

    /// <summary>Apply the operation to a whole range (subtracting from X flips it around).</summary>
    public Segment Map(Segment s) => Op == Op.Add
        ? s with { Lo = s.Lo + X, Hi = s.Hi + X }
        : s with { Lo = X - s.Hi, Hi = X - s.Lo };
}
