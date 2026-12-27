#!/usr/bin/env python3
"""Independent verification of aim-005: sigmoid neuron forward pass recomputed,
and dL/dz checked by central finite differences."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def loss_of_z(z):
    # target t=1, binary cross-entropy L = -ln(sigma(z))
    return -math.log(sigmoid(z))


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-005")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    x = (1.0, 2.0)
    w = (1.0, -1.0)
    b = 1.0
    z = w[0] * x[0] + w[1] * x[1] + b
    a = sigmoid(z)
    L = -math.log(a)

    close("l1 z", z, lv["l1"]["answer"]["value"], tol=1e-9)
    close("l2 a", a, lv["l2"]["answer"]["value"])
    close("l3 L", L, lv["l3"]["answer"]["value"])

    eps = 1e-6
    fd = (loss_of_z(z + eps) - loss_of_z(z - eps)) / (2 * eps)
    analytic = a - 1.0  # a - t with t=1
    close("l4 dL/dz (finite diff)", fd, lv["l4"]["answer"]["value"], tol=1e-4)
    close("l4 analytic vs finite diff", analytic, fd, tol=1e-4)

    if fails:
        print("FAIL aim-005:", fails)
        sys.exit(1)
    print("PASS aim-005: forward pass + finite-difference gradient")


if __name__ == "__main__":
    main()