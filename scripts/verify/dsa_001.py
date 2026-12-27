#!/usr/bin/env python3
"""Independent verification of dsa-001 by running a real BFS."""
import json
import pathlib
import sys
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-001")
    lv = {x["id"]: x for x in prob["levels"]}
    edges = [(e["a"], e["b"]) for e in prob["visual"]["edges"]]
    adj = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    start = "A"
    visited = {start}
    q = deque([start])
    order = []
    dist = {start: 0}
    while q:
        u = q.popleft()
        order.append(u)
        for v in sorted(adj[u]):
            if v not in visited:
                visited.add(v)
                dist[v] = dist[u] + 1
                q.append(v)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 degree(A)", len(adj["A"]), lv["l1"]["answer"]["value"])
    check("l2 BFS order", order, lv["l2"]["answer"]["values"])
    check("l3 dist(A,F)", dist["F"], lv["l3"]["answer"]["value"])
    check("l4 count dist 2", sum(1 for d in dist.values() if d == 2), lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL dsa-001:", fails)
        sys.exit(1)
    print("PASS dsa-001: real BFS confirms order and distances")


if __name__ == "__main__":
    main()