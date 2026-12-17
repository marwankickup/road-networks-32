# 32 Road Networks

[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/marwankickup/road-networks-32/rank.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/marwankickup/road-networks-32/reward.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for [32 Road Networks](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5): multi-source Dijkstra over up to 32 directed weighted maps, reporting per map the reachable-node count and the sum of shortest distances from the nearest hub. Least CPU time wins.

## Approach

- **Streaming parse**: `map(int, data.split())` converts in C; `itertools.islice` bounds each map's roads so no giant int list or per-map slices are materialized.
- **Packed edges**: each road is one int, `(target << 20) | weight` (weights are below 2^20), in a list-of-lists adjacency built in a single `zip` pass. Self-loops are dropped — they can never improve their own node.
- **Packed heap**: Dijkstra entries are single ints, `(distance << 13) | node`, pushed/popped through the C `_heapq` module — no tuple creation or tuple comparison, and no `heapq.py` compile cost on the grader.
- **Dense maps** (`n*n <= m`): parallel roads are compressed to the cheapest per ordered pair in a flat matrix, then whole rows are relaxed.
- **Small weights** (max road length <= 64): Dial's bucket Dijkstra with circular buckets and a bitmask that jumps the current distance straight to the next queued bucket.
- **Trivial maps**: no roads answers `S 0`; every node a hub answers `N 0` without building anything.

Correctness was verified against an independent slow reference solver on the kit examples plus generated edge cases (isolated hubs, parallel roads, all-zero weights, distances past 2^32, dense 20-node maps with 11,000 roads, 5,000-node/25,000-road maps, 32-map tests at ~80,000 roads).
