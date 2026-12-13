# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an Advent of Code 2026 solutions repository implemented in C# targeting .NET 11.

## Build and Run Commands

```bash
# Build the entire solution (0 warnings expected)
dotnet build AdventOfCode_2026.slnx

# Run a day. The working directory is the day's folder (RunWorkingDirectory), so input
# paths are relative to DayXX/; inputs are NOT copied to bin/.
dotnet run --project Day01 -- problem.txt
dotnet run --project Day01 -- sample.txt
dotnet run --project Day01                 # launch profile "Sample" (Properties/launchSettings.json)
dotnet run --project Day01 -lp Problem     # launch profile "Problem"

# Read the input from stdin instead (no argument, no launch profile)
dotnet run --project Day01 --no-launch-profile < Day01/sample.txt

# Regression check: Release build, then every DayXX/sample*.txt and problem.txt compared
# with tools/expected.json. Must end with "all answers match".
python tools/verify.py
python tools/verify.py Day03 Day07 --no-build
python tools/verify.py --update            # record answers for NEW inputs only; never to "fix" a mismatch
```

## Architecture

### Build setup
- `Directory.Build.props` (repo root) holds everything shared: `net11.0`, nullable, implicit usings, C# 15 (the
  SDK default, so no `LangVersion`), `InvariantGlobalization`, `TieredPGO=false`, analyzers. For every project except
  Day00 it also sets `OutputType=Exe`, `RunWorkingDirectory`, the reference to Day00 and the global usings
  `Day00`, `System.Text` and `static Day00.Input`. So every `.csproj` is just `<Project Sdk="Microsoft.NET.Sdk" />`.
- `global.json` requires an 11.0 SDK: 11.0.100 or any later 11.0 feature band (`rollForward: latestFeature`).
- One root `.editorconfig`. IDE0051/52/59/60 (unused members, values, parameters) are warnings in the build.

### Day00 - Shared Library
Small on purpose: add a helper here only when two or more days need it.
- **Input.cs** (`static Day00.Input`, globally imported): the input is the file named by the first command-line
  argument (relative to the current directory), else stdin. It is read once and cached.
  - `string[] ReadLines()` - every non-blank line (blank = empty or whitespace only).
  - `string[][] ReadRecords()` - blocks of lines separated by one or more blank lines; never yields an empty block.
- **Output.cs**: `value.ToConsole(x => $"Part 1: {x}")` writes one line.
- **ArrayExtensions.cs**: `Deconstruct` for exactly two elements: `var (id, rest) = line.Split('-');`
  (throws `FormatException` for any other count).
- **CharGrid.cs**: `readonly struct` over the input lines of a rectangular map, addressed `[row, col]` or
  `[(R, C)]`. `Height`, `Width`, `InBounds`, `At(r, c, outside)`, `Find(ch)` (cells in reading order),
  `Distances(start, open)` (BFS step counts, -1 = unreachable; `open` decides which characters can be entered),
  and `CharGrid.Steps` (N, E, S, W, so the opposite of `d` is `(d + 2) % 4`).

### Day## - Daily Solution Projects
Each day has its own console application project with:
- `DayXX.csproj` - one line, everything else comes from `Directory.Build.props`
- `Program.cs` - Solution code (top-level statements)
- `sample.txt` (and sometimes `sample2.txt`...) - Example input from the puzzle
- `problem.txt` - Actual puzzle input
- `Properties/launchSettings.json` - "Sample" / "Problem" launch profiles (identical in every day)
- `readme.md` - Problem summary (own words, never copied puzzle text), solution notes, answers
- `visualize.html` - Self-contained interactive canvas visualization (inputs inlined by `tools/embed_inputs.py`)
- `video/make_video.py` - Narrated explainer video definition; output `video/DayXX.mp4`
- `puzzle.local.md` - Local copy of the puzzle text for reference (gitignored; AoC asks that it not be redistributed)

### Input and Output Pattern
```csharp
var lines = ReadLines();                                         // string[]
var regions = ReadRecords().Select(r => new Region(r)).ToList(); // blank-line separated blocks
if (ReadRecords() is [var rules, var updates]) { ... }           // two-section input
var map = new CharGrid(ReadLines());                             // character map

part1.ToConsole(x => $"Part 1: {x}");
```
`tools/verify.py` compares only the output lines that start with `Part `; other output is free-form.

## Creating a New Day

1. Create folder `DayXX` with `DayXX.csproj` containing `<Project Sdk="Microsoft.NET.Sdk" />`, and add
   `<Project Path="DayXX/DayXX.csproj" />` to `AdventOfCode_2026.slnx`
2. Add `sample.txt` and `problem.txt`, and copy `Properties/launchSettings.json` from another day
3. Write the solution in `Program.cs` using top-level statements; print answers as `Part 1: ...` / `Part 2: ...`
4. Once the answers are accepted, record them with `python tools/verify.py DayXX --update` (it refuses to record a run
   that crashed) and check `python tools/verify.py` passes
5. Add `readme.md`, `visualize.html` and `video/make_video.py` (see below), then run `python tools/build_site.py`

## Visualizations and Videos

- Visualizers declare `<script type="text/plain" id="input-sample"></script>` / `id="input-problem"` placeholders; run `python tools/embed_inputs.py DayXX` to fill them from `sample.txt` / `problem.txt`. Style: AoC navy `#0f0f23`, green `#00cc00`, gold `#ffff66`; follow `Day01/visualize.html`.
- Videos use `tools/video/aocvideo.py`: a list of `Scene(narration, draw)`; `draw(img, d, p)` is called per frame with `p` 0→1. Narration via OpenAI `gpt-4o-mini-tts` (voice `cedar`), needs `OPENAI_API_KEY`; audio is cached in `tools/video/.tts-cache/`. `--snap` writes one PNG per scene to `video/build/` for layout checks. Follow `Day01/video/make_video.py`.
- After adding or updating a day, run `python tools/build_site.py` to regenerate `README.md` and `index.html`.
