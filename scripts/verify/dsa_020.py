#!/usr/bin/env python3
"""Independent verification of dsa-020 by running real Dijkstra with a priority queue."""
import heapq
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

EDGES = [("A", "B", 4), ("A", "C", 1), ("B", "C", 2), ("B", "D", 5),
         ("C", "D", 8), ("C", "E", 12), ("D", "E", 3)]
SRC = "A"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-020")
    lv = {x["id"]: x for x in prob["levels"]}
    adj = {}
    for u, v, w in EDGES:
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, []).append((u, w))
    dist = {v: float("inf") for v in adj}
    parent = {}
    dist[SRC] = 0
    pq = [(0, SRC)]
    order = []
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        order.append(u)
        for v, w in adj[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                parent[v] = (u, w)
                heapq.heappush(pq, (dist[v], v))

    tree_weight = sum(w for _, w in parent.values())
    all_weight = sum(w for _, _, w in EDGES)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 dist(A,B)", dist["B"], lv["l1"]["answer"]["value"])
    check("l2 dist(A,E)", dist["E"], lv["l2"]["answer"]["value"])
    check("l3 finalisation order", order, lv["l3"]["answer"]["values"])
    check("l4 non-tree edge weight", all_weight - tree_weight, lv["l4"]["answer"]["value"])
    check("visual order", order, prob["visual"]["order"])
    check("visual edges", sorted(EDGES), sorted((e["a"], e["b"], e["w"]) for e in prob["visual"]["edges"]))

    if fails:
        print("FAIL dsa-020:", fails)
        sys.exit(1)
    print("PASS dsa-020: real Dijkstra confirms distances, order and tree weight")


if __name__ == "__main__":
    main()
