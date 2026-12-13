# AdventOfCode 2026

**[View Interactive Visualizations](https://andrewboudreau.github.io/AdventOfCode_2026/)**

Every day has a C# solution, an interactive browser visualization, and a short narrated
video that explains how the solution works.

## Build & Run

```bash
# Build entire solution
dotnet build AdventOfCode_2026.slnx

# Run a day (the input path is relative to the day's folder)
dotnet run --project Day01 -- problem.txt
dotnet run --project Day01 -- sample.txt

# Check every day against the recorded answers (tools/expected.json)
python tools/verify.py
```

## Project Structure

| Folder | Description |
|--------|-------------|
| Day00  | Shared library: `Input` (`ReadLines`, `ReadRecords`), `Output` (`ToConsole`), `CharGrid` (character maps with BFS) |
| Day01+ | Daily puzzle solutions (`Program.cs`, `readme.md`, `visualize.html`, `video/`) |
| tools/video | `aocvideo.py`, the toolkit that renders the narrated explainer videos |
| tools  | `verify.py` (regression check of every answer), `embed_inputs.py` (inlines inputs into visualizers), `build_site.py` (regenerates this README and `index.html`) |

## Solutions

| Day | Puzzle | Solved | Solution |
|-----|--------|-------|----------|
| 1 | [Dusty Shed](https://adventofcode.com/2026/day/1) | Parts 1 & 2 | [Day01](Day01/) · [viz](Day01/visualize.html) · [video](Day01/video/Day01.mp4) |
| 2 | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | Parts 1 & 2 | [Day02](Day02/) · [viz](Day02/visualize.html) · [video](Day02/video/Day02.mp4) |
| 3 | [Foggy Forest](https://adventofcode.com/2026/day/3) | Parts 1 & 2 | [Day03](Day03/) · [viz](Day03/visualize.html) · [video](Day03/video/Day03.mp4) |
| 4 | [Perilous Pier](https://adventofcode.com/2026/day/4) | Parts 1 & 2 | [Day04](Day04/) · [viz](Day04/visualize.html) · [video](Day04/video/Day04.mp4) |
| 5 | [Rhythmic Factory](https://adventofcode.com/2026/day/5) | Parts 1 & 2 | [Day05](Day05/) · [viz](Day05/visualize.html) · [video](Day05/video/Day05.mp4) |
| 6 | [Obscured Airfield](https://adventofcode.com/2026/day/6) | Parts 1 & 2 | [Day06](Day06/) · [viz](Day06/visualize.html) · [video](Day06/video/Day06.mp4) |
| 7 | [Lava Flows](https://adventofcode.com/2026/day/7) | Parts 1 & 2 | [Day07](Day07/) · [viz](Day07/visualize.html) · [video](Day07/video/Day07.mp4) |
| 8 | [Word Pass](https://adventofcode.com/2026/day/8) | Parts 1 & 2 | [Day08](Day08/) · [viz](Day08/visualize.html) · [video](Day08/video/Day08.mp4) |
| 9 | [Peaceful Parlor](https://adventofcode.com/2026/day/9) | Parts 1 & 2 | [Day09](Day09/) · [viz](Day09/visualize.html) · [video](Day09/video/Day09.mp4) |
| 10 | [Icy Expanse](https://adventofcode.com/2026/day/10) | Parts 1 & 2 | [Day10](Day10/) · [viz](Day10/visualize.html) · [video](Day10/video/Day10.mp4) |
| 11 | [Sprawling Warehouse](https://adventofcode.com/2026/day/11) | Parts 1 & 2 | [Day11](Day11/) · [viz](Day11/visualize.html) · [video](Day11/video/Day11.mp4) |
| 12 | [Unfathomable Workshop](https://adventofcode.com/2026/day/12) | Parts 1 & 2 | [Day12](Day12/) · [viz](Day12/visualize.html) · [video](Day12/video/Day12.mp4) |

## Videos

Each `DayXX/video/make_video.py` describes a handful of scenes (narration plus an animated
drawing function). `tools/video/aocvideo.py` speaks the narration with OpenAI's
`gpt-4o-mini-tts` model, times each scene to its audio, draws the frames with Pillow, and
encodes the result with ffmpeg.

```bash
# needs OPENAI_API_KEY, ffmpeg, Pillow
python Day01/video/make_video.py            # full render -> Day01/video/Day01.mp4
python Day01/video/make_video.py --snap     # one PNG per scene, for layout checks
python Day01/video/make_video.py --preview  # 1 fps, no narration
```

[2026 Advent of Code](https://adventofcode.com/2026) Solutions in C#
