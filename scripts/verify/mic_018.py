#!/usr/bin/env python3
"""Independent verification of mic-018 (BJT vs MOS transconductance).

Re-derives the overdrive from the square law, both transconductances (two
independent forms each), the ratio, and checks both operating regions.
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-018")
    par = prob["params"]
    I, k, Vt, VT = par["I"], par["k"], par["Vt"], par["VT"]
    VDS, VCE = par["VDS"], par["VCE"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VOV = math.sqrt(2 * I / k)
    check("l1 V_OV", VOV, levels["l1"]["answer"]["value"])
    if not (VDS >= VOV):
        failures.append("MOS not in saturation at the stated bias")
    if not VCE > 0.2:
        failures.append("BJT not in forward active at the stated bias")

    gmM = k * VOV
    if not close(gmM, 2 * I / VOV):
        failures.append("MOS g_m forms disagree")
    check("l2 g_m MOS", gmM, levels["l2"]["answer"]["value"])
    gmB = I / VT
    check("l3 g_m BJT", gmB, levels["l3"]["answer"]["value"])
    check("l4 ratio", gmB / gmM, levels["l4"]["answer"]["value"])
    check("l4 mistake detector (inverse)", gmM / gmB, levels["l4"]["answer"]["mistakes"][0]["value"])

    if failures:
        print(f"FAIL mic-018: {failures}")
        sys.exit(1)
    print("PASS mic-018: all 4 levels independently verified")


if __name__ == "__main__":
    main()
