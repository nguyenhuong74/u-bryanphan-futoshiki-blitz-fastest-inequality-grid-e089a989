"""Futoshiki Blitz solver.

Design notes (self-review):
- Each cell keeps a bitmask domain (bit v set <=> value v+1 still possible).
- Propagation is queue-driven, not a full sweep: only cells whose domain
  shrank are re-examined. A singleton removes its value from row/column
  peers; an inequality a < b trims a below b's maximum and b above a's
  minimum, so bounds travel through empty cells (the crucial part --
  checking inequalities only against filled cells is far too slow).
- After the queue drains, hidden singles are scanned per row/column with
  two masks (seen-once / seen-twice): a value that fits in exactly one
  cell of a unit is forced there, and a value fitting nowhere is a
  contradiction. This costs O(N) bit ops per unit but cuts search nodes.
- Branching picks the smallest domain > 1 (MRV), tie-broken by static
  degree (peers + inequality neighbours), copying the domain list --
  at most 64 ints, cheaper than trail/undo bookkeeping in Python.
"""
import os
import sys

sys.setrecursionlimit(10000)


def solve_one(n, givens, ineqs):
    """givens: flat list length n*n (0=empty). ineqs: list of (a, b) cell
    indices meaning value[a] < value[b]. Returns flat solution list."""
    m = n * n
    full = (1 << n) - 1
    dom = [full] * m
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)

    # Static structure, built once per puzzle.
    peers = [[] for _ in range(m)]
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])
    for r in range(n):
        base = r * n
        for c in range(n):
            i = base + c
            p = peers[i]
            for cc in range(n):
                if cc != c:
                    p.append(base + cc)
            for rr in range(n):
                if rr != r:
                    p.append(rr * n + c)
    greater = [[] for _ in range(m)]  # greater[i]: cells that must exceed i
    smaller = [[] for _ in range(m)]  # smaller[i]: cells that must be below i
    for a, b in ineqs:
        greater[a].append(b)
        smaller[b].append(a)
    degree = [len(peers[i]) + 2 * (len(greater[i]) + len(smaller[i]))
              for i in range(m)]

    def propagate(dom, stack):
        """Shrink domains in place; return False on contradiction."""
        while True:
            while stack:
                i = stack.pop()
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton: evict from peers
                    nd_mask = ~d
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            pd &= nd_mask
                            if pd == 0:
                                return False
                            dom[p] = pd
                            stack.append(p)
                # Inequality bounds through this cell, filled or not.
                lo = (d & -d).bit_length() - 1   # smallest possible value idx
                hi = d.bit_length() - 1          # largest possible value idx
                # One formula covers the edges too: lo=0 keeps values > 0,
                # hi=n-1 keeps values < n-1. (Verified against the public
                # examples after simplifying the earlier branched version.)
                keep = full ^ ((1 << (lo + 1)) - 1)  # values > lo
                for g in greater[i]:
                    gd = dom[g]
                    ng = gd & keep
                    if ng != gd:
                        if ng == 0:
                            return False
                        dom[g] = ng
                        stack.append(g)
                keep = (1 << hi) - 1  # values < hi
                for s in smaller[i]:
                    sd = dom[s]
                    ns = sd & keep
                    if ns != sd:
                        if ns == 0:
                            return False
                        dom[s] = ns
                        stack.append(s)
            # Hidden singles: value fitting in one cell of a unit is forced.
            forced = False
            for unit in units:
                once = 0
                twice = 0
                singles = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                    if d & (d - 1) == 0:
                        singles |= d
                if once != full:
                    return False  # some value fits nowhere in this unit
                hidden = once & ~twice & ~singles
                while hidden:
                    bit = hidden & -hidden
                    hidden ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            dom[i] = bit
                            stack.append(i)
                            forced = True
                            break
            if not forced:
                return True

    def search(dom):
        # MRV branch cell.
        best = -1
        best_size = n + 1
        best_deg = -1
        for i in range(m):
            d = dom[i]
            if d & (d - 1):
                size = d.bit_count()
                if size < best_size or (size == best_size
                                        and degree[i] > best_deg):
                    best = i
                    best_size = size
                    best_deg = degree[i]
        if best < 0:
            return dom  # every cell decided
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best]):
                got = search(child)
                if got is not None:
                    return got
        return None

    if not propagate(dom, list(range(m))):
        return None
    solved = search(dom)
    if solved is None:
        return None
    return [d.bit_length() for d in solved]  # singleton bit v -> value v+1


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, ineqs)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = run(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(os.path.join(out_dir, out_name), "w") as fh:
            fh.write(result)
    else:
        # Local sample check only: stdin -> stdout.
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(run(data))


if __name__ == "__main__":
    main()
