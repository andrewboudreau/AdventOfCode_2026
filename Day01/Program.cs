// Day 1: Dusty Shed
// https://adventofcode.com/2026/day/1
//
// Count how often each container ID appears.
// Part 1: multiply the three MOST common IDs.
// Part 2: multiply the three LEAST common IDs.

var counts = ReadLines()
    .Select(int.Parse)
    .CountBy(id => id)
    .OrderByDescending(kv => kv.Value)
    .ToList();

var most = counts.Take(3).ToList();
var least = counts.TakeLast(3).ToList();

foreach (var (id, count) in most)
    Console.WriteLine($"  most common:  ID {id,4} appears {count} times");
foreach (var (id, count) in least)
    Console.WriteLine($"  least common: ID {id,4} appears {count} times");

static long Product(IEnumerable<KeyValuePair<int, int>> items) =>
    items.Aggregate(1L, (product, kv) => product * kv.Key);

Product(most).ToConsole(x => $"Part 1: {x}");
Product(least).ToConsole(x => $"Part 2: {x}");
