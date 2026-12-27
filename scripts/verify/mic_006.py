#!/usr/bin/env python3
"""Independent verification of mic-006 (operating-point design).

Re-derives each design choice from the targets, then SOLVES the exact circuit
with the chosen resistors (including base loading) to confirm the design meets
its targets within the stated approximations and stays in forward active.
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-006")
    par = prob["params"]
    VCC, ICt, VCEt, VE = par["VCC"], par["IC"], par["VCE"], par["VE"]
    beta, VBE, Idiv = par["beta"], par["VBE"], par["Idiv"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    RE = VE / ICt  # I_E ~ I_C
    check("l1 R_E", RE, levels["l1"]["answer"]["value"])
    RC = (VCC - VCEt - VE) / ICt
    check("l2 R_C", RC, levels["l2"]["answer"]["value"])
    VB = VE + VBE
    check("l3 V_B", VB, levels["l3"]["answer"]["value"])
    R2 = VB / Idiv
    R1 = (VCC - VB) / Idiv
    parts = {p["key"]: p for p in levels["l4"]["answer"]["parts"]}
    check("l4 R_1", R1, parts["r1"]["value"])
    check("l4 R_2", R2, parts["r2"]["value"])

    # Exact check with the chosen resistors: Thevenin + base loading.
    RTH = R1 * R2 / (R1 + R2)
    VTH = VCC * R2 / (R1 + R2)
    if not close(VTH, VB):
        failures.append("divider does not produce the intended V_B")
    IB = (VTH - VBE) / (RTH + (beta + 1) * RE)
    IC = beta * IB
    IE = (beta + 1) * IB
    VCE = VCC - IC * RC - IE * RE
    print(f"  INFO  exact I_C = {IC*1e3:.6g} mA, V_CE = {VCE:.6g} V")
    if abs(IC - ICt) / ICt > 0.05:
        failures.append("exact I_C more than 5% from target")
    if abs(VCE - VCEt) / VCEt > 0.05:
        failures.append("exact V_CE more than 5% from target")
    if not VCE > 0.2:
        failures.append("design not in forward active")
    if not RTH <= 0.1 * (beta + 1) * RE:
        failures.append("divider not stiff")

    if failures:
        print(f"FAIL mic-006: {failures}")
        sys.exit(1)
    print("PASS mic-006: all 4 levels independently verified")


if __name__ == "__main__":
    main()
