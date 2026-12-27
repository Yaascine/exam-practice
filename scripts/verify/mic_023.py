#!/usr/bin/env python3
"""Independent verification of mic-023 (CS with unbypassed source degeneration).

Bias by bisection on the physical branch; gain by nodal analysis; rejected
root checked. ngspice LEVEL=1 cross-checks bias and both AC gains (unbypassed
and with a 1 F bypass capacitor).
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "microelectronics.json"

NETLIST = """mic-023 degenerated CS
VDD vdd 0 {VDD}
RD vdd dn {RD}
VSEN dn d 0
RS s 0 {RS}
{byp}
VG g 0 DC {VG} AC 1
M1 d g s s NMOD W=1u L=1u
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
.control
op
print v(d) v(s) i(vsen)
ac lin 1 1000 1000
print v(d)/v(g)
.endc
.end
"""


def close(a, b, rel=1e-6, abs_=1e-12):
    return abs(a - b) <= max(abs_, rel * abs(b))


def spice_check(netlist, expected, tol=1e-2):
    if shutil.which("ngspice") is None:
        print("  SKIP ngspice: not installed")
        return []
    with tempfile.TemporaryDirectory() as td:
        cir = pathlib.Path(td) / "p.cir"
        cir.write_text(netlist)
        out = subprocess.run(["ngspice", "-b", str(cir)], capture_output=True, text=True, timeout=60).stdout
    vals = {}
    for line in out.splitlines():
        m = re.match(r"^\s*(\S+)\s*=\s*([-+]?\d+\.?\d*(?:[eE][-+]?\d+)?)", line)
        if m:
            vals[m.group(1)] = float(m.group(2))
    fails = []
    for name, exp in expected.items():
        got = vals.get(name)
        if got is None:
            print(f"  FAIL  ngspice {name}: not found in output")
            fails.append(name)
            continue
        ok = abs(got - exp) <= max(1e-9, tol * abs(exp))
        print(f"  {'PASS' if ok else 'FAIL'}  ngspice {name}: {got:.9g} (expected {exp:.9g})")
        if not ok:
            fails.append(name)
    return fails


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-023")
    par = prob["params"]
    VDD, VG, RS, RD, Vt, k = par["VDD"], par["VG"], par["RS"], par["RD"], par["Vt"], par["k"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # Bias: bisect f(I) = k/2 (VG - I*RS - Vt)^2 - I on the physical branch.
    def f(I):
        return 0.5 * k * (VG - I * RS - Vt) ** 2 - I

    lo, hi = 0.0, (VG - Vt) / RS
    assert f(lo) > 0 and f(hi) < 0
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    ID = (lo + hi) / 2
    check("l1 I_D", ID, levels["l1"]["answer"]["value"])
    # Rejected root via the full quadratic.
    a = 0.5 * k * RS * RS
    b = -(k * RS * (VG - Vt) + 1)
    c = 0.5 * k * (VG - Vt) ** 2
    disc = b * b - 4 * a * c
    roots = sorted([(-b - disc ** 0.5) / (2 * a), (-b + disc ** 0.5) / (2 * a)])
    other = roots[1] if close(roots[0], ID) else roots[0]
    if not VG - other * RS < Vt:
        failures.append("rejected root should give V_GS < V_t")
    check("l1 mistake detector (other root)", other, levels["l1"]["answer"]["mistakes"][0]["value"])

    VS = ID * RS
    VGS = VG - VS
    VOV = VGS - Vt
    VDS = VDD - ID * (RD + RS)
    check("l2 V_DS", VDS, levels["l2"]["answer"]["value"])
    if not (VGS > Vt and VDS >= VOV):
        failures.append("not in saturation")

    gm = k * VOV
    # Nodal: v_g = 1; v_s/R_S = g_m(1-v_s); v_d = -g_m(1-v_s)R_D.
    vs = gm / (1 / RS + gm)
    vd = -gm * (1 - vs) * RD
    check("l3 A_v", vd, levels["l3"]["answer"]["value"])
    check("l4 A_v (bypassed)", -gm * RD, levels["l4"]["answer"]["value"])

    failures += spice_check(NETLIST.format(byp="* unbypassed", **par), {
        "v(d)": VDD - ID * RD, "v(s)": VS, "i(vsen)": ID, "v(d)/v(g)": vd,
    })
    failures += spice_check(NETLIST.format(byp="CB s 0 1", **par), {
        "v(d)/v(g)": -gm * RD,
    })

    if failures:
        print(f"FAIL mic-023: {failures}")
        sys.exit(1)
    print("PASS mic-023: all 4 levels independently verified")


if __name__ == "__main__":
    main()
