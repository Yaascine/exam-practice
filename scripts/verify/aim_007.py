#!/usr/bin/env python3
"""Independent verification of aim-007: activation derivatives checked by central
finite differences of the actual activation functions."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def relu(z):
    return max(0.0, z)


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))


def tanh(z):
    return math.tanh(z)


def fd(f, z, eps=1e-6):
    return (f(z + eps) - f(z - eps)) / (2 * eps)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-007")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    close("l1 ReLU'(-2)", fd(relu, -2.0), lv["l1"]["answer"]["value"])
    close("l2 sigmoid'(0)", fd(sigmoid, 0.0), lv["l2"]["answer"]["value"])
    close("l3 tanh'(0)", fd(tanh, 0.0), lv["l3"]["answer"]["value"])
    close("l4 sigmoid'(ln3)", fd(sigmoid, math.log(3.0)), lv["l4"]["answer"]["value"])

    if fails:
        print("FAIL aim-007:", fails)
        sys.exit(1)
    print("PASS aim-007: activation derivatives via finite differences")


if __name__ == "__main__":
    main()