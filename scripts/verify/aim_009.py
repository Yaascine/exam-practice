#!/usr/bin/env python3
"""Independent verification of aim-009: single-linkage agglomerative clustering
simulated from the pairwise distances."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

PTS = {"A": (0, 0), "B": (1, 0), "C": (4, 0), "D": (6, 0)}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-009")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-9):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    close("l1 dist AB", dist(PTS["A"], PTS["B"]), lv["l1"]["answer"]["value"])
    close("l2 dist CD", dist(PTS["C"], PTS["D"]), lv["l2"]["answer"]["value"])

    # Simulate single-linkage merges.
    clusters = [[k] for k in PTS]  # each a list of point labels
    merge_order = []
    merge_dists = []
    while len(clusters) > 1:
        best = None
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                dmin = min(dist(PTS[a], PTS[b]) for a in clusters[i] for b in clusters[j])
                key = (dmin, "".join(sorted(clusters[i] + clusters[j])))
                if best is None or key < best[0]:
                    best = (key, i, j, dmin)
        _, i, j, dmin = best
        merged = sorted(clusters[i] + clusters[j])
        merge_order.append("".join(merged))
        merge_dists.append(dmin)
        clusters = [c for k, c in enumerate(clusters) if k not in (i, j)] + [merged]

    expected_order = lv["l3"]["answer"]["values"]
    ok = merge_order == expected_order
    print(f"  {'PASS' if ok else 'FAIL'} l3 merge order: computed {merge_order}, stored {expected_order}")
    if not ok:
        fails.append("l3 merge order")
    close("l4 final merge distance", merge_dists[-1], lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL aim-009:", fails)
        sys.exit(1)
    print("PASS aim-009: single-linkage merges simulated")


if __name__ == "__main__":
    main()