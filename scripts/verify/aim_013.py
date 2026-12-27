#!/usr/bin/env python3
"""Independent verification of aim-013: vanishing gradient through a sigmoid
chain. Builds the actual fixed-point chain (w=1, b=-0.5 keeps a=0.5) and checks
the end-to-end derivative by central finite differences against 0.25^k."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def chain(a0, k):
    a = a0
    for _ in range(k):
        a = sigmoid(1.0 * a - 0.5)  # w=1, b=-0.5 -> fixed point a=0.5
    return a


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-013")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    # Max sigmoid derivative is 0.25 (at sigma=0.5).
    max_slope = max(sigmoid(z) * (1 - sigmoid(z)) for z in [i * 0.01 for i in range(-1000, 1001)])
    close("l1 max sigmoid slope", max_slope, lv["l1"]["answer"]["value"], tol=1e-4)

    eps = 1e-6
    for k, lid in [(3, "l2"), (6, "l3")]:
        fd = (chain(0.5 + eps, k) - chain(0.5 - eps, k)) / (2 * eps)
        close(f"{lid} grad through {k} layers (finite diff)", fd, lv[lid]["answer"]["value"], tol=1e-5)
        close(f"{lid} 0.25^{k}", 0.25 ** k, lv[lid]["answer"]["value"], tol=1e-9)

    # Smallest k with 0.25^k < 0.01.
    k = 1
    while 0.25 ** k >= 0.01:
        k += 1
    ok = k == lv["l4"]["answer"]["value"]
    print(f"  {'PASS' if ok else 'FAIL'} l4 threshold layers: computed {k}, stored {lv['l4']['answer']['value']}")
    if not ok:
        fails.append("l4 threshold layers")

    if fails:
        print("FAIL aim-013:", fails)
        sys.exit(1)
    print("PASS aim-013: vanishing gradient via finite-difference chain")


if __name__ == "__main__":
    main()