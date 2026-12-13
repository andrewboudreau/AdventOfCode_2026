// Day 2: Fulminating Farmland
// https://adventofcode.com/2026/day/2
//
// Waypoints repeat in the cycle r o y g b v. Starting on a red waypoint, each
// instruction moves the robot forward to the NEXT waypoint of that colour, so
// the step length is the forward distance around the 6-colour cycle, where
// "same colour" means a full lap of 6 (never 0).
//
// Part 1: run the program as written and sum the steps.
// Part 2: rearrange the program greedily - before every move, pick the remaining
//         instruction that makes the longest hop - and sum the steps.

const string Colors = "roygbv";
const int N = 6;

// The program may be split across lines; treat it as one instruction stream.
var program = string.Concat(ReadLines().Select(l => l.Trim()));

// Forward distance from colour index `at` to the next waypoint of colour `target`.
int Hop(int at, int target) => (target - at + N) % N is var d && d == 0 ? N : d;

long Travel(string instructions)
{
    long total = 0;
    var at = Colors.IndexOf('r');              // the robot starts on red
    foreach (var c in instructions)
    {
        var target = Colors.IndexOf(c);
        if (target < 0) throw new InvalidDataException($"Unknown colour '{c}'");
        total += Hop(at, target);
        at = target;
    }
    return total;
}

// Greedy rearrangement. A hop of distance d from colour `at` always lands on colour
// (at + d) mod 6, so each distance belongs to exactly one colour: try d = 6, 5, ... 1
// and take the first colour that still has instructions left. No ties are possible.
string Rearrange(string instructions)
{
    var left = new int[N];
    foreach (var c in instructions) left[Colors.IndexOf(c)]++;

    var order = new System.Text.StringBuilder(instructions.Length);
    var at = Colors.IndexOf('r');
    for (var i = 0; i < instructions.Length; i++)
    {
        for (var d = N; d >= 1; d--)
        {
            var target = (at + d) % N;
            if (left[target] == 0) continue;
            left[target]--;
            order.Append(Colors[target]);
            at = target;
            break;
        }
    }
    return order.ToString();
}

Console.WriteLine($"  {program.Length} instructions");
Travel(program).ToConsole(x => $"Part 1: {x}");

var rearranged = Rearrange(program);
Console.WriteLine($"  rearranged: {(rearranged.Length > 40 ? rearranged[..40] + "..." : rearranged)}");
Travel(rearranged).ToConsole(x => $"Part 2: {x}");
