#!/usr/bin/env python3
"""Independent verification of mic-001 (NMOS voltage-divider bias).

Re-derives every level answer from the circuit parameters by solving the
square-law quadratic numerically (bisection on the physical branch), then
compares against the stored answers. Does NOT reuse the stored values.
Also checks the operating region and the rejected root.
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-001")
    par = prob["params"]
    VDD, R1, R2, RD, RS, Vt, k = (
        par["VDD"], par["R1"], par["R2"], par["RD"], par["RS"], par["Vt"], par["k"]
    )
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # Level 1: gate voltage from the unloaded divider.
    VG = VDD * R2 / (R1 + R2)
    check("l1 V_G", VG, levels["l1"]["answer"]["value"])

    # Level 2: solve I_D = k/2 (VG - I_D*RS - Vt)^2 on the physical branch.
    # f(I) = k/2 (VG - I RS - Vt)^2 - I. For I in [0, (VG-Vt)/RS] the overdrive
    # is non-negative; f(0) > 0 and f at the upper end is negative, so bisect.
    def f(I):
        return 0.5 * k * (VG - I * RS - Vt) ** 2 - I

    lo, hi = 0.0, (VG - Vt) / RS
    assert f(lo) > 0 and f(hi) < 0, "no physical root in range"
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    ID = (lo + hi) / 2
    check("l2 I_D", ID, levels["l2"]["answer"]["value"])

    # The rejected root: solve the full quadratic and confirm the other root
    # gives V_GS < Vt.
    a = 0.5 * k * RS * RS
    b = -(k * RS * (VG - Vt) + 1)
    c = 0.5 * k * (VG - Vt) ** 2
    disc = b * b - 4 * a * c
    roots = sorted([(-b - math.sqrt(disc)) / (2 * a), (-b + math.sqrt(disc)) / (2 * a)])
    other = roots[1] if close(roots[0], ID) else roots[0]
    vgs_other = VG - other * RS
    print(f"  INFO  other root {other*1e3:.6g} mA -> V_GS = {vgs_other:.6g} V")
    if not (vgs_other < Vt):
        failures.append("rejected root should give V_GS < V_t")
    stored_reject = levels["l2"]["answer"]["mistakes"][0]["value"]
    check("l2 rejected-root detector", other, stored_reject)

    # Level 3: node voltages and region.
    VD = VDD - ID * RD
    VS = ID * RS
    VDS = VD - VS
    VGS = VG - VS
    VOV = VGS - Vt
    region = "saturation" if (VGS > Vt and VDS >= VOV) else ("triode" if VGS > Vt else "cutoff")
    parts = {p["key"]: p for p in levels["l3"]["answer"]["parts"]}
    check("l3 V_DS", VDS, parts["vds"]["value"])
    ok = region == parts["region"]["value"]
    print(f"  {'PASS' if ok else 'FAIL'}  l3 region: computed {region}, stored {parts['region']['value']}")
    if not ok:
        failures.append("l3 region")

    # Level 4: transconductance (two independent forms must agree).
    gm1 = k * VOV
    gm2 = 2 * ID / VOV
    if not close(gm1, gm2):
        failures.append("g_m forms disagree")
    check("l4 g_m", gm1, levels["l4"]["answer"]["value"])

    # Level 5: gain with source at AC ground.
    Av = -gm1 * RD
    check("l5 A_v", Av, levels["l5"]["answer"]["value"])

    # Level 6 (boss): largest RD keeping saturation, V_D >= VG - Vt.
    RDmax = (VDD - (VG - Vt)) / ID
    check("l6 R_D,max", RDmax, levels["l6"]["answer"]["value"])
    # Boundary sanity: at RDmax the device sits exactly at the edge.
    VD_edge = VDD - ID * RDmax
    if not close(VD_edge - VS, VOV):
        failures.append("boss boundary not at edge of saturation")

    if failures:
        print(f"FAIL mic-001: {failures}")
        sys.exit(1)
    print("PASS mic-001: all 6 levels independently verified")


if __name__ == "__main__":
    main()