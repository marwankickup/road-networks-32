"""32 Road Networks: multi-source Dijkstra per map, fastest Python entry."""
import os
from itertools import islice

try:
    from _heapq import heappop, heappush
except ImportError:  # pragma: no cover - _heapq ships with CPython
    from heapq import heappop, heappush


def solve_matrix(it, n, m, hubs, INF):
    """Dense maps: keep only the cheapest parallel road per ordered pair in a
    flat matrix, then relax whole rows. Wins when n*n is small next to m."""
    mat = [INF] * (n * n)
    eit = islice(it, 3 * m)
    for u, v, w in zip(eit, eit, eit):
        k = u * n + v
        if w < mat[k]:
            mat[k] = w
    dist = [INF] * n
    heap = []
    push = heappush
    pop = heappop
    for h in hubs:
        dist[h] = 0
        push(heap, h)
    cnt = 0
    total = 0
    while heap:
        e = pop(heap)
        d = e >> 13
        u = e & 8191
        if d != dist[u]:
            continue
        cnt += 1
        total += d
        if cnt == n:
            break
        base = u * n
        for v, w in enumerate(mat[base:base + n]):
            if w != INF:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
    return cnt, total


def solve_dial(adj, hubs, n, maxw, INF):
    """Dial's bucket Dijkstra for small weights: circular buckets indexed by
    distance & mask (bucket count is a power of two above maxw). A bitmask of
    non-empty buckets lets the current distance jump straight to the next
    queued distance, so long chains of small roads stay cheap."""
    size = 1
    while size <= maxw:
        size <<= 1
    mask = size - 1
    full = (1 << size) - 1
    buckets = [[] for _ in range(size)]
    dist = [INF] * n
    bits = 1  # bucket 0 holds the hubs
    for h in hubs:
        dist[h] = 0
        buckets[0].append(h)
    cnt = 0
    total = 0
    d = 0
    remaining = len(hubs)
    while remaining:
        i = d & mask
        b = buckets[i]
        if not b:
            r = (bits >> i) | ((bits << (size - i)) & full)
            d += (r & -r).bit_length() - 1
            i = d & mask
            b = buckets[i]
        while b:
            u = b.pop()
            if dist[u] != d:
                continue
            cnt += 1
            total += d
            remaining -= 1
            for ev in adj[u]:
                nd = d + (ev & 1048575)
                v = ev >> 20
                if nd < dist[v]:
                    if dist[v] == INF:
                        remaining += 1
                    dist[v] = nd
                    j = nd & mask
                    bj = buckets[j]
                    if not bj:
                        bits |= 1 << j
                    bj.append(v)
        bits &= ~(1 << i)
        d += 1
    return cnt, total


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    entries = os.listdir(in_dir)
    name = entries[0]
    for fn in entries:
        if fn.endswith(".in"):
            name = fn
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    # Stream the integers: map(int, ...) converts in C and islice bounds each
    # map's roads, so no giant int list or per-map slices are materialized.
    it = map(int, data.split())
    out_lines = []
    t = next(it)
    INF = 1 << 62
    for _ in range(t):
        n = next(it)
        m = next(it)
        s = next(it)
        hubs = list(islice(it, s))
        if m == 0:
            out_lines.append(f"{s} 0")
            continue
        if s == n:
            list(islice(it, 3 * m))  # every node is a hub: all distances 0
            out_lines.append(f"{n} 0")
            continue
        if n * n <= m:
            cnt, total = solve_matrix(it, n, m, hubs, INF)
            out_lines.append(f"{cnt} {total}")
            continue
        adj = [[] for _ in range(n)]
        maxw = 0
        eit = islice(it, 3 * m)
        for u, v, w in zip(eit, eit, eit):
            if u != v:  # a self-loop can never improve its own node
                adj[u].append((v << 20) | w)  # pack target+weight (w < 2^20)
                if w > maxw:
                    maxw = w
        if maxw <= 64:
            cnt, total = solve_dial(adj, hubs, n, maxw, INF)
            out_lines.append(f"{cnt} {total}")
            continue

        # Heap Dijkstra with packed entries (distance << 13 | node; n < 8192):
        # one int per entry beats tuple creation and tuple comparison.
        dist = [INF] * n
        heap = []
        push = heappush
        pop = heappop
        for h in hubs:
            dist[h] = 0
            push(heap, h)
        cnt = 0
        total = 0
        while heap:
            e = pop(heap)
            d = e >> 13
            u = e & 8191
            if d != dist[u]:
                continue
            cnt += 1
            total += d
            if cnt == n:
                break
            for ev in adj[u]:
                nd = d + (ev & 1048575)
                v = ev >> 20
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        out_lines.append(f"{cnt} {total}")

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(("\n".join(out_lines) + "\n").encode())


if __name__ == "__main__":
    main()
