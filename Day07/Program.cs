// Day 7: Lava Flows
// https://adventofcode.com/2026/day/7
//
// Each line describes a named location as an absolute position, an offset
// from another location, or the midpoint of two others. Some locations are
// described more than once, and some descriptions point at locations that are
// never defined, so we can't just recurse from SHOVEL blindly. Instead we
// resolve to a fixpoint: keep sweeping the rules, filling in any location whose
// inputs are already known, until a sweep learns nothing new.

using System.Numerics;
using System.Text.RegularExpressions;

var rules = ReadLines().Select(Rule.Parse).ToList();

var known = new Dictionary<string, (long X, long Y)>();
int sweeps = 0;
for (bool progress = true; progress; sweeps++)
{
    progress = false;
    foreach (var rule in rules)
    {
        if (rule.TryResolve(known) is not { } pos) continue;
        if (known.TryGetValue(rule.Name, out var old))
        {
            // a second description must agree with the first
            if (old != pos) throw new InvalidOperationException($"{rule.Name}: {old} vs {pos}");
            continue;
        }
        known[rule.Name] = pos;
        progress = true;
    }
}

var names = rules.Select(r => r.Name).Distinct().Count();
Console.WriteLine($"  {rules.Count} rules, {names} names, {known.Count} resolved in {sweeps} sweeps");

known["SHOVEL"].ToConsole(p => $"Part 1: {p.X},{p.Y}");

// --- Part 2: find the location named X.
// X is "between CPFV and VRTKCV", and CPFV is never defined, so neither the
// sweep above nor simple backwards reasoning can place it. But every rule is a
// linear equation (separately in x and in y):
//     N is at x,y          ->   N            = (x, y)
//     N is dx,dy from A    ->   N - A        = (dx, dy)
//     N is between A and B ->   2N - A - B   = (0, 0)
// so we solve the whole system exactly with Gaussian elimination over
// rationals. A location is pinned down when its fully reduced row mentions
// nothing but itself. (Both coordinates share the same coefficients, so each
// row carries a pair of right-hand sides.)
var pivots = new Dictionary<string, Equation>();
foreach (var rule in rules)
{
    var eq = rule.ToEquation();
    // eliminate every variable that already has a pivot row
    foreach (var v in eq.Terms.Keys.ToList())
        if (pivots.TryGetValue(v, out var row) && eq.Terms.TryGetValue(v, out var f))
            eq.SubtractScaled(row, f);
    if (eq.Terms.Count == 0)
    {
        if (!eq.X.IsZero || !eq.Y.IsZero) throw new InvalidOperationException($"contradiction at: {rule}");
        continue; // redundant rule, consistent with the others
    }
    var pivot = eq.Terms.Keys.First();
    eq.Scale(Q.One / eq.Terms[pivot]);
    // keep the system fully reduced: remove the new pivot from all older rows
    foreach (var other in pivots.Values)
        if (other.Terms.TryGetValue(pivot, out var g))
            other.SubtractScaled(eq, g);
    pivots[pivot] = eq;
}

(Q X, Q Y)? Solved(string name) =>
    pivots.TryGetValue(name, out var e) && e.Terms.Count == 1 ? (e.X, e.Y) : null;

var determined = pivots.Keys.Count(k => Solved(k) is not null);
Console.WriteLine($"  linear system: {pivots.Count} independent equations, {determined} locations pinned down");

// sanity check: the linear solve agrees with Part 1's sweep for every swept location
foreach (var (name, (x, y)) in known)
    if (Solved(name) is not { } s || s.X != x || s.Y != y)
        throw new InvalidOperationException($"linear solve disagrees on {name}");

if (!rules.Any(r => r.Name == "X"))
    Console.WriteLine("Part 2: (this input has no X)");
else if (Solved("X") is { } xPos)
    xPos.ToConsole(p => $"Part 2: {p.X},{p.Y}");
else
    Console.WriteLine("Part 2: X is not determined by the instructions");

/// <summary>How a rule places its location.</summary>
enum RuleKind { At, From, Between }

/// <summary>One line of the instructions.</summary>
partial record Rule(string Name, RuleKind Kind, string A, string B, long Dx, long Dy)
{
    [GeneratedRegex(@"^(\w+) is (?:at (-?\d+),(-?\d+)|([+-]\d+),([+-]\d+) from (\w+)|between (\w+) and (\w+))$")]
    private static partial Regex Pattern();

    public static Rule Parse(string line)
    {
        var m = Pattern().Match(line);
        if (!m.Success) throw new FormatException(line);
        var g = m.Groups;
        return g[2].Success ? new(g[1].Value, RuleKind.At, "", "", long.Parse(g[2].Value), long.Parse(g[3].Value))
             : g[4].Success ? new(g[1].Value, RuleKind.From, g[6].Value, "", long.Parse(g[4].Value), long.Parse(g[5].Value))
             : new(g[1].Value, RuleKind.Between, g[7].Value, g[8].Value, 0, 0);
    }

    /// <summary>The position this rule implies, or null if its inputs aren't known yet.</summary>
    public (long X, long Y)? TryResolve(Dictionary<string, (long X, long Y)> known) => Kind switch
    {
        RuleKind.At => (Dx, Dy),
        RuleKind.From when known.TryGetValue(A, out var a) => (a.X + Dx, a.Y + Dy),
        RuleKind.Between when known.TryGetValue(A, out var a) && known.TryGetValue(B, out var b)
            => ((a.X + b.X) % 2 != 0 || (a.Y + b.Y) % 2 != 0)
                ? throw new InvalidOperationException($"{Name} is not on a whole coordinate")
                : ((a.X + b.X) / 2, (a.Y + b.Y) / 2),
        _ => null,
    };

    /// <summary>This rule as a linear equation (see Part 2).</summary>
    public Equation ToEquation()
    {
        var eq = new Equation { X = Dx, Y = Dy };
        eq.Add(Name, Kind == RuleKind.Between ? 2 : 1);
        if (Kind != RuleKind.At) eq.Add(A, -1);
        if (Kind == RuleKind.Between) { eq.Add(B, -1); eq.X = eq.Y = 0; }
        return eq;
    }
}

/// <summary>sum(Terms[name] * name) = (X, Y), with exact rational coefficients.</summary>
class Equation
{
    public Dictionary<string, Q> Terms { get; } = [];
    public Q X { get; set; }
    public Q Y { get; set; }

    public void Add(string name, Q coef)
    {
        var c = Terms.GetValueOrDefault(name, Q.Zero) + coef;
        if (c.IsZero) Terms.Remove(name); else Terms[name] = c;
    }

    /// <summary>this -= f * other</summary>
    public void SubtractScaled(Equation other, Q f)
    {
        foreach (var (name, c) in other.Terms) Add(name, -(f * c));
        X -= f * other.X;
        Y -= f * other.Y;
    }

    public void Scale(Q f)
    {
        foreach (var name in Terms.Keys.ToList()) Terms[name] *= f;
        X *= f;
        Y *= f;
    }
}

/// <summary>A minimal exact rational number.</summary>
readonly record struct Q
{
    public BigInteger Num { get; }
    public BigInteger Den { get; }

    public Q(BigInteger num, BigInteger den)
    {
        if (den.IsZero) throw new DivideByZeroException();
        if (den.Sign < 0) (num, den) = (-num, -den);
        var g = BigInteger.GreatestCommonDivisor(num, den);
        (Num, Den) = g.IsOne || g.IsZero ? (num, den) : (num / g, den / g);
    }

    public static readonly Q Zero = new(0, 1), One = new(1, 1);
    public bool IsZero => Num.IsZero;

    public static implicit operator Q(long v) => new(v, 1);
    public static Q operator +(Q a, Q b) => new(a.Num * b.Den + b.Num * a.Den, a.Den * b.Den);
    public static Q operator -(Q a, Q b) => new(a.Num * b.Den - b.Num * a.Den, a.Den * b.Den);
    public static Q operator -(Q a) => new(-a.Num, a.Den);
    public static Q operator *(Q a, Q b) => new(a.Num * b.Num, a.Den * b.Den);
    public static Q operator /(Q a, Q b) => new(a.Num * b.Den, a.Den * b.Num);
    public override string ToString() => Den.IsOne ? Num.ToString() : $"{Num}/{Den}";
}
