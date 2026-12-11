"""64-Maze Blitz: fastest Python solver.

Reads one batch of mazes from /input/<id>.in and writes the shortest-path
length for each maze to /output/<id>.out (one integer per line, -1 when the
exit cannot be reached). Falls back to stdin/stdout when /input holds no
case file, so the listing's sample check also works.

Method: bidirectional breadth-first search, layer by layer, over a flat
grid padded with walls, so neighbour indices need no bounds checks. The
grid is kept as bytes; a 256-byte translate table turns it into a 0/1 map
(walls pre-marked) in C speed, and one int per cell records which search
reached it and at what distance (positive from 'S', negative from 'E').
The search expands the smaller frontier first; a meeting of the two
searches gives a candidate answer, and the search stops once both sides
have expanded far enough that no undiscovered path can beat it. If either
frontier empties with no meeting, the other endpoint lies outside that
side's fully explored component, so the exit is unreachable. Only the
standard library is used.
"""

import os
import sys

_HASH = 35  # ord('#')
_TABLE = bytes(1 if i == _HASH else 0 for i in range(256))


def _bfs(grid, start, goal, width):
    """Shortest steps from start to goal on the padded grid, or -1."""
    dist = list(grid.translate(_TABLE))
    dist[start] = 2
    dist[goal] = -2
    front_s = [start]
    front_e = [goal]
    ds = de = 0
    best = None
    while front_s and front_e:
        if len(front_s) <= len(front_e):
            ds += 1
            nxt = []
            append = nxt.append
            nd = ds + 2
            for u in front_s:
                v = u - 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv < 0 and (best is None or ds - dv - 2 < best):
                    best = ds - dv - 2
                v = u + 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv < 0 and (best is None or ds - dv - 2 < best):
                    best = ds - dv - 2
                v = u - width
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv < 0 and (best is None or ds - dv - 2 < best):
                    best = ds - dv - 2
                v = u + width
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv < 0 and (best is None or ds - dv - 2 < best):
                    best = ds - dv - 2
            front_s = nxt
        else:
            de += 1
            nxt = []
            append = nxt.append
            nd = -(de + 2)
            for u in front_e:
                v = u - 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv > 1 and (best is None or de + dv - 2 < best):
                    best = de + dv - 2
                v = u + 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv > 1 and (best is None or de + dv - 2 < best):
                    best = de + dv - 2
                v = u - width
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv > 1 and (best is None or de + dv - 2 < best):
                    best = de + dv - 2
                v = u + width
                dv = dist[v]
                if dv == 0:
                    dist[v] = nd
                    append(v)
                elif dv > 1 and (best is None or de + dv - 2 < best):
                    best = de + dv - 2
            front_e = nxt
        if best is not None and best <= ds + de:
            return best
    return -1 if best is None else best


def solve(data):
    """data: the whole input file as bytes. Returns the answers as bytes."""
    toks = data.split()
    total = int(toks[0])
    pos = 1
    out = []
    append_out = out.append
    for _ in range(total):
        rows = int(toks[pos])
        cols = int(toks[pos + 1])
        pos += 2
        width = cols + 2
        border = b"#" * width
        grid = border + b"".join(
            b"#" + toks[pos + i] + b"#" for i in range(rows)
        ) + border
        pos += rows
        start = grid.find(b"S")
        goal = grid.find(b"E")
        append_out(_bfs(grid, start, goal, width))
    return ("\n".join(map(str, out)) + "\n").encode()


def main():
    # The harness mounts the case at /input and the answers at /output in
    # its sandbox; on drivers without mounts it names the same directories
    # through MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR instead.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    case = None
    for name in names:
        if name.endswith(".in"):
            case = name
            break
    if case is None and names:
        case = names[0]
    if case is not None:
        with open(os.path.join(in_dir, case), "rb") as fh:
            data = fh.read()
        answers = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        # NOTE: do NOT chmod the output directory. The grader's /output is
        # a root-owned mount, so os.chmod(out_dir, ...) raises EPERM and
        # the program exits 1 in the grader. The output FILE chmod below
        # (0o644) is fine and stays: files must be world-readable whatever
        # this machine's umask is.
        stem = case[:-3] if case.endswith(".in") else case
        out_path = os.path.join(out_dir, stem + ".out")
        with open(out_path, "wb") as fh:
            fh.write(answers)
        os.chmod(out_path, 0o644)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
