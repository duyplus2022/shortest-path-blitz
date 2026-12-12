import os
import sys
from heapq import heappop, heappush


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    data = open(os.path.join(in_dir, name), "rb").read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    adj = [[] for _ in range(n)]
    i = 3
    end = 3 + 3 * m
    while i < end:
        adj[nums[i]].append((nums[i + 1], nums[i + 2]))
        i += 3
    by_source = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s in by_source:
            by_source[s].append((t, qi))
        else:
            by_source[s] = [(t, qi)]
    ans = ["-1"] * q
    inf = float("inf")
    dist = [inf] * n
    stamp = [0] * n
    mark = 0
    push = heappush
    pop = heappop
    for s, targets in by_source.items():
        need = {}
        for t, qi in targets:
            if t == s:
                ans[qi] = "0"
            elif t in need:
                need[t].append(qi)
            else:
                need[t] = [qi]
        if not need:
            continue
        mark += 1
        remaining = len(need)
        dist[s] = 0
        stamp[s] = mark
        heap = [(0, s)]
        while heap and remaining:
            d, u = pop(heap)
            if stamp[u] != mark or d != dist[u]:
                continue
            if u in need:
                text = str(d)
                for qi in need.pop(u):
                    ans[qi] = text
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if stamp[v] != mark or nd < dist[v]:
                    dist[v] = nd
                    stamp[v] = mark
                    push(heap, (nd, v))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
