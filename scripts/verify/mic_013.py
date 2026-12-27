#!/usr/bin/env python3
"""Independent verification of mic-013 (collector-feedback bias).

DC: solves the KVL equation for I_B by bisection. AC: nodal analysis at the
collector including the feedback resistor's loading and feedthrough. Checks
forward active and the mistake detector (R_B treated as tied to V_CC).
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-013")
    par = prob["params"]
    VCC, RC, RB = par["VCC"], par["RC"], par["RB"]
    beta, VBE, VT = par["beta"], par["VBE"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # DC: VCC = (beta+1)*IB*RC + IB*RB + VBE. Bisect on IB.
    def f(ib):
        return VCC - (beta + 1) * ib * RC - ib * RB - VBE

    lo, hi = 0.0, VCC / RB
    assert f(lo) > 0 and f(hi) < 0
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    IB = (lo + hi) / 2
    IC = beta * IB
    check("l1 I_C", IC, levels["l1"]["answer"]["value"])
    check("l1 mistake detector", beta * (VCC - VBE) / RB, levels["l1"]["answer"]["mistakes"][0]["value"])

    VC = VBE + IB * RB
    check("l2 V_C", VC, levels["l2"]["answer"]["value"])
    if not VC > 0.2:
        failures.append("not in forward active")
    # Cross-check V_C from the supply side.
    if not close(VC, VCC - (beta + 1) * IB * RC):
        failures.append("V_C inconsistent between the two KVL paths")

    gm = IC / VT
    check("l3 g_m", gm, levels["l3"]["answer"]["value"])

    # AC nodal at collector (base held at v_in = 1 by ideal source):
    # vc/RC + (vc-1)/RB + gm*1 = 0
    vc = (1 / RB - gm) / (1 / RC + 1 / RB)
    check("l4 A_v", vc, levels["l4"]["answer"]["value"])
    # Independent Miller-style decomposition must agree.
    miller = -gm * (RC * RB / (RC + RB)) + RC / (RB + RC)
    if not close(vc, miller, rel=1e-9):
        failures.append("nodal gain disagrees with Miller decomposition")

    if failures:
        print(f"FAIL mic-013: {failures}")
        sys.exit(1)
    print("PASS mic-013: all 4 levels independently verified")


if __name__ == "__main__":
    main()
