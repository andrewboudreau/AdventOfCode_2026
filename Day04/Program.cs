// Day 4: Perilous Pier
// https://adventofcode.com/2026/day/4
//
// The printer repeats its instruction list until the barcode is long enough,
// so position i of the output is always instruction i % p (p = list length).
// A length p works if, for every residue class i % p, all of the *known*
// colours in that class agree ('?' matches anything). The answer for a
// barcode is the smallest such p; p = barcode length always works.
//
// Part 2: the whole file is really one barcode with stray newlines, so glue
// the lines together and solve that single ~20,000-character barcode. The same
// brute force works because most candidate lengths fail within a few cells.

var barcodes = ReadLines().ToList();

long part1 = barcodes.Sum(b => (long)MinInstructions(b));

part1.ToConsole(x => $"Part 1: {x}");

var giant = string.Concat(barcodes.Select(b => b.Trim()));
MinInstructions(giant).ToConsole(x => $"Part 2: {x}");

// Smallest period p (1..n) that is consistent with every known colour.
static int MinInstructions(string barcode)
{
    for (int p = 1; p < barcode.Length; p++)
        if (Fits(barcode, p))
            return p;
    return Math.Max(1, barcode.Length);
}

// Does a repeating pattern of length p reproduce every known colour?
// slot[r] remembers the first known colour seen at a position with i % p == r.
static bool Fits(string barcode, int p)
{
    Span<char> slot = p <= 256 ? stackalloc char[p] : new char[p];
    slot.Fill('?');
    for (int i = 0; i < barcode.Length; i++)
    {
        char c = barcode[i];
        if (c == '?') continue;
        ref char s = ref slot[i % p];
        if (s == '?') s = c;
        else if (s != c) return false;
    }
    return true;
}
