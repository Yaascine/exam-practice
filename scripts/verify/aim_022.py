#!/usr/bin/env python3
"""Independent verification of aim-022: precision, recall, F1 and accuracy
recomputed from the confusion matrix."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

TP, FP, FN, TN = 6, 3, 1, 10


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-022")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    precision = TP / (TP + FP)
    recall = TP / (TP + FN)
    f1 = 2 * precision * recall / (precision + recall)
    accuracy = (TP + TN) / (TP + FP + FN + TN)

    close("l1 precision", precision, lv["l1"]["answer"]["value"])
    close("l2 recall", recall, lv["l2"]["answer"]["value"])
    close("l3 F1", f1, lv["l3"]["answer"]["value"])
    close("l4 accuracy", accuracy, lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL aim-022:", fails)
        sys.exit(1)
    print("PASS aim-022: precision/recall/F1/accuracy recomputed")


if __name__ == "__main__":
    main()