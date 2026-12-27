#!/usr/bin/env python3
"""Independent verification of mic-003 (degenerated BJT current source).

Re-derives the bias from KVL, then computes the collector-side output
resistance by TEST-SOURCE NODAL ANALYSIS (not the boost formula), and checks
the forward-active boundary.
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-003")
    par = prob["params"]
    VB, RE, beta, VA = par["VB"], par["RE"], par["beta"], par["VA"]
    VBE, VT, VC = par["VBE"], par["VT"], par["VC"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # DC bias (Early effect neglected for DC, as stated).
    IE = (VB - VBE) / RE
    IC = beta / (beta + 1) * IE
    check("l1 I_C", IC, levels["l1"]["answer"]["value"])

    # Region at the stated collector bias: BC junction must be reverse biased.
    if not VC >= VB:
        failures.append("stated bias not in forward active (V_C < V_B)")

    gm = IC / VT
    rpi = beta / gm
    ro = VA / IC
    check("l2 g_m", gm, levels["l2"]["answer"]["value"])
    check("l3 r_o", ro, levels["l3"]["answer"]["value"])

    # Output resistance by test source: v_t = 1 V at collector, base AC grounded.
    # Unknown v_e. KCL at emitter (currents leaving = controlled current entering):
    #   v_e/RE + v_e/rpi + (v_e - v_t)/ro = gm*(v_b - v_e) = -gm*v_e
    vt = 1.0
    ve = vt / (ro * (1 / RE + 1 / rpi + 1 / ro + gm))
    it = (vt - ve) / ro - gm * ve  # current drawn from the test source
    Rout = vt / it
    check("l4 R_out (nodal)", Rout, levels["l4"]["answer"]["value"])
    # Cross-check against the boost formula (must agree with nodal result).
    REp = RE * rpi / (RE + rpi)
    if not close(Rout, ro * (1 + gm * REp) + REp, rel=1e-9):
        failures.append("nodal R_out disagrees with boost formula")
    check("l4 mistake detector (bare r_o)", ro, levels["l4"]["answer"]["mistakes"][0]["value"])

    # Boss: edge of forward active at V_BC = 0.
    VCmin = VB
    check("l5 V_C,min", VCmin, levels["l5"]["answer"]["value"])
    if not close(VCmin - VB, 0.0, abs_=1e-12):
        failures.append("boss boundary not at V_BC = 0")

    if failures:
        print(f"FAIL mic-003: {failures}")
        sys.exit(1)
    print("PASS mic-003: all 5 levels independently verified")


if __name__ == "__main__":
    main()
