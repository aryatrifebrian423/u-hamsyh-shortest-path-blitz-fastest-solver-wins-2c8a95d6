# Shortest Path Blitz — Fastest Solver Wins

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/aryatrifebrian423/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/aryatrifebrian423/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Built for the [make.fun Shortest Path Blitz bounty](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).

One program, `main.py`, answers a batch of exact single-source shortest-path
queries as fast as Python allows: it reads `/input/<id>.in`, writes one exact
minimum total weight per query to `/output/<id>.out`, and nothing else.
Python 3.13, standard library only, no network.

## How it works

1. **Parse once.** The whole input file is read at once and parsed with
   `map(int, data.split())`; the adjacency is a list of per-node lists of
   `(v, w)` tuples.
2. **Group by source.** Queries sharing a source are answered by one search,
   so 50,000 queries over 25 pairs cost 6 searches, not 50,000. Queries
   with `s == t` answer 0 up front; sources with no outgoing edge answer
   -1 without searching.
3. **Dijkstra, stopping early.** One Dijkstra (binary heap) per distinct
   source, stopping the moment that source's last target is settled —
   never searching past the last answer asked for. Distances are exact
   integers throughout: weights reach 10^12 and path totals about 10^16,
   past what a 64-bit float holds exactly, so no floats anywhere.
4. **Dial's buckets for tiny weights.** When the largest edge weight is
   at most 4, a circular bucket array of `maxw + 1` lists replaces the
   heap — every pending distance then lies within a window of that width,
   so push/pop are O(1). On the many-ties tests (weights 0, 1, 2) this
   runs about 1.8x faster than the heap on this machine.

Edge cases handled: parallel edges (each relaxed, the lightest path wins),
self-loops, zero-weight edges and zero cycles, unreachable targets (-1),
repeated query pairs, a source with no edge out, and answers past 2^53.

## Input and output

Input, read whole at once:

```text
N M Q
u v w          (M lines, directed edge u -> v of weight w)
s t            (Q lines, one query each)
```

Output: Q lines, one per query in input order, the exact minimum total
weight as a decimal integer, or -1 when unreachable.

## Run it

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

No dependencies, no build step, no arguments.
