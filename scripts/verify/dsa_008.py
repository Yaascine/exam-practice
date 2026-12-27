#!/usr/bin/env python3
"""Independent verification of dsa-008 by running real recursive DFS + edge classification."""
import json
import pathlib
import sys
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

EDGES = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("C", "F"), ("D", "E"), ("E", "C")]


def dfs_classify(edges, start):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
    for u in adj:
        adj[u].sort()
    color = {}  # 0 white, 1 gray, 2 black
    order = []
    kinds = {}
    parent = {}

    def is_ancestor(u, v):
        # v is a proper descendant of u in the DFS tree?
        x = v
        while x in parent:
            x = parent[x]
            if x == u:
                return True
        return False

    # record tree parents during visit
    def visit2(u):
        color[u] = 1
        order.append(u)
        for v in adj.get(u, []):
            c = color.get(v, 0)
            if c == 0:
                kinds[(u, v)] = "tree"
                parent[v] = u
                visit2(v)
            elif c == 1:
                kinds[(u, v)] = "back"
            else:
                kinds[(u, v)] = "forward" if is_ancestor(u, v) else "cross"
        color[u] = 2

    visit2(start)
    return order, kinds


def reachable(edges, start):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
    seen = {start}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj.get(u, []):
            if v not in seen:
                seen.add(v)
                q.append(v)
    return seen


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-008")
    lv = {x["id"]: x for x in prob["levels"]}
    order, kinds = dfs_classify(EDGES, "A")
    back = sum(1 for k in kinds.values() if k == "back")
    tree = sum(1 for k in kinds.values() if k == "tree")
    reach_without_cf = reachable([e for e in EDGES if e != ("C", "F")], "A")

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 DFS order", order, lv["l1"]["answer"]["values"])
    check("l2 back edges", back, lv["l2"]["answer"]["value"])
    check("l3 tree edges", tree, lv["l3"]["answer"]["value"])
    check("l4 reachable without C->F", len(reach_without_cf), lv["l4"]["answer"]["value"])
    check("l5 class of A->C", kinds[("A", "C")], lv["l5"]["answer"]["value"].split()[0].lower())
    check("visual order", order, prob["visual"]["order"])
    check("visual edges", sorted(EDGES), sorted((e["a"], e["b"]) for e in prob["visual"]["edges"]))

    if fails:
        print("FAIL dsa-008:", fails)
        sys.exit(1)
    print("PASS dsa-008: real DFS confirms order, edge classes and reachability")


if __name__ == "__main__":
    main()
