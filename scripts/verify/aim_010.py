#!/usr/bin/env python3
"""Independent verification of aim-010: PCA recomputed from the raw points
(mean, population covariance, 2x2 eigenvalues, explained-variance ratio)."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

POINTS = [(1, 2), (2, 1), (3, 4), (4, 3)]


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-010")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    n = len(POINTS)

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    mx = sum(p[0] for p in POINTS) / n
    my = sum(p[1] for p in POINTS) / n
    cx = [p[0] - mx for p in POINTS]
    cy = [p[1] - my for p in POINTS]
    varx = sum(v * v for v in cx) / n
    vary = sum(v * v for v in cy) / n
    cov = sum(a * b for a, b in zip(cx, cy)) / n

    # l1 is a multi answer (mean x, mean y).
    parts = {p["key"]: p["value"] for p in lv["l1"]["answer"]["parts"]}
    close("l1 mean x", mx, parts["mx"])
    close("l1 mean y", my, parts["my"])
    close("l2 var x", varx, lv["l2"]["answer"]["value"])
    close("l3 covariance", cov, lv["l3"]["answer"]["value"])

    # Eigenvalues of [[varx, cov],[cov, vary]] via trace/determinant.
    tr = varx + vary
    det = varx * vary - cov * cov
    disc = math.sqrt(tr * tr / 4 - det)
    lam1 = tr / 2 + disc
    lam2 = tr / 2 - disc
    close("l4 largest eigenvalue", lam1, lv["l4"]["answer"]["value"])
    close("l5 explained ratio", lam1 / (lam1 + lam2), lv["l5"]["answer"]["value"])

    if fails:
        print("FAIL aim-010:", fails)
        sys.exit(1)
    print("PASS aim-010: PCA mean, covariance, eigenvalues and ratio recomputed")


if __name__ == "__main__":
    main()