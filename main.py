"""32 Road Networks: multi-source Dijkstra per map, fastest Python entry."""
import heapq
import os
import sys


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for fn in os.listdir(in_dir):
        if fn.endswith(".in"):
            name = fn
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    out_lines = []
    i = 1
    t = nums[0]
    for _ in range(t):
        n = nums[i]
        m = nums[i + 1]
        s = nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        adj = [[] for _ in range(n)]
        for _ in range(m):
            u = nums[i]
            v = nums[i + 1]
            w = nums[i + 2]
            i += 3
            adj[u].append((v, w))

        INF = 1 << 62
        dist = [INF] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heapq.heappush(heap, (0, h))
        cnt = 0
        total = 0
        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            cnt += 1
            total += d
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        out_lines.append(f"{cnt} {total}")

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(("\n".join(out_lines) + "\n").encode())


if __name__ == "__main__":
    main()
