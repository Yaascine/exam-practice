#!/usr/bin/env python3
"""Independent verification of aim-002: majority-vote forest recomputed from the
prediction table, including robustness (minimum flips) and disagreement count."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

# Predictions table: trees T1..T5 for points A, B, C.
TABLE = {
    "A": [1, 1, 1, 0, 0],
    "B": [1, 0, 0, 0, 1],
    "C": [1, 1, 1, 1, 0],
}


def majority(votes):
    ones = sum(votes)
    zeros = len(votes) - ones
    return 1 if ones > zeros else 0


def min_flips_to_change(votes):
    pred = majority(votes)
    # Try flipping k predictions (brute force over subsets) until prediction changes.
    n = len(votes)
    for k in range(1, n + 1):
        from itertools import combinations
        for idxs in combinations(range(n), k):
            flipped = list(votes)
            for i in idxs:
                flipped[i] = 1 - flipped[i]
            if majority(flipped) != pred:
                return k
    return n


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-002")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def eq(name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got}, stored {exp}")
        if not ok:
            fails.append(name)

    preds = {p: majority(v) for p, v in TABLE.items()}
    eq("l1 votes class1 on A", sum(TABLE["A"]), lv["l1"]["answer"]["value"])
    eq("l2 forest class A", preds["A"], lv["l2"]["answer"]["value"])
    eq("l3 forest class B", preds["B"], lv["l3"]["answer"]["value"])
    eq("l4 min flips to change C", min_flips_to_change(TABLE["C"]), lv["l4"]["answer"]["value"])
    # T4 is index 3.
    disagree = sum(1 for p in TABLE if TABLE[p][3] != preds[p])
    eq("l5 T4 disagreements", disagree, lv["l5"]["answer"]["value"])

    if fails:
        print("FAIL aim-002:", fails)
        sys.exit(1)
    print("PASS aim-002: majority vote, robustness and disagreement recomputed")


if __name__ == "__main__":
    main()