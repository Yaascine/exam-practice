#!/usr/bin/env python3
"""Independent verification of mic-005 (stiff divider BJT DC operating point).

Re-derives the bias point, checks the stiffness assumption quantitatively,
confirms forward active, and recomputes the dissipation. Also solves the exact
(base-loading) circuit to confirm the approximation is within tolerance.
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-005")
    par = prob["params"]
    VCC, R1, R2 = par["VCC"], par["R1"], par["R2"]
    RC, RE, beta, VBE = par["RC"], par["RE"], par["beta"], par["VBE"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VB = VCC * R2 / (R1 + R2)
    check("l1 V_B", VB, levels["l1"]["answer"]["value"])

    # Stiffness: divider Thevenin resistance vs reflected emitter resistance.
    RTH = R1 * R2 / (R1 + R2)
    if not RTH <= 0.1 * (beta + 1) * RE:
        failures.append("divider not stiff enough for the stated approximation")

    IE = (VB - VBE) / RE
    IC = IE  # stated approximation I_C ~ I_E
    check("l2 I_C", IC, levels["l2"]["answer"]["value"])

    VC = VCC - IC * RC
    VE = IE * RE
    VCE = VC - VE
    check("l3 V_CE", VCE, levels["l3"]["answer"]["value"])
    if not VCE > 0.2:
        failures.append("not in forward active")

    check("l4 P", VCE * IC, levels["l4"]["answer"]["value"])

    # Exact solution with base loading: the stated approximation (neglect base
    # loading, I_C ~ I_E) is good to the one-tenth rule's ~10% bound.
    IB = (VB - VBE) / (RTH + (beta + 1) * RE)
    IC_exact = beta * IB
    print(f"  INFO  exact I_C (with base loading) = {IC_exact*1e3:.6g} mA vs approx {IC*1e3:.6g} mA")
    if abs(IC_exact - IC) / IC > 0.10:
        failures.append("exact I_C deviates >10% from the stiff-divider answer")

    if failures:
        print(f"FAIL mic-005: {failures}")
        sys.exit(1)
    print("PASS mic-005: all 4 levels independently verified")


if __name__ == "__main__":
    main()
