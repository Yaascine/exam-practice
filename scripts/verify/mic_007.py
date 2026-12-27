#!/usr/bin/env python3
"""Independent verification of mic-007 (resistance reflection).

Every resistance is re-derived by TEST-SOURCE NODAL ANALYSIS of the hybrid-pi
model (r_o neglected, collector at AC ground), not by the reflection rules.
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-007")
    par = prob["params"]
    IC, beta, RE, RB, VT = par["IC"], par["beta"], par["RE"], par["RB"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    if not par["VCE"] > 0.2:
        failures.append("not in forward active at the stated bias")

    gm = IC / VT
    rpi = beta / gm
    parts = {p["key"]: p for p in levels["l1"]["answer"]["parts"]}
    check("l1 g_m", gm, parts["gm"]["value"])
    check("l1 r_pi", rpi, parts["rpi"]["value"])

    # (a) Looking into the base, device only: test v_t at base, emitter via RE.
    # KCL at e: v_e/RE + (v_e-v_t)/rpi = gm*(v_t-v_e)
    vt = 1.0
    ve = vt * (1 / rpi + gm) / (1 / RE + 1 / rpi + gm)
    it = (vt - ve) / rpi
    Rin_base = vt / it
    check("l2 R_in,base", Rin_base, levels["l2"]["answer"]["value"])
    check("l2 mistake detector (r_pi)", rpi, levels["l2"]["answer"]["mistakes"][0]["value"])

    # (b) Total at the base node: R_B in parallel.
    Rin_tot = RB * Rin_base / (RB + Rin_base)
    check("l3 R_in total", Rin_tot, levels["l3"]["answer"]["value"])

    # (c) Looking into the emitter: test v_t at emitter, base via RB to ground.
    # KCL at b: v_b/RB + (v_b-v_t)/rpi = 0
    vb = vt * (1 / rpi) / (1 / RB + 1 / rpi)
    it = (vt - vb) / rpi + gm * (vt - vb)  # leaving through rpi minus controlled entering
    Rin_emit = vt / it
    check("l4 R_in,emitter", Rin_emit, levels["l4"]["answer"]["value"])
    # Cross-check with the reflection rule.
    if not close(Rin_emit, (rpi + RB) / (beta + 1), rel=1e-9):
        failures.append("nodal emitter resistance disagrees with reflection rule")
    if not close(Rin_base, rpi + (beta + 1) * RE, rel=1e-9):
        failures.append("nodal base resistance disagrees with reflection rule")

    if failures:
        print(f"FAIL mic-007: {failures}")
        sys.exit(1)
    print("PASS mic-007: all 4 levels independently verified")


if __name__ == "__main__":
    main()
