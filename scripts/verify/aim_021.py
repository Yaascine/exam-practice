#!/usr/bin/env python3
"""Verification of aim-021 (conceptual explainable-AI multiple choice).

These items cannot be recomputed numerically. This script checks structural
integrity (the declared correct value is present among the options) and asserts
the intended answer established by careful subject-matter review:
  l1 -> counterfactual explanation (minimal feature change that flips a decision)
  l2 -> permutation importance (global ranking via feature shuffling)
  l3 -> Local (LIME fits a surrogate around a single instance)
A second human review of these conceptual items is recommended (see report).
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

INTENDED = {
    "l1": "Counterfactual explanation",
    "l2": "Permutation importance",
    "l3": "Local",
}


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-021")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    for lid, expected in INTENDED.items():
        ans = lv[lid]["answer"]
        ok_value = ans["value"] == expected
        ok_option = ans["value"] in ans["options"]
        ok = ok_value and ok_option
        print(f"  {'PASS' if ok else 'FAIL'} {lid}: intended '{expected}', "
              f"stored '{ans['value']}', in options={ok_option}")
        if not ok:
            fails.append(lid)
    if fails:
        print("FAIL aim-021:", fails)
        sys.exit(1)
    print("PASS aim-021: conceptual MCQ structure + reviewed answers (human review advised)")


if __name__ == "__main__":
    main()