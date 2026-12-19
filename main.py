from _heapq import heappush, heappop, heapify
from _json import make_scanner
import posix


class _Ctx:
    pass


_ctx = _Ctx()
_ctx.object_hook = None
_ctx.object_pairs_hook = None
_ctx.parse_int = int
_ctx.parse_float = float
_ctx.parse_constant = float
_ctx.memo = {}
_ctx.strict = True
_scan = make_scanner(_ctx)
_TAB = bytes.maketrans(b" \n", b",,")


def parse(data):
    try:
        body = data.translate(_TAB)
        if body[-1:] == b",":
            body = body[:-1]
        nums, _ = _scan((b"[" + body + b"]").decode(), 0)
        return nums
    except Exception:
        return list(map(int, data.split()))


def solve(data):
    nums = parse(data)
    if not nums:
        return ""
    INF = 1 << 62
    out = []
    ap_out = out.append
    i = 1
    for _ in range(nums[0]):
        n = nums[i]
        m = nums[i + 1]
        s = nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        j = i + 3 * m
        if m == 0 or s == n:
            ap_out(f"{s} 0")
            i = j
            continue
        us = nums[i:j:3]
        vs = nums[i + 1:j:3]
        ws = nums[i + 2:j:3]
        i = j
        adj = [[] for _ in range(n)]
        for u, v, w in zip(us, vs, ws):
            if u != v:
                adj[u].append((v << 20) | w)
        dist = [INF] * n
        seen = bytearray(n)
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
        heapify(heap)
        settled = 0
        total = 0
        hp = heappush
        hpop = heappop
        while heap:
            key = hpop(heap)
            u = key & 8191
            if seen[u]:
                continue
            seen[u] = 1
            d = key >> 13
            settled += 1
            total += d
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    hp(heap, (nd << 13) | v)
        ap_out(f"{settled} {total}")
    return "\n".join(out) + "\n"


def main():
    env = posix.environ
    iv = env.get(b"MAKEFUN_INPUT_DIR")
    ov = env.get(b"MAKEFUN_OUTPUT_DIR")
    indir = iv.decode() if iv else "/input"
    outdir = ov.decode() if ov else "/output"
    name = None
    try:
        for fn in posix.listdir(indir):
            if fn.endswith(".in"):
                try:
                    if posix.stat(indir + "/" + fn).st_mode & 0o170000 == 0o100000:
                        name = fn
                        break
                except OSError:
                    pass
    except OSError:
        name = None
    if name is None:
        data = b""
        while True:
            chunk = posix.read(0, 65536)
            if not chunk:
                break
            data += chunk
        if data:
            posix.write(1, solve(data).encode())
        return
    with open(indir + "/" + name, "rb") as f:
        data = f.read()
    res = solve(data)
    try:
        posix.mkdir(outdir)
    except OSError:
        pass
    with open(outdir + "/" + name[:-3] + ".out", "wb") as f:
        f.write(res.encode())


main()
posix._exit(0)
