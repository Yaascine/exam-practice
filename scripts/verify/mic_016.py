#!/usr/bin/env python3
"""Independent verification of mic-016 (emitter follower with source resistance).

DC bias from the base-loop KVL; gain, R_in and R_out all by 2-node nodal
analysis of the hybrid-pi model (R_out via a test current with input zeroed).
The constant-V_BE bias model does not map to SPICE, so verification is numeric.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "microelectronics.json"


def close(a, b, rel=1e-6, abs_=1e-12):
    return abs(a - b) <= max(abs_, rel * abs(b))


def solve2(A, b):
    det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    return [
        (b[0] * A[1][1] - A[0][1] * b[1]) / det,
        (A[0][0] * b[1] - b[0] * A[1][0]) / det,
    ]


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-016")
    par = prob["params"]
    VBB, RB, RE, VCC = par["VBB"], par["RB"], par["RE"], par["VCC"]
    beta, VBE, VT = par["beta"], par["VBE"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    IB = (VBB - VBE) / (RB + (beta + 1) * RE)
    IE = (beta + 1) * IB
    IC = beta * IB
    check("l1 I_E", IE, levels["l1"]["answer"]["value"])
    VE = IE * RE
    if not VCC - VE > 0.2:
        failures.append("not in forward active")

    gm = IC / VT
    rpi = beta / gm

    # Driven case: unknowns v_b, v_e; v_sig = 1 through RB.
    A = [
        [1 / RB + 1 / rpi, -1 / rpi],
        [-(1 / rpi + gm), 1 / RE + 1 / rpi + gm],
    ]
    vb, ve = solve2(A, [1 / RB, 0.0])
    Rin = vb / ((1 - vb) / RB)
    check("l2 R_in", Rin, levels["l2"]["answer"]["value"])
    check("l3 G_v", ve, levels["l3"]["answer"]["value"])
    check("l3 mistake detector (base->emitter)", ve / vb, levels["l3"]["answer"]["mistakes"][0]["value"])

    # R_out: input zeroed, test current 1 A into the emitter.
    A = [
        [1 / RB + 1 / rpi, -1 / rpi],
        [-(1 / rpi + gm), 1 / RE + 1 / rpi + gm],
    ]
    _, ve_t = solve2(A, [0.0, 1.0])
    check("l4 R_out", ve_t, levels["l4"]["answer"]["value"])

    if failures:
        print(f"FAIL mic-016: {failures}")
        sys.exit(1)
    print("PASS mic-016: all 4 levels independently verified")


if __name__ == "__main__":
    main()
