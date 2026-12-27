#!/usr/bin/env python3
"""Independent verification of aim-004: one AdaBoost round recomputed by
simulating the weight update over all four points."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-004")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    weights = [0.25] * 4
    wrong = [False, False, True, False]  # only point 3 (index 2) misclassified
    eps = sum(w for w, e in zip(weights, wrong) if e)
    alpha = 0.5 * math.log((1.0 - eps) / eps)
    unnorm = [w * math.exp(alpha if e else -alpha) for w, e in zip(weights, wrong)]
    Z = sum(unnorm)
    norm = [u / Z for u in unnorm]

    close("l1 weighted error", eps, lv["l1"]["answer"]["value"])
    close("l2 alpha", alpha, lv["l2"]["answer"]["value"])
    close("l3 unnormalized wrong weight", unnorm[2], lv["l3"]["answer"]["value"])
    close("l4 normalization Z", Z, lv["l4"]["answer"]["value"])
    close("l5 normalized wrong weight", norm[2], lv["l5"]["answer"]["value"])
    close("weights sum to 1", sum(norm), 1.0)

    if fails:
        print("FAIL aim-004:", fails)
        sys.exit(1)
    print("PASS aim-004: AdaBoost error, alpha and weight update recomputed")


if __name__ == "__main__":
    main()