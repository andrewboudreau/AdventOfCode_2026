// Day 8: Word Pass
// https://adventofcode.com/2026/day/8
//
// Grow a seed string: on step N, take the N letters starting at the Nth letter
// (1-based), reverse them and append them to the end. Keep going until the
// string reaches the password, then read the password out of it.
//
// Letters are never changed once written, so the only thing that matters is
// growing the string far enough.

var lines = ReadLines();
string Value(string label) => lines.First(l => l.StartsWith(label, StringComparison.Ordinal)).Split(':')[1].Trim();

var seed = Value("Seed");
var start = long.Parse(Value("Password start"));     // 1-based position
var length = int.Parse(Value("Password length"));

// Part 1: simulate the steps until the password fits inside the string.
var text = Grow(seed, start - 1 + length, out var steps);
Console.WriteLine($"  Seed '{seed}' grew to {text.Length} letters in {steps} steps");

text.Substring((int)(start - 1), length)
    .ToConsole(x => $"Part 1: {x}");

// Part 2: the start moves out by 10^14, far too long to build. Instead, trace each
// wanted letter back to the earlier letter it was copied from, until it lands in the seed.
const long Shift = 100_000_000_000_000;
string.Concat(Enumerable.Range(0, length).Select(k => LetterAt(seed, start + Shift - 1 + k)))
    .ToConsole(x => $"Part 2: {x}");

// Letter at 0-based index p of the (infinitely) grown string.
static char LetterAt(string seed, long p)
{
    // step n copies from index 2n-2, which must already exist: true from step 2 on only if the seed has 2+ letters
    if (seed.Length < 2) throw new InvalidDataException("the seed needs at least two letters");
    while (p >= seed.Length)
    {
        // After n steps the string holds seed.Length + n(n+1)/2 letters, so step n writes
        // indices [seed.Length + (n-1)n/2, seed.Length + n(n+1)/2). Find the step that wrote p.
        var m = p - seed.Length;
        var n = (long)((Math.Sqrt(8.0 * m + 1) - 1) / 2);       // largest n with n(n+1)/2 <= m ...
        while (n * (n + 1) / 2 > m) n--;                         // ... corrected for floating-point error
        while ((n + 1) * (n + 2) / 2 <= m) n++;
        n++;                                                     // p was written by step n
        var j = m - (n - 1) * n / 2;                             // j-th letter appended on that step
        p = 2 * n - 2 - j;                                       // copied (reversed) from index 2n-2-j
    }
    return seed[(int)p];
}

// Extends the seed step by step until it holds at least minLength letters.
static string Grow(string seed, long minLength, out int steps)
{
    var sb = new StringBuilder(seed);
    steps = 0;
    while (sb.Length < minLength)
    {
        var n = ++steps;
        // Letters n .. 2n-1 (1-based) == indices n-1 .. 2n-2, appended in reverse.
        for (var i = 2 * n - 2; i >= n - 1; i--)
            sb.Append(sb[i]);
    }
    return sb.ToString();
}
