"""64-Maze Blitz: Fastest Python Solver Wins — entry entrypoint.

Reads a batch of grid mazes and writes, for each maze, the minimum
number of 4-directional steps from ``S`` to ``E`` (or ``-1`` when the
exit cannot be reached).

Two run modes, matching the bounty's spec:

* File mode — when ``/input`` holds ``<id>.in`` files, each file is
  solved and its answers land in ``/output/<id>.out``, one per line.
* Stream mode — otherwise the batch is read from stdin and the answers
  are printed to stdout, one per line (the bounty's sample check uses
  this mode).

The solver is a level-by-level breadth-first search over a flat grid:
the maze is kept as one string, the frontier as a plain list of cell
indices, and visited marks in a bytearray, which keeps even a full
batch of 64 mazes of 120x120 comfortably inside the time limit.
"""

import os
import sys
from pathlib import Path

INPUT_DIR = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

WALL = "#"


def solve_maze(rows: list[str]) -> int:
    """Return the shortest S-to-E step count for one maze, or -1."""
    height = len(rows)
    width = len(rows[0])
    grid = "".join(rows)
    start = grid.index("S")
    goal = grid.index("E")

    visited = bytearray(height * width)
    visited[start] = 1
    frontier = [start]
    steps = 0

    while frontier:
        if visited[goal]:
            return steps
        following = []
        append = following.append
        for idx in frontier:
            row, col = divmod(idx, width)
            if row > 0:
                nxt = idx - width
                if not visited[nxt] and grid[nxt] != WALL:
                    visited[nxt] = 1
                    append(nxt)
            if row + 1 < height:
                nxt = idx + width
                if not visited[nxt] and grid[nxt] != WALL:
                    visited[nxt] = 1
                    append(nxt)
            if col > 0:
                nxt = idx - 1
                if not visited[nxt] and grid[nxt] != WALL:
                    visited[nxt] = 1
                    append(nxt)
            if col + 1 < width:
                nxt = idx + 1
                if not visited[nxt] and grid[nxt] != WALL:
                    visited[nxt] = 1
                    append(nxt)
        frontier = following
        steps += 1
    return steps if visited[goal] else -1


def solve_batch(text: str) -> list[int]:
    """Solve every maze in one batch text and return the answers."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    total = int(lines[0])
    answers: list[int] = []
    pos = 1
    for _ in range(total):
        height, _width = (int(part) for part in lines[pos].split())
        pos += 1
        rows = lines[pos:pos + height]
        pos += height
        answers.append(solve_maze(rows))
    return answers


def run_files() -> bool:
    """Solve every ``*.in`` file in the input dir. True if any existed."""
    if not INPUT_DIR.is_dir():
        return False
    inputs = sorted(INPUT_DIR.glob("*.in"))
    if not inputs:
        return False
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for path in inputs:
        answers = solve_batch(path.read_text(encoding="utf-8"))
        out_path = OUTPUT_DIR / (path.stem + ".out")
        out_path.write_text(
            "".join(f"{answer}\n" for answer in answers), encoding="utf-8"
        )
    return True


def main(argv: list[str] | None = None) -> None:
    """Entry point. Optional argv overrides: input dir, output dir.

    ``python3 main.py <indir> <outdir>`` runs file mode against custom
    directories, which makes the exact grader layout testable locally;
    with no arguments the spec's ``/input`` -> ``/output`` paths (or the
    MAKEFUN_*_DIR environment overrides) are used.
    """
    global INPUT_DIR, OUTPUT_DIR
    args = sys.argv[1:] if argv is None else argv
    if len(args) >= 1:
        INPUT_DIR = Path(args[0])
    if len(args) >= 2:
        OUTPUT_DIR = Path(args[1])
    if run_files():
        return
    if not sys.stdin.isatty():
        text = sys.stdin.read()
        if text.strip():
            answers = solve_batch(text)
            sys.stdout.write("".join(f"{answer}\n" for answer in answers))


if __name__ == "__main__":
    main()
