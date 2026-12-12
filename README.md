# Shortest Path Blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/duyplus2022/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/duyplus2022/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Python](https://img.shields.io/badge/Python-3.13-green)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast exact shortest-path solver for the [Make.fun](https://make.fun) Shortest Path Blitz bounty: grouped per-source Dijkstra with early exit, exact integer answers.

## Approach

- Parse the whole case once with `bytes.split` and `map(int, ...)`, building adjacency lists of `(v, w)` pairs. Parallel edges, self-loops and zero-weight edges are all kept.
- Group queries by source and run one binary-heap Dijkstra per distinct source instead of one search per query.
- Stop each search as soon as every target asked from that source is settled, so work never goes past the last needed answer.
- Distances stay exact Python integers, so answers past 2^53 (up to about 10^16) print exactly.
- A stamp array reuses one distance list across sources, avoiding a fresh O(N) allocation for each of many sources.
- `s == t` answers 0 immediately; targets never settled answer -1.
- Duplicate queries share one settled distance through a per-source target map, so repeated pairs cost nothing extra.

## Run

The program reads the single case in `MAKEFUN_INPUT_DIR` (default `/input`) and writes answers to `MAKEFUN_OUTPUT_DIR` (default `/output`), one line per query in input order.

```sh
python3.13 -P -s main.py
```
