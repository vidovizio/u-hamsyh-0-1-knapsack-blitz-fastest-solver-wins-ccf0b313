import os
from bisect import bisect_right

INF = 1 << 62


def bundles(count):
    """Split a repeat count into 1, 2, 4, ... bundles (exact for 0/1 use)."""
    out = []
    k = 1
    while count > 0:
        take = k if k < count else count
        out.append(take)
        count -= take
        k <<= 1
    return out


def solve_cap(ws, vs, W):
    """Exact DP over capacities; identical weights grouped + split."""
    groups = {}
    for wi, vi in zip(ws, vs):
        if vi:
            key = (wi, vi)
            groups[key] = groups.get(key, 0) + 1
    dp = [0] * (W + 1)
    for (wi, vi), cnt in groups.items():
        for k in bundles(cnt):
            bw = wi * k
            if bw > W:
                continue
            bv = vi * k
            tail = W + 1 - bw
            dp[bw:] = list(map(max, dp[bw:], [x + bv for x in dp[:tail]]))
    return dp[W]


def solve_val(ws, vs, W, vtot):
    """Exact DP over values: dp[v] = lightest weight reaching value v."""
    groups = {}
    for wi, vi in zip(ws, vs):
        if vi:
            key = (wi, vi)
            groups[key] = groups.get(key, 0) + 1
    dp = [INF] * (vtot + 1)
    dp[0] = 0
    for (wi, vi), cnt in groups.items():
        for k in bundles(cnt):
            bv = vi * k
            bw = wi * k
            tail = vtot + 1 - bv
            dp[bv:] = list(map(min, dp[bv:], [x + bw for x in dp[:tail]]))
    for v in range(vtot, 0, -1):
        if dp[v] <= W:
            return v
    return 0


def subsets(pairs):
    res = [(0, 0)]
    for wi, vi in pairs:
        res += [(w + wi, v + vi) for w, v in res]
    return res


def solve_mitm(ws, vs, W):
    """Meet in the middle for small usable counts."""
    pairs = list(zip(ws, vs))
    half = len(pairs) // 2
    left = subsets(pairs[:half])
    right = subsets(pairs[half:])
    right.sort()
    bw = []
    bv = []
    best = -1
    for w, v in right:
        if v > best:
            bw.append(w)
            bv.append(v)
            best = v
    ans = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def solve_pareto(ws, vs, W):
    """Fallback: nondominated (weight, value) frontier, exact for any case."""
    fw = [0]
    fv = [0]
    for wi, vi in zip(ws, vs):
        if vi == 0:
            continue
        mw = [w + wi for w in fw]
        mv = [v + vi for v in fv]
        nw = []
        nv = []
        i = j = 0
        la, lb = len(fw), len(mw)
        best = -1
        while i < la or j < lb:
            if j >= lb or (i < la and fw[i] <= mw[j]):
                w, v = fw[i], fv[i]
                i += 1
            else:
                w, v = mw[j], mv[j]
                j += 1
            if w <= W and v > best:
                nw.append(w)
                nv.append(v)
                best = v
        fw, fv = nw, nv
    return fv[-1]


def solve_case(ws, vs, W, tot_w, tot_v):
    """ws/vs: usable items only (weight <= W); totals precomputed."""
    if not ws:
        return 0
    if tot_w <= W:
        return tot_v
    n = len(ws)
    if n <= 30:
        return solve_mitm(ws, vs, W)
    cap_cost = n * W
    val_cost = n * tot_v
    if cap_cost <= val_cost:
        if cap_cost <= 4_000_000:
            return solve_cap(ws, vs, W)
    elif val_cost <= 4_000_000:
        return solve_val(ws, vs, W, tot_v)
    return solve_pareto(ws, vs, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        ws = []
        vs = []
        tot_w = 0
        tot_v = 0
        end = pos + 2 * n
        for k in range(pos, end, 2):
            w = nums[k]
            if w <= W:
                v = nums[k + 1]
                ws.append(w)
                vs.append(v)
                tot_w += w
                tot_v += v
        pos = end
        out.append(str(solve_case(ws, vs, W, tot_w, tot_v)))
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
