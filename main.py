"""Fastest single-source shortest-path solver — make.fun blitz entry.

Reads one case from /input/<id>.in (the only file in /input) and writes one
exact minimum total weight per query to /output/<id>.out. Standard input is
closed and standard output is not read, so everything goes through those
two files. Under grade-local --driver process the two directories arrive as
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR instead, and those take precedence
when set.

Input: first line N M Q, then M lines "u v w" (directed edge u -> v of
weight w), then Q lines "s t" (query). Output: Q lines, one per query in
input order, the exact minimum total weight as a decimal integer, or -1
when t is unreachable from s. s == t answers 0.

Method: group the queries by distinct source and run Dijkstra (heapq)
once per source, stopping as soon as every target of that source is
settled; repeated (s, t) pairs are answered from the same run. Exact
integers throughout — weights reach 10^12 and path totals about 10^16,
past what a 64-bit float holds exactly, so no floats anywhere. Parallel
edges need no de-duplication: Dijkstra relaxes each of them and keeps the
lightest path. Zero-weight edges and zero cycles are fine for Dijkstra
(all weights non-negative); a node is settled when popped with its final
distance, never when first reached.

Speed notes: the whole input file is read at once and parsed with
map(int, data.split()); the adjacency is a list of per-node lists of
(v, w) tuples; each Dijkstra allocates its distance list with one C-level
[INF] * N, localises heappush/heappop, and stops at the last target
instead of searching the whole reach. Sources with no outgoing edge are
skipped outright (every answer -1 except s == t, handled up front). When
the largest edge weight is tiny (<= 4), a Dial bucket Dijkstra replaces
the heap: all pending distances then lie in a window of that width, so a
circular bucket array of maxw + 1 lists gives O(1) push/pop and beats the
heap on the many-ties tests.

Python 3.13, standard library only, no network, no threads, no sleeps.
"""

import os
from collections import deque
from heapq import heappop, heappush

INF = 1 << 62


def _dijkstra_heap(src, targets, adj, n):
    """Dijkstra from src; stops once every node of targets is settled.

    Returns the distance list (INF where unreachable).
    """
    dist = [INF] * n
    dist[src] = 0
    heap = [(0, src)]
    remaining = len(targets)
    while heap:
        d, u = heappop(heap)
        if d != dist[u]:
            continue
        if u in targets:
            remaining -= 1
            if remaining == 0:
                break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heappush(heap, (nd, v))
    return dist


def _dijkstra_dial(src, targets, adj, n, maxw):
    """Dial's bucket Dijkstra for tiny integer weights (maxw <= 4).

    All pending distances lie within [cur, cur + maxw] of the smallest
    unsettled distance cur, so a circular bucket array of maxw + 1 lists
    distinguishes every live distance. A bucket is drained in snapshot
    passes: entries pushed during a pass with distance == cur (zero-weight
    edges from a node settled at cur) are settled by a repeat pass, and a
    pass that settles nothing leaves only entries with distance > cur.
    """
    nb = maxw + 1
    buckets = [deque() for _ in range(nb)]
    buckets[0].append(src)
    dist = [INF] * n
    dist[src] = 0
    remaining = len(targets)
    cur = 0
    while remaining:
        b = buckets[cur % nb]
        if not b:
            # advance to the next non-empty bucket; if none is reachable
            # from here, every remaining target is unreachable
            nxt = cur + 1
            found = False
            while nxt <= cur + maxw:
                if buckets[nxt % nb]:
                    found = True
                    break
                nxt += 1
            if not found:
                # buckets may still hold entries further out than cur+maxw
                # only as stale entries; scan the whole ring once
                for k in range(1, nb):
                    if buckets[(cur + k) % nb]:
                        found = True
                        nxt = cur + k
                        break
            if not found:
                break
            cur = nxt
            b = buckets[cur % nb]
        # drain bucket cur in snapshot passes
        while b:
            cnt = len(b)
            settled = 0
            for _ in range(cnt):
                u = b.popleft()
                if dist[u] < cur:
                    # stale entry: u was already settled at a smaller
                    # distance; drop it, or it would be re-appended forever
                    continue
                if dist[u] != cur:
                    # a live entry for a later distance (same bucket mod
                    # maxw + 1); keep it for its turn
                    b.append(u)
                    continue
                settled += 1
                if u in targets:
                    remaining -= 1
                    if remaining == 0:
                        return dist
                for v, w in adj[u]:
                    nd = cur + w
                    if nd < dist[v]:
                        dist[v] = nd
                        buckets[nd % nb].append(v)
            if settled == 0:
                break
        cur += 1
    return dist


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    in_name = names[0]
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    adj = [[] for _ in range(n)]
    maxw = 0
    i = 3
    for _ in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        if w > maxw:
            maxw = w
        adj[u].append((v, w))
    ans = [-1] * q
    by_src = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s == t:
            ans[qi] = 0
        else:
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(qi, t)]
            else:
                lst.append((qi, t))
    use_dial = 0 < m and maxw <= 4
    for src, qlist in by_src.items():
        if not adj[src]:
            continue  # no edge out: every answer stays -1
        targets = set(t for _, t in qlist)
        if use_dial:
            dist = _dijkstra_dial(src, targets, adj, n, maxw)
        else:
            dist = _dijkstra_heap(src, targets, adj, n)
        for qi, t in qlist:
            d = dist[t]
            if d != INF:
                ans[qi] = d
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write("\n".join(map(str, ans)).encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
