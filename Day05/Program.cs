// Day 5: Rhythmic Factory
// https://adventofcode.com/2026/day/5
//
// A "fancy microwave" starts at 0 and has odd buttons (append a number,
// multiply, divide, replace digits, convert to octal, backspace). Collect every
// value reachable in at most three presses and sum the distinct ones.
//
// Breadth-first search over values: each round presses every button on every
// value found in the previous round. Values are deduplicated with a HashSet,
// so the frontier stays tiny.
//
// Part 2: unlimited presses, but the screen holds at most four digits; a press
// that would go past 9999 does nothing. So there are at most 10,000 states and
// the same search simply runs until no new values appear.

using System.Text.RegularExpressions;

var buttons = Regex.Matches(string.Join(" ", ReadLines()), @"\[([^\]]+)\]")
    .Select(m => Button.Parse(m.Groups[1].Value))
    .ToList();

Reachable(buttons, presses: 3).Sum().ToConsole(x => $"Part 1: {x}");

Reachable(buttons, presses: int.MaxValue, limit: 9999).Sum().ToConsole(x => $"Part 2: {x}");

// Every value reachable from 0 in at most `presses` button presses. A press whose
// result would exceed `limit` does nothing (it leaves the value unchanged, which
// is never new), so it is simply skipped.
static HashSet<long> Reachable(IReadOnlyList<Func<long, long>> buttons, int presses, long limit = long.MaxValue)
{
    var seen = new HashSet<long> { 0 };
    var frontier = new List<long> { 0 };
    for (int round = 0; round < presses && frontier.Count > 0; round++)
    {
        var next = new List<long>();
        foreach (var value in frontier)
            foreach (var press in buttons)
            {
                long result = press(value);
                if (result <= limit && seen.Add(result))
                    next.Add(result);
            }
        frontier = next;   // only newly-found values can lead somewhere new
    }
    return seen;
}

static class Button
{
    // Turn a button label (without the brackets) into a function on the display value.
    // Values are always non-negative, and the display is just the decimal digits of
    // the value, so "append" and "replace" can be done on the string form.
    public static Func<long, long> Parse(string label)
    {
        if (label == "oct")  return v => long.Parse(Convert.ToString(v, 8));
        if (label == "bksp") return v => v < 10 ? 0 : v / 10;
        if (label[0] == '*') { long a = long.Parse(label[1..]); return v => v * a; }
        if (label[0] == '/') { long a = long.Parse(label[1..]); return v => v / a; }
        if (label.Contains("->"))
        {
            var parts = label.Split("->");
            return v => long.Parse(v.ToString().Replace(parts[0], parts[1]));
        }
        // [A]: append A; a display of 0 is replaced (parsing "0A" drops the leading 0).
        return v => long.Parse(v.ToString() + label);
    }
}
