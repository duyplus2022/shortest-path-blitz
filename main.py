import os
from heapq import heappop, heappush

INF_P = 1 << 200


def _bidir_pair(adj, radj, s, t, shift, mask, dp, db, settled,
                touched_f, touched_b, heap_f):
    """Bidirectional Dijkstra for one (s, t) pair.

    Forward state (dp, heap_f, settled, touched_f) is persistent across
    pairs of the same source and stays a valid partial Dijkstra state.
    Returns (answer, settled_b, settled_f_new, forward_exhausted);
    answer is None when the backward search is abandoned (caller then
    finishes this source with plain forward Dijkstra).
    """
    push = heappush
    pop = heappop
    db[t] = t
    touched_b.append(t)
    heap_b = [t]
    mu = INF_P
    settled_b = 0
    settled_f_new = 0
    exhausted = False

    while True:
        while heap_f and heap_f[0] != dp[heap_f[0] & mask]:
            pop(heap_f)
        while heap_b and heap_b[0] != db[heap_b[0] & mask]:
            pop(heap_b)
        if not heap_f:
            exhausted = True
            break
        if not heap_b:
            break
        topf = heap_f[0] >> shift
        topb = heap_b[0] >> shift
        if topf + topb >= mu:
            break
        if topf <= topb:
            x = pop(heap_f)
            u = x & mask
            d = x >> shift
            settled[u] = 1
            settled_f_new += 1
            du_b = db[u]
            if du_b != INF_P:
                cand = d + (du_b >> shift)
                if cand < mu:
                    mu = cand
            if u == t:
                mu = d
                break
            base = x - u
            for e in adj[u]:
                v = e & mask
                candp = base + e
                dv = dp[v]
                if candp < dv:
                    if dv == INF_P:
                        touched_f.append(v)
                    dp[v] = candp
                    push(heap_f, candp)
                    dvb = db[v]
                    if dvb != INF_P:
                        cand = (candp >> shift) + (dvb >> shift)
                        if cand < mu:
                            mu = cand
        else:
            if settled_b > 3 * settled_f_new + 512:
                for v in touched_b:
                    db[v] = INF_P
                touched_b.clear()
                return None, settled_b, settled_f_new, False
            x = pop(heap_b)
            u = x & mask
            d = x >> shift
            settled_b += 1
            du_f = dp[u]
            if du_f != INF_P:
                cand = d + (du_f >> shift)
                if cand < mu:
                    mu = cand
            if u == s:
                mu = d
                break
            base = x - u
            for e in radj[u]:
                v = e & mask
                candp = base + e
                dv = db[v]
                if candp < dv:
                    if dv == INF_P:
                        touched_b.append(v)
                    db[v] = candp
                    push(heap_b, candp)
                    dvf = dp[v]
                    if dvf != INF_P:
                        cand = (candp >> shift) + (dvf >> shift)
                        if cand < mu:
                            mu = cand

    for v in touched_b:
        db[v] = INF_P
    touched_b.clear()
    return (-1 if mu == INF_P else mu), settled_b, settled_f_new, exhausted


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    name = None
    for fn in sorted(os.listdir(in_dir)):
        if fn.endswith(".in"):
            name = fn
            break
    if name is None:
        return

    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    if not nums:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write("")
        return

    n = nums[0]
    m = nums[1]
    q = nums[2]

    ans = ["-1"] * q

    if q == 0:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write("")
        return

    # Fast path: no edges, only s == t can be reached.
    if m == 0:
        base = 3
        for i in range(q):
            if nums[base] == nums[base + 1]:
                ans[i] = "0"
            base += 2
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write("\n".join(ans))
            f.write("\n")
        return

    shift = (n - 1).bit_length() if n > 1 else 1
    mask = (1 << shift) - 1
    end_edges = 3 + 3 * m

    # Group queries by source, deduplicating (s, t) pairs.
    groups = {}
    q_end = end_edges + 2 * q
    for qi, (s, t) in enumerate(
            zip(nums[end_edges:q_end:2], nums[end_edges + 1:q_end:2])):
        if s == t:
            ans[qi] = "0"
        else:
            g = groups.get(s)
            if g is None:
                groups[s] = {t: [qi]}
            else:
                lst = g.get(t)
                if lst is None:
                    g[t] = [qi]
                else:
                    lst.append(qi)

    adj = [[] for _ in range(n)]
    adj_append = [lst.append for lst in adj]
    for u, v, w in zip(nums[3:end_edges:3], nums[4:end_edges:3],
                       nums[5:end_edges:3]):
        if u != v:
            adj_append[u]((w << shift) | v)
    # Reverse adjacency is built lazily, only if some source turns out
    # to have a reach large enough for bidirectional search to pay off.
    radj = None

    push = heappush
    pop = heappop
    # Packed distances: dp[v] = (dist[v] << shift) | v. A candidate via
    # edge e from settled x is simply (x - u) + e, and stale heap
    # entries are detected by one packed comparison.
    dp = [INF_P] * n
    db = [INF_P] * n
    settled = bytearray(n)
    is_target = bytearray(n)
    touched_f = []
    touched_b = []

    for s, targets in groups.items():
        dp[s] = s
        touched_f.append(s)
        heap_f = [s]
        for t in targets:
            is_target[t] = 1
        remaining = len(targets)

        # Phase 1: plain forward Dijkstra with a settle budget. Sources
        # with a small reach (the common case) finish here at grouped
        # cost; the forward state stays valid for later phases.
        settled_count = 0
        while heap_f and remaining and settled_count < 256:
            x = pop(heap_f)
            u = x & mask
            if x != dp[u]:
                continue
            settled[u] = 1
            settled_count += 1
            if is_target[u]:
                remaining -= 1
                if remaining == 0:
                    break
            base = x - u
            for e in adj[u]:
                v = e & mask
                candp = base + e
                dv = dp[v]
                if candp < dv:
                    if dv == INF_P:
                        touched_f.append(v)
                    dp[v] = candp
                    push(heap_f, candp)

        # Phase 2: only when the reach is clearly large and the target
        # count is small does bidirectional search beat finishing the
        # forward run.
        if remaining and heap_f and len(targets) <= 16 \
                and len(touched_f) > 512:
            if radj is None:
                radj = [[] for _ in range(n)]
                radj_append = [lst.append for lst in radj]
                for u, v, w in zip(nums[3:end_edges:3],
                                   nums[4:end_edges:3],
                                   nums[5:end_edges:3]):
                    if u != v:
                        radj_append[v]((w << shift) | u)
            cum_b = 0
            answered = set()
            for t, idxs in targets.items():
                if settled[t] or not heap_f:
                    continue
                res, sb, sf, exh = _bidir_pair(
                    adj, radj, s, t, shift, mask, dp, db, settled,
                    touched_f, touched_b, heap_f)
                settled_count += sf
                cum_b += sb
                if res is None:
                    break
                answered.add(t)
                if res >= 0:
                    val = str(res)
                    for qi in idxs:
                        ans[qi] = val
                if cum_b > settled_count + 512:
                    break
            for t in answered:
                is_target[t] = 0

        # Phase 3: finish any unsettled, unanswered targets with the
        # forward run.
        if remaining:
            remaining = 0
            for t in targets:
                if not settled[t] and is_target[t]:
                    remaining += 1
        while heap_f and remaining:
            x = pop(heap_f)
            u = x & mask
            if x != dp[u]:
                continue
            settled[u] = 1
            if is_target[u]:
                remaining -= 1
                if remaining == 0:
                    break
            base = x - u
            for e in adj[u]:
                v = e & mask
                candp = base + e
                dv = dp[v]
                if candp < dv:
                    if dv == INF_P:
                        touched_f.append(v)
                    dp[v] = candp
                    push(heap_f, candp)

        for t, idxs in targets.items():
            is_target[t] = 0
            if settled[t]:
                val = str(dp[t] >> shift)
                for qi in idxs:
                    ans[qi] = val

        for v in touched_f:
            dp[v] = INF_P
            settled[v] = 0
        touched_f.clear()

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
