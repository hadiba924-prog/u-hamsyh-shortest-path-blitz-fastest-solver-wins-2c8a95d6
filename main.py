"""Fastest single-source shortest-path solver.

Reads one case from /input/<id>.in and writes one exact integer per query
to /output/<id>.out.  Queries are grouped by their source node; Dijkstra's
algorithm (binary heap, exact Python integers) runs once per distinct source
and stops as soon as every target asked from that source is settled.
Repeated (source, target) pairs are answered from one run.

Design notes:
  * Bulk input parsing: the whole file is split once and mapped to ints,
    then consumed by index -- no per-line I/O in the hot path.
  * Adjacency is a plain list of (neighbour, weight) tuples per node; the
    relaxation loop unpacks them directly, which measured faster than a
    flat CSR layout on the practice case.
  * A fresh distance list per source is cheaper than a shared array with
    a touched/seen bookkeeping pass (measured on the practice case and on
    a synthetic many-sources case).
  * Distances are exact ints throughout: no floats anywhere, so answers
    above 2**53 stay exact.  INF = 2**62 exceeds any possible path
    (at most 24,999 edges of at most 10**12 each, under 2.5e16).
  * Parallel edges, self-loops and zero-weight cycles need no special
    handling: relaxation keeps the lightest edge, a node's distance is
    only final when popped from the heap, and s == t is answered 0
    without running the search.
"""

import heapq
import os

INF = 1 << 62


def solve(input_path, output_path):
    with open(input_path, "rb") as f:
        nums = list(map(int, f.read().split()))

    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        adj[u].append((v, w))

    # Group query indices by source, so each source is searched once.
    # A dict keyed by source (rather than a list over all N nodes) means
    # the per-source loop below visits only sources that are actually
    # asked about -- on tests with few sources among many nodes this
    # skips the O(N) scan over empty buckets entirely.
    by_source = {}
    for k in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s in by_source:
            by_source[s].append((t, k))
        else:
            by_source[s] = [(t, k)]

    ans = [""] * q
    heappush = heapq.heappush
    heappop = heapq.heappop

    for s, queries in by_source.items():
        # Group by target: repeated (s, t) pairs share one answer.
        by_target = {}
        for t, k in queries:
            if t in by_target:
                by_target[t].append(k)
            else:
                by_target[t] = [k]
        # s == t is 0 by definition, no search needed.
        if s in by_target:
            for k in by_target.pop(s):
                ans[k] = "0"
        if not by_target:
            continue

        dist = [INF] * n
        dist[s] = 0
        pq = [(0, s)]
        remaining = len(by_target)
        while pq and remaining:
            d, u = heappop(pq)
            if d != dist[u]:
                continue
            targets = by_target.pop(u, None)
            if targets is not None:
                text = str(d)
                for k in targets:
                    ans[k] = text
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(pq, (nd, v))
        # Anything never settled is unreachable from this source.
        for idxs in by_target.values():
            for k in idxs:
                ans[k] = "-1"

    with open(output_path, "w") as f:
        f.write("\n".join(ans))
        f.write("\n")


def main():
    input_dir = "/input"
    output_dir = "/output"
    names = sorted(os.listdir(input_dir))
    case_id = names[0]
    os.makedirs(output_dir, exist_ok=True)
    solve(
        os.path.join(input_dir, case_id),
        os.path.join(output_dir, case_id.rsplit(".in", 1)[0] + ".out"),
    )


if __name__ == "__main__":
    main()
