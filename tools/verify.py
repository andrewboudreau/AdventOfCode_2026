"""
Regression check: run every day on every input and compare answers to tools/expected.json.

    python tools/verify.py            # build (Release), run everything, compare
    python tools/verify.py --update   # record current output as the new expected answers
    python tools/verify.py Day03 Day07 --no-build

For each DayXX it runs the built DLL on sample*.txt and problem.txt. Lines that start with
"Part " are the answers and must match exactly; any other output is ignored. Exit code is
non-zero if any answer changed or a run failed. --update never records a run that failed.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = Path(__file__).with_name("expected.json")
CONFIG = "Release"


def answers(stdout: str) -> list[str]:
    return [l.rstrip() for l in stdout.splitlines() if l.startswith("Part ")]


def main(argv):
    update = "--update" in argv
    build = "--no-build" not in argv
    only = [a for a in argv if a.startswith("Day")]
    days = [d for d in sorted(ROOT.glob("Day[0-9][0-9]")) if d.name != "Day00" and (not only or d.name in only)]

    if build:
        r = subprocess.run(["dotnet", "build", str(ROOT / "AdventOfCode_2026.slnx"), "-c", CONFIG, "-v", "q",
                            "-nologo", "-clp:ErrorsOnly"], capture_output=True, text=True)
        if r.returncode:
            print(r.stdout, r.stderr)
            return 1

    expected = json.loads(EXPECTED.read_text()) if EXPECTED.exists() else {}
    failures, total_ms = 0, 0.0
    for d in days:
        # newest build wins, so a stale output folder from an older target framework is ignored
        dll = max((d / "bin" / CONFIG).glob(f"*/{d.name}.dll"), key=lambda p: p.stat().st_mtime, default=None)
        if dll is None:
            print(f"{d.name}: not built")
            failures += 1
            continue
        inputs = sorted(d.glob("sample*.txt"), key=lambda p: (len(p.name), p.name)) + [d / "problem.txt"]
        for inp in inputs:
            key = f"{d.name}/{inp.name}"
            t0 = time.perf_counter()
            r = subprocess.run(["dotnet", str(dll), str(inp)], capture_output=True, text=True, cwd=ROOT,
                               encoding="utf-8", errors="replace", timeout=600)
            ms = (time.perf_counter() - t0) * 1000
            total_ms += ms
            got = answers(r.stdout)
            if r.returncode:
                got.append(f"<exit {r.returncode}> {r.stderr.strip().splitlines()[0] if r.stderr.strip() else ''}")
            if update and r.returncode:
                status = f"FAILED, not recorded: {got[-1]}"
                failures += 1
            elif update:
                expected[key] = got
                status = "recorded"
            elif key not in expected:
                status = "NEW (no expected answers; run --update)"
                failures += 1
            elif got == expected[key]:
                status = "ok"
            else:
                status = f"CHANGED\n      expected {expected[key]}\n      got      {got}"
                failures += 1
            print(f"{key:<24} {ms:7.0f} ms  {status}")

    if update:
        EXPECTED.write_text(json.dumps(expected, indent=1) + "\n")
        print(f"wrote {EXPECTED.relative_to(ROOT)}")
    print(f"\n{'FAILED' if failures else 'all answers match'}"
          f"{f' ({failures} problems)' if failures else ''}, total {total_ms / 1000:.1f}s")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
