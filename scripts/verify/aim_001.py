#!/usr/bin/env python3
"""Independent verification of aim-001: forward pass recomputed, and the gradient
checked by central finite differences."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "ai-ml.json"


def forward(v2):
    x1, x2 = 1.0, 2.0
    z1 = 0.5 * x1 - 1.0 * x2 + 0.5
    a1 = max(0.0, z1)
    z2 = 1.0 * x1 + 0.5 * x2 - 1.0
    a2 = max(0.0, z2)
    y = 2.0 * a1 + v2 * a2 + 0.5
    t = 2.0
    L = 0.5 * (y - t) ** 2
    return z1, a1, y, L


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "aim-001")
    lv = {x["id"]: x for x in prob["levels"]}
    z1, a1, y, L = forward(3.0)
    fails = []

    def close(name, got, exp, tol=1e-6):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.6f}, stored {exp}")
        if not ok:
            fails.append(name)

    close("l1 z1", z1, lv["l1"]["answer"]["value"])
    close("l2 a1", a1, lv["l2"]["answer"]["value"])
    close("l3 y", y, lv["l3"]["answer"]["value"])
    close("l4 L", L, lv["l4"]["answer"]["value"])

    eps = 1e-6
    fd = (forward(3.0 + eps)[3] - forward(3.0 - eps)[3]) / (2 * eps)
    analytic = (y - 2.0) * max(0.0, 1.0 * 1 + 0.5 * 2 - 1.0)
    close("l5 dL/dv2 (finite diff)", fd, lv["l5"]["answer"]["value"], tol=1e-4)
    close("l5 analytic vs finite diff", analytic, fd, tol=1e-4)

    if fails:
        print("FAIL aim-001:", fails)
        sys.exit(1)
    print("PASS aim-001: forward pass + finite-difference gradient")


if __name__ == "__main__":
    main()