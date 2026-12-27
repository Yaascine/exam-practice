#!/usr/bin/env python3
"""Independent verification of aim-012: two-weight sigmoid chain forward pass,
with both weight gradients checked by central finite differences."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

X = 2.0
T = 0.5


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def loss(w1, w2):
    a = sigmoid(w1 * X)
    y = w2 * a
    return 0.5 * (y - T) ** 2


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-012")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []
    w1, w2 = 0.0, 3.0

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    a = sigmoid(w1 * X)
    L = loss(w1, w2)
    close("l1 a", a, lv["l1"]["answer"]["value"])
    close("l2 L", L, lv["l2"]["answer"]["value"])

    eps = 1e-6
    fd_w2 = (loss(w1, w2 + eps) - loss(w1, w2 - eps)) / (2 * eps)
    fd_w1 = (loss(w1 + eps, w2) - loss(w1 - eps, w2)) / (2 * eps)
    close("l3 dL/dw2 (finite diff)", fd_w2, lv["l3"]["answer"]["value"], tol=1e-4)
    close("l4 dL/dw1 (finite diff)", fd_w1, lv["l4"]["answer"]["value"], tol=1e-4)

    if fails:
        print("FAIL aim-012:", fails)
        sys.exit(1)
    print("PASS aim-012: forward pass + finite-difference gradients")


if __name__ == "__main__":
    main()