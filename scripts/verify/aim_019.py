#!/usr/bin/env python3
"""Independent verification of aim-019: fairness metrics recomputed from the two
confusion matrices (selection rates, disparate impact, TPRs, equal opportunity)."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

# (TP, FP, FN, TN)
A = (30, 10, 10, 50)
B = (20, 5, 20, 55)


def metrics(cm):
    tp, fp, fn, tn = cm
    total = tp + fp + fn + tn
    sel = (tp + fp) / total
    tpr = tp / (tp + fn)
    return sel, tpr


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-019")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-9):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    selA, tprA = metrics(A)
    selB, tprB = metrics(B)
    di = min(selA, selB) / max(selA, selB)

    close("l1 selection rate A", selA, lv["l1"]["answer"]["value"])
    close("l2 selection rate B", selB, lv["l2"]["answer"]["value"])
    close("l3 disparate impact", di, lv["l3"]["answer"]["value"])
    close("l4 TPR A", tprA, lv["l4"]["answer"]["value"])
    close("l5 TPR B", tprB, lv["l5"]["answer"]["value"])
    close("l6 equal-opportunity diff", tprA - tprB, lv["l6"]["answer"]["value"])

    if fails:
        print("FAIL aim-019:", fails)
        sys.exit(1)
    print("PASS aim-019: fairness metrics recomputed from confusion matrices")


if __name__ == "__main__":
    main()