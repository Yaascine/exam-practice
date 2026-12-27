#!/usr/bin/env python3
"""Independent verification of mic-031 (BJT terminal currents alpha/beta).

Re-derives alpha, I_C, I_B and g_m from beta and I_E, checks KCL and region.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "microelectronics.json"


def close(a, b, rel=1e-6, abs_=1e-12):
    return abs(a - b) <= max(abs_, rel * abs(b))


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-031")
    par = prob["params"]
    beta, IE, VT, VCE = par["beta"], par["IE"], par["VT"], par["VCE"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    if not VCE > 0.2:
        failures.append("device not in forward active at the stated bias")

    alpha = beta / (beta + 1)
    IC = alpha * IE
    IB = IE - IC  # KCL, independent of the beta+1 formula
    check("l1 alpha", alpha, levels["l1"]["answer"]["value"])
    check("l2 I_C", IC, levels["l2"]["answer"]["value"])
    check("l3 I_B", IB, levels["l3"]["answer"]["value"])
    if not close(IC + IB, IE):
        failures.append("KCL I_E = I_C + I_B violated")
    if not close(IC / IB, beta):
        failures.append("I_C/I_B != beta")
    check("l4 g_m", IC / VT, levels["l4"]["answer"]["value"])

    if failures:
        print(f"FAIL mic-031: {failures}")
        sys.exit(1)
    print("PASS mic-031: all 4 levels independently verified")


if __name__ == "__main__":
    main()
