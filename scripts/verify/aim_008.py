#!/usr/bin/env python3
"""Independent verification of aim-008: one k-means iteration recomputed from the
point coordinates (assignment, centroid update, and within-cluster SSE)."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

POINTS = [(0, 0), (1, 0), (0, 1), (4, 4), (5, 4), (4, 5)]
CENTROIDS = [(0.0, 0.0), (4.0, 4.0)]


def d2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-008")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    def eq(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got}, stored {exp}")
        if not ok:
            fails.append(name)

    assign = [0 if d2(p, CENTROIDS[0]) <= d2(p, CENTROIDS[1]) else 1 for p in POINTS]
    eq("l1 cluster of P2", assign[1] + 1, lv["l1"]["answer"]["value"])
    eq("l2 size cluster1", assign.count(0), lv["l2"]["answer"]["value"])

    new = []
    for c in range(2):
        members = [p for p, a in zip(POINTS, assign) if a == c]
        mx = sum(p[0] for p in members) / len(members)
        my = sum(p[1] for p in members) / len(members)
        new.append((mx, my))
    close("l3 new c1 x", new[0][0], lv["l3"]["answer"]["value"])
    close("l4 new c2 x", new[1][0], lv["l4"]["answer"]["value"])

    sse = sum(d2(p, new[a]) for p, a in zip(POINTS, assign))
    close("l5 total SSE", sse, lv["l5"]["answer"]["value"])

    if fails:
        print("FAIL aim-008:", fails)
        sys.exit(1)
    print("PASS aim-008: k-means assignment, centroids and SSE recomputed")


if __name__ == "__main__":
    main()