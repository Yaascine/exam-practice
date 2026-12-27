#!/usr/bin/env python3
"""Independent verification of mic-002 (hybrid-pi parameters from a bias point).

Re-derives g_m, r_pi, r_o and the intrinsic gain from the stored parameters,
checks the operating region, and cross-checks the mistake detector (beta).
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-002")
    par = prob["params"]
    IC, beta, VA, VT, VCE = par["IC"], par["beta"], par["VA"], par["VT"], par["VCE"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # Region: ideal current source bias, V_CE well above saturation.
    if not VCE > 0.2:
        failures.append("device not in forward active at the stated bias")

    gm = IC / VT
    rpi = beta / gm
    ro = VA / IC
    check("l1 g_m", gm, levels["l1"]["answer"]["value"])
    check("l2 r_pi", rpi, levels["l2"]["answer"]["value"])
    check("l3 r_o", ro, levels["l3"]["answer"]["value"])
    check("l4 intrinsic gain", gm * ro, levels["l4"]["answer"]["value"])
    # Independent form: intrinsic gain = V_A / V_T (bias-independent).
    if not close(gm * ro, VA / VT):
        failures.append("intrinsic gain forms disagree")
    # Mistake detector should equal beta = g_m * r_pi.
    check("l4 mistake detector (beta)", beta, levels["l4"]["answer"]["mistakes"][0]["value"])

    if failures:
        print(f"FAIL mic-002: {failures}")
        sys.exit(1)
    print("PASS mic-002: all 4 levels independently verified")


if __name__ == "__main__":
    main()
