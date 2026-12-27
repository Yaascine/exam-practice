#!/usr/bin/env python3
"""Independent verification of aim-006: softmax + cross-entropy recomputed, and
dL/dz1 checked by central finite differences."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"

Z = [2.0, 1.0, 0.0]
TRUE = 0


def probs(z1):
    logits = [Z[0], z1, Z[2]]
    exps = [math.exp(v) for v in logits]
    s = sum(exps)
    return [e / s for e in exps], s


def loss_of_z1(z1):
    p, _ = probs(z1)
    return -math.log(p[TRUE])


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-006")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    p, s = probs(Z[1])
    L = -math.log(p[TRUE])
    close("l1 normalizer", s, lv["l1"]["answer"]["value"])
    close("l2 p0", p[0], lv["l2"]["answer"]["value"])
    close("l3 loss", L, lv["l3"]["answer"]["value"])

    eps = 1e-6
    fd = (loss_of_z1(Z[1] + eps) - loss_of_z1(Z[1] - eps)) / (2 * eps)
    analytic = p[1]  # p_j - 0 for non-true class j=1
    close("l4 dL/dz1 (finite diff)", fd, lv["l4"]["answer"]["value"], tol=1e-4)
    close("l4 analytic vs finite diff", analytic, fd, tol=1e-4)

    if fails:
        print("FAIL aim-006:", fails)
        sys.exit(1)
    print("PASS aim-006: softmax + finite-difference gradient")


if __name__ == "__main__":
    main()