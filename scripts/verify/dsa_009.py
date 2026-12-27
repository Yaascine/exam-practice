#!/usr/bin/env python3
"""Independent verification of dsa-009 by real traversal + storage-size accounting."""
import json
import pathlib
import sys
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

VERTS = list("ABCDEFG")
EDGES = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("E", "F"), ("E", "G"), ("F", "G")]


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-009")
    lv = {x["id"]: x for x in prob["levels"]}
    adj = {v: [] for v in VERTS}
    for u, v in EDGES:
        adj[u].append(v)
        adj[v].append(u)

    # components by BFS
    seen = set()
    comps = []
    for s in VERTS:
        if s in seen:
            continue
        comp = {s}
        q = deque([s])
        seen.add(s)
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    comp.add(v)
                    q.append(v)
        comps.append(comp)

    V, E = len(VERTS), len(EDGES)
    # storage accounting (cells): adjacency list V heads + 2E entries;
    # adjacency matrix V*V; incidence matrix V*E; distance matrix V*V.
    storage = {
        "Adjacency list": V + 2 * E,
        "Adjacency matrix": V * V,
        "Incidence matrix": V * E,
        "Complete distance matrix": V * V,
    }
    best = min(storage, key=storage.get)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 edge count", E, lv["l1"]["answer"]["value"])
    check("l2 components", len(comps), lv["l2"]["answer"]["value"])
    check("l3 largest component", max(len(c) for c in comps), lv["l3"]["answer"]["value"])
    check("l4 O(V+E) representation", best, lv["l4"]["answer"]["value"])
    check("visual edges", sorted(EDGES), sorted(tuple(sorted((e["a"], e["b"]))) for e in prob["visual"]["edges"]))

    if fails:
        print("FAIL dsa-009:", fails)
        sys.exit(1)
    print("PASS dsa-009: real BFS components and storage accounting confirm answers")


if __name__ == "__main__":
    main()
