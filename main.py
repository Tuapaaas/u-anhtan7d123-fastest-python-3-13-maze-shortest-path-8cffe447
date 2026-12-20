import os

# Byte-translation tables. A maze chunk (rows joined by LF) becomes a flat
# grid with stride C+1: each LF turns into a zero padding cell, so a step
# left/right off a row lands on padding instead of wrapping, and one extra
# zero row above and below stops vertical steps. Walls, padding and visited
# cells are all 0 in the unidirectional search; open cells are 1, E is 2.
_t = bytearray(256)
_t[46] = 1  # '.'
_t[69] = 2  # 'E'
_UNI = bytes(_t)
_t[83] = 1  # 'S'
_t[69] = 1
_BI = bytes(_t)
del _t


def solve_uni(chunk, w):
    """Level-by-level BFS from S over a padded byte grid of stride w."""
    g = bytearray(b"\0" * w + chunk.translate(_UNI) + b"\0" * (w + 1))
    fa = [chunk.find(83) + w]
    nf = []
    d = 0
    while fa:
        d += 1
        app = nf.append
        for i in fa:
            n = i - w
            b = g[n]
            if b:
                if b == 2:
                    return d
                g[n] = 0
                app(n)
            n = i - 1
            b = g[n]
            if b:
                if b == 2:
                    return d
                g[n] = 0
                app(n)
            n = i + 1
            b = g[n]
            if b:
                if b == 2:
                    return d
                g[n] = 0
                app(n)
            n = i + w
            b = g[n]
            if b:
                if b == 2:
                    return d
                g[n] = 0
                app(n)
        fa, nf = nf, fa
        del nf[:]
    return -1


def solve_bi(chunk, w):
    """Bidirectional BFS, expanding the smaller frontier one level at a
    time. S-side cells are marked 3, E-side cells 4, open cells are 1 and
    walls/padding 0. A cell of one side adjacent to a frontier cell of the
    other must sit in that other frontier (had it been expanded earlier,
    this cell would carry its mark), so the meeting edge gives an exact
    path length from the two frontier depths alone -- no distance arrays.
    """
    g = bytearray(b"\0" * w + chunk.translate(_BI) + b"\0" * (w + 1))
    s = chunk.find(83) + w
    e = chunk.find(69) + w
    g[s] = 3
    g[e] = 4
    fa = [s]
    fb = [e]
    la = lb = 0
    best = 1 << 30
    while fa and fb:
        if la + lb + 1 >= best:
            break
        if la + lb == 64 and len(fa) + len(fb) <= 4:
            # A corridor/perfect maze: both frontiers stay a cell or two
            # wide, so meeting in the middle saves nothing and the leaner
            # one-way search wins. Restart it; the probe visited ~64 cells.
            return solve_uni(chunk, w)
        if len(fa) <= len(fb):
            la += 1
            cand = la + lb
            nf = []
            app = nf.append
            for i in fa:
                n = i - w
                b = g[n]
                if b == 1:
                    g[n] = 3
                    app(n)
                elif b == 4 and cand < best:
                    best = cand
                n = i - 1
                b = g[n]
                if b == 1:
                    g[n] = 3
                    app(n)
                elif b == 4 and cand < best:
                    best = cand
                n = i + 1
                b = g[n]
                if b == 1:
                    g[n] = 3
                    app(n)
                elif b == 4 and cand < best:
                    best = cand
                n = i + w
                b = g[n]
                if b == 1:
                    g[n] = 3
                    app(n)
                elif b == 4 and cand < best:
                    best = cand
            fa = nf
        else:
            lb += 1
            cand = lb + la
            nf = []
            app = nf.append
            for i in fb:
                n = i - w
                b = g[n]
                if b == 1:
                    g[n] = 4
                    app(n)
                elif b == 3 and cand < best:
                    best = cand
                n = i - 1
                b = g[n]
                if b == 1:
                    g[n] = 4
                    app(n)
                elif b == 3 and cand < best:
                    best = cand
                n = i + 1
                b = g[n]
                if b == 1:
                    g[n] = 4
                    app(n)
                elif b == 3 and cand < best:
                    best = cand
                n = i + w
                b = g[n]
                if b == 1:
                    g[n] = 4
                    app(n)
                elif b == 3 and cand < best:
                    best = cand
            fb = nf
    return best if best < (1 << 30) else -1


def solve(chunk):
    # Dense mazes reward searching from both ends (the two balls meet long
    # before either covers the maze, and a shut-in S or E is found by its
    # own tiny frontier dying). Open, sparse or split mazes are faster with
    # the leaner one-way search, which never explores E's component.
    nl = chunk.find(10)
    c = nl if nl >= 0 else len(chunk)
    cells = ((len(chunk) + 1) // (c + 1)) * c
    if cells >= 8192 and chunk.count(35) * 100 >= cells * 27:
        return solve_bi(chunk, c + 1)
    return solve_uni(chunk, c + 1)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answers = [str(solve(chunk)) for chunk in data.rstrip(b"\n").split(b"\n\n")]
    os.makedirs("/output", exist_ok=True)
    out = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out, "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())


main()
