#!/usr/bin/env python3
"""Independent verification of dsa-021 by running real Prim's algorithm."""
import heapq
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

EDGES = [("A", "B", 6), ("A", "C", 1), ("A", "D", 5), ("B", "C", 5), ("B", "E", 3),
         ("C", "D", 5), ("C", "E", 6), ("C", "F", 4), ("D", "F", 2), ("E", "F", 6)]


def prim(edges, start):
    adj = {}
    for u, v, w in edges:
        name = "-".join(sorted((u, v)))
        adj.setdefault(u, []).append((w, name, v))
        adj.setdefault(v, []).append((w, name, u))
    tree = {start}
    join_order = [start]
    pq = [(w, name, v) for w, name, v in adj[start]]
    heapq.heapify(pq)
    added = []
    while pq and len(tree) < len(adj):
        w, name, v = heapq.heappop(pq)
        if v in tree:
            continue
        tree.add(v)
        join_order.append(v)
        added.append((name, w))
        for item in adj[v]:
            if item[2] not in tree:
                heapq.heappush(pq, item)
    assert len(tree) == len(adj), "graph not connected"
    return added, join_order


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-021")
    lv = {x["id"]: x for x in prob["levels"]}
    added, join_order = prim(EDGES, "A")
    weight = sum(w for _, w in added)
    variant_edges = [(u, v, 7 if {u, v} == {"B", "C"} else w) for u, v, w in EDGES]
    variant_added, _ = prim(variant_edges, "A")
    variant_weight = sum(w for _, w in variant_added)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 edge order", [n for n, _ in added], lv["l1"]["answer"]["values"])
    check("l2 MST weight", weight, lv["l2"]["answer"]["value"])
    check("l3 edges not in MST", len(EDGES) - len(added), lv["l3"]["answer"]["value"])
    check("l4 MST weight with B-C=7", variant_weight, lv["l4"]["answer"]["value"])
    check("visual vertex order", join_order, prob["visual"]["order"])
    check("visual edges", sorted(EDGES), sorted((e["a"], e["b"], e["w"]) for e in prob["visual"]["edges"]))

    if fails:
        print("FAIL dsa-021:", fails)
        sys.exit(1)
    print("PASS dsa-021: real Prim confirms edge order, weights and the what-if")


if __name__ == "__main__":
    main()
