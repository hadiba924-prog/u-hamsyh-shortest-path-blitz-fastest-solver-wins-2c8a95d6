# Shortest Path Blitz — Fastest Solver

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hadiba924-prog/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hadiba924-prog/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

My entry for [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) — a pure-Python 3.13, standard-library-only solver for single-source shortest paths, built to be fast enough to win on CPU time.

## How it works

The program reads one case from `/input/<id>.in` and writes one exact
integer per query to `/output/<id>.out` (standard input and output are
not used). For each query `(s, t)` it prints the least total weight of a
directed path from `s` to `t`, or `-1` when `t` cannot be reached, and `0`
when `s` equals `t`.

Three ideas carry the speed:

1. **One search per source, not per query.** Queries are grouped by their
   source node, and Dijkstra's algorithm runs once per distinct source.
   A source asked about a thousand times is still searched once.
2. **Stop as soon as the answers are known.** The search for a source ends
   the moment every target asked from that source has been settled, so
   work is never spent exploring the rest of the graph.
3. **Repeated pairs are free.** Queries sharing the same `(s, t)` pair are
   grouped by target and answered from the same settled distance, so
   50,000 queries over 25 pairs cost about as much as 25.

Everything else is kept lean on purpose: the whole input file is split
and converted to integers in one bulk pass, the adjacency is a plain list
of `(neighbour, weight)` tuples, and the inner loop is a tight
`heapq` Dijkstra with exact Python integers — no floats anywhere, so
answers above 2^53 stay exact. Parallel edges, self-loops and
zero-weight cycles need no special cases: relaxation keeps the lightest
edge, and a node's distance is only trusted once it leaves the heap.

## Running it

```sh
python3.13 main.py
```

The program finds the single case file in `/input`, solves it, and writes
the answers to `/output/<id>.out`.

## Performance

On the public practice case (13,003 nodes, 27,207 edges, 10,000 queries
from 3 sources, cap 1,600 ms) the solver finishes in about 0.09 s of
in-process time on this machine — roughly 0.12 s including interpreter
start-up, far inside the cap. All four public examples reproduce their
reference outputs byte for byte.

## Correctness

The solver was built test-first: hand-written cases cover the single
node, `s == t`, unreachable targets, parallel edges (lightest first,
middle and last), zero-weight edges and cycles, self-loops, a longer
path lighter than a shorter one, a node first reached by a heavier edge,
answers above 2^53, and repeated query pairs. Random graphs are
cross-checked against an independent per-query Dijkstra reference, and
every case is run twice to confirm byte-identical output.

## Files

- `main.py` — the whole solver, standard library only.
- `README.md` — this file.
- `LICENSE` — MIT license.

## License

MIT — see `LICENSE`.
