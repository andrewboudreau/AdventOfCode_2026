# Day 4: Perilous Pier

[Puzzle Link](https://adventofcode.com/2026/day/4) · [Visualization](visualize.html) · [Video](video/Day04.mp4)

## Problem

Each input line is a damaged barcode: a string of colour letters (`r o y g b v`) where unreadable colours are `?`. A printer takes a short list of colours and repeats it until the barcode is long enough, and you pay per colour in the list. Find the shortest list that reproduces every *known* colour of each barcode (the `?` positions can come out as anything).

### Part 1
Sum the shortest list lengths over all barcodes.

### Part 2
The line breaks were a mistake: the whole file is a single barcode. Join every line together and find the shortest list for that one 20,000-character barcode.

## Solution

If the list has length `p`, position `i` of the printed barcode is always list entry `i % p`. So a length `p` works exactly when, within every residue class `i % p`, all the known colours are the same letter. The answer for one barcode is the smallest such `p`; `p = length` always works, and a barcode of only `?` needs just 1.

Barcodes are at most 8 characters long, so trying every `p` from 1 upward is instant:

```csharp
static int MinInstructions(string barcode)
{
    var slots = new char[barcode.Length];   // one scratch buffer shared by every candidate period
    for (int p = 1; p < barcode.Length; p++)
        if (Fits(barcode, slots.AsSpan(0, p)))
            return p;
    return Math.Max(1, barcode.Length);
}

static bool Fits(string barcode, Span<char> slot)
{
    int p = slot.Length;
    slot.Fill('?');
    for (int i = 0; i < barcode.Length; i++)
    {
        char c = barcode[i];
        if (c == '?') continue;
        ref char s = ref slot[i % p];
        if (s == '?') s = c;          // first known colour for this slot
        else if (s != c) return false; // two different colours want the same slot
    }
    return true;
}
```

Note that `p` does not have to divide the barcode length: the printer just cuts off the last repeat (`o??v???y` needs 5).

### Part 2

Same function, bigger string:

```csharp
var giant = string.Concat(barcodes);   // the lines were trimmed when they were read
MinInstructions(giant).ToConsole(x => $"Part 2: {x}");
```

Trying every `p` looks like O(n²), but a wrong `p` is rejected as soon as the pattern wraps around and two known colours land in the same slot, which in this input always happens within a few dozen cells after position `p`. So the 1,573 failed candidates cost only about 1,574² / 2 ≈ 1.2 million cell checks, a few milliseconds. The example in `sample2.txt` needs 16.

## Visualization

[`visualize.html`](visualize.html) folds each barcode into rows of `p` cells. Red outlines mark the first pair of squares that need different colours from the same instruction. The first length that fits contributes to the running total. Each barcode keeps a fixed spot in the grid, and the histogram counts how many need each length.

Choose **Example** to follow individual attempts. Faster runs group several checks into each update. **Part 2** joins the lines and marks the first conflict for each rejected length.

## Video

The [narrated walkthrough](video/Day04.mp4) follows `??bg?v??` from one instruction through four, connects the folds to the C# remainder operator, and compares the last two attempts on the joined input. [Video source](video/make_video.py)

## Answers
- Part 1: `8124`
- Part 2: `1574`
