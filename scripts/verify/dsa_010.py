#!/usr/bin/env python3
"""Independent verification of dsa-010 by real Kahn topological sort + shortest-cycle BFS."""
import heapq
import json
import pathlib
import sys
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

EDGES = [("B", "A"), ("B", "C"), ("A", "D"), ("C", "D"), ("C", "F"), ("D", "E"), ("F", "E")]
VERTS = list("ABCDEF")


def kahn(edges):
    indeg = {v: 0 for v in VERTS}
    adj = {v: [] for v in VERTS}
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    ready = [v for v in VERTS if indeg[v] == 0]
    heapq.heapify(ready)
    initial_ready = len(ready)
    order = []
    while ready:
        u = heapq.heappop(ready)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(ready, v)
    assert len(order) == len(VERTS), "graph is not a DAG"
    return order, initial_ready, indeg


def shortest_cycle(edges):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
    best = None
    for s in adj:
        # BFS from s; first return to s gives shortest cycle through s
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj.get(u, []):
                if v == s:
                    cand = dist[u] + 1
                    best = cand if best is None else min(best, cand)
                elif v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
    return best


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-010")
    lv = {x["id"]: x for x in prob["levels"]}
    order, initial_ready, _ = kahn(EDGES)
    indeg = {v: 0 for v in VERTS}
    for u, v in EDGES:
        indeg[v] += 1
    cyc = shortest_cycle(EDGES + [("E", "B")])

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 topological order", order, lv["l1"]["answer"]["values"])
    check("l2 indegree(D)", indeg["D"], lv["l2"]["answer"]["value"])
    check("l3 initial indegree-0 count", initial_ready, lv["l3"]["answer"]["value"])
    check("l4 shortest cycle after E->B", cyc, lv["l4"]["answer"]["value"])
    check("visual order", order, prob["visual"]["order"])
    check("visual edges", sorted(EDGES), sorted((e["a"], e["b"]) for e in prob["visual"]["edges"]))

    if fails:
        print("FAIL dsa-010:", fails)
        sys.exit(1)
    print("PASS dsa-010: real Kahn sort and cycle BFS confirm answers")


if __name__ == "__main__":
    main()
