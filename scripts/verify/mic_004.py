#!/usr/bin/env python3
"""Independent verification of mic-004 (BJT switch saturation test).

Assumes forward active, computes the demanded collector current, tests whether
the collector circuit can support it, and re-derives the saturated solution.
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-004")
    par = prob["params"]
    VCC, RC, RB, VIN = par["VCC"], par["RC"], par["RB"], par["VIN"]
    beta, VBE, VCEsat = par["beta"], par["VBE"], par["VCEsat"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    IB = (VIN - VBE) / RB
    check("l1 I_B", IB, levels["l1"]["answer"]["value"])

    IC_active = beta * IB
    check("l2 I_C if active", IC_active, levels["l2"]["answer"]["value"])

    IC_max = (VCC - VCEsat) / RC
    check("l3 I_C,max", IC_max, levels["l3"]["answer"]["value"])

    # Region test: the active-mode demand must exceed the circuit's limit.
    VCE_if_active = VCC - IC_active * RC
    region = "saturation" if VCE_if_active < VCEsat else "forward active"
    stored_region = levels["l4"]["answer"]["value"]
    ok = region == stored_region
    print(f"  {'PASS' if ok else 'FAIL'}  l4 region: computed {region}, stored {stored_region}")
    if not ok:
        failures.append("l4 region")
    if not IC_active > IC_max:
        failures.append("saturation requires beta*I_B > I_C,max")

    forced = IC_max / IB
    check("l5 forced beta", forced, levels["l5"]["answer"]["value"])
    if not forced < beta:
        failures.append("forced beta should be below device beta in saturation")
    # Mistake detector: ignoring V_CE,sat gives VCC/RC.
    check("l3 mistake detector", VCC / RC, levels["l3"]["answer"]["mistakes"][0]["value"])

    if failures:
        print(f"FAIL mic-004: {failures}")
        sys.exit(1)
    print("PASS mic-004: all 5 levels independently verified")


if __name__ == "__main__":
    main()
