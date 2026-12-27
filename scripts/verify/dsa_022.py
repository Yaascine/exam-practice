#!/usr/bin/env python3
"""Independent verification of dsa-022 by running real Bellman-Ford."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "dsa.json"

EDGES = [("S", "A", 5), ("S", "B", 9), ("A", "B", 3), ("A", "C", 6), ("B", "C", 4),
         ("B", "D", 2), ("C", "D", 7), ("C", "B", -2), ("A", "D", 10)]
VERTS = ["S", "A", "B", "C", "D"]
SRC = "S"
INF = float("inf")


def bellman_ford(edges):
    dist = {v: INF for v in VERTS}
    dist[SRC] = 0
    passes = 0
    for _ in range(len(VERTS) - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        passes += 1
        if not changed:
            break
    # negative-cycle check: one more full pass must change nothing
    for u, v, w in edges:
        assert dist[u] == INF or dist[u] + w >= dist[v], "negative cycle detected"
    return dist, passes


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "dsa-022")
    lv = {x["id"]: x for x in prob["levels"]}
    dist, passes = bellman_ford(EDGES)
    cycle = [("S", "A"), ("A", "B"), ("B", "D"), ("D", "S")]
    weights = {(u, v): w for u, v, w in EDGES}
    weights[("D", "S")] = -11
    cycle_weight = sum(weights[e] for e in cycle)

    fails = []

    def check(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            fails.append(name)

    check("l1 dist(S,B)", dist["B"], lv["l1"]["answer"]["value"])
    check("l2 dist(S,D)", dist["D"], lv["l2"]["answer"]["value"])
    check("l3 passes executed", passes, lv["l3"]["answer"]["value"])
    check("l4 cycle weight with D->S=-11", cycle_weight, lv["l4"]["answer"]["value"])
    check("visual edges", sorted(EDGES), sorted((e["a"], e["b"], e["w"]) for e in prob["visual"]["edges"]))

    if fails:
        print("FAIL dsa-022:", fails)
        sys.exit(1)
    print("PASS dsa-022: real Bellman-Ford confirms distances, passes and cycle weight")


if __name__ == "__main__":
    main()
