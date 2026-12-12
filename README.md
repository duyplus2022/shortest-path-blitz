# shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/duyplus2022/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/duyplus2022/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fastest exact shortest-path solver for the make.fun Shortest Path Blitz
bounty: directed graph, non-negative integer weights, many queries.

## Run it

Reads the single case in `MAKEFUN_INPUT_DIR` (default `/input`, file
`*.in`) and writes answers to `MAKEFUN_OUTPUT_DIR` (default `/output`)
as `<name>.out`, one exact integer distance per query, `-1` when the
target is unreachable.

## Approach

- One-pass parse of the whole input with `map(int, data.split())`.
- Packed-integer Dijkstra: edges are stored as `(w << shift) | v`,
  distances and heap entries as `(dist << shift) | v`, with `shift`
  sized to the node count. A relaxation candidate is a single packed
  addition, and stale heap entries are detected by one packed
  comparison, so the hot loop compares plain ints instead of tuples.
- Queries are grouped by source and duplicate `(s, t)` pairs are
  deduplicated. Each source first runs plain forward Dijkstra with a
  small settle budget: sources with a small reach finish there at
  grouped cost, stopping as soon as every target is settled.
- When a source's reach turns out large and its target count is
  small, the remaining targets switch to bidirectional Dijkstra that
  reuses the persistent forward state; the reverse graph is built
  lazily only then, and a backward-work budget falls back to the
  forward run if the reverse side ever explodes.
- Distances reset in O(reached) via a touched list, never O(N) per
  source; self-loops are dropped at build time and `s == t` answers 0
  immediately. Distances stay exact Python ints, so totals past 2^53
  are reported precisely.

## Why this is fast

The hidden tests bound the total reach over distinct sources, so the
dominant costs are parsing, grouping, and heap work per reached edge.
Packing each edge and heap entry into a single int removes tuple
allocation and tuple comparison from the inner loop, the stale-entry
check is a single int comparison against the distance array, and the
early stop means a source never scans past its last settled target.
Only the standard library is used (`os`, `heapq`), and the output is
joined and written once.

## Correctness notes

Zero-weight edges, parallel edges, self-loops, disconnected graphs,
`M = 0`, and `s == t` are all handled: Dijkstra's invariant holds for
non-negative weights, parallel edges simply relax the same target more
than once, and unreachable targets keep the default answer `-1`.
Distances are never converted to floats, so answers beyond 2^53 stay
exact.
