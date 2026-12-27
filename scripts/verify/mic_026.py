#!/usr/bin/env python3
"""Independent verification of mic-026 (source follower with body effect).

Nodal analysis with both g_m and g_mb driving the source node; R_out by test
current; no-body case for the boss. The constant-chi body model does not map
to SPICE LEVEL=1 (whose V_t shift depends on V_SB), so verification is numeric.
"""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "microelectronics.json"


def close(a, b, rel=1e-6, abs_=1e-12):
    return abs(a - b) <= max(abs_, rel * abs(b))


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-026")
    par = prob["params"]
    ID, k, Vt, RS, chi = par["ID"], par["k"], par["Vt"], par["RS"], par["chi"]
    VDD, VG = par["VDD"], par["VG"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VOV = math.sqrt(2 * ID / k)
    gm = k * VOV
    gmb = chi * gm
    check("l1 g_mb", gmb, levels["l1"]["answer"]["value"])

    # Bias/region: V_S = I_D R_S, V_GS = V_G - V_S must equal V_t + V_OV.
    VS = ID * RS
    if not close(VG - VS, Vt + VOV):
        failures.append("stated gate bias inconsistent with the bias current")
    if not VDD - VS >= VOV:
        failures.append("not in saturation")

    # Nodal with v_g = 1, body grounded: v_s/R_S = (g_m+g_mb)(1-v_s).
    Av = gm / (1 / RS + gm + gmb)
    check("l2 A_v", Av, levels["l2"]["answer"]["value"])
    check("l2 mistake detector (no body)", gm / (1 / RS + gm), levels["l2"]["answer"]["mistakes"][0]["value"])
    Rout = 1 / (1 / RS + gm + gmb)
    check("l3 R_out", Rout, levels["l3"]["answer"]["value"])
    check("l4 A_v (body tied)", gm / (1 / RS + gm), levels["l4"]["answer"]["value"])

    if failures:
        print(f"FAIL mic-026: {failures}")
        sys.exit(1)
    print("PASS mic-026: all 4 levels independently verified")


if __name__ == "__main__":
    main()
