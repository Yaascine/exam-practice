#!/usr/bin/env python3
"""Independent verification of mic-024 (degenerated CS bias design).

Re-derives every design choice; R_S is found by BISECTION on the nodal gain.
ngspice LEVEL=1 cross-checks the full divider-biased operating point and gain.
"""
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "microelectronics.json"

NETLIST = """mic-024 designed degenerated CS
VDD vdd 0 {VDD}
R1 vdd g {R1}
R2 g 0 {R2}
RD vdd dn {RD}
VSEN dn d 0
RS s 0 {RS}
M1 d g s s NMOD W=1u L=1u
VIN in 0 DC 0 AC 1
CIN in g 1
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
.control
op
print v(g) v(d) v(s) i(vsen)
ac lin 1 1000 1000
print v(d)/v(in)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-024")
    par = prob["params"]
    VDD, ID, VD, Avt = par["VDD"], par["ID"], par["VD"], par["Av"]
    k, Vt, Rsum = par["k"], par["Vt"], par["Rsum"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    RD = (VDD - VD) / ID
    check("l1 R_D", RD, levels["l1"]["answer"]["value"])
    VOV = math.sqrt(2 * ID / k)
    gm = 2 * ID / VOV

    # R_S by bisection on |A_v(R_S)| (nodal gain, decreasing in R_S).
    def gain(rs):
        vs = gm / (1 / rs + gm)
        return gm * (1 - vs) * RD

    lo, hi = 1.0, 100000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if gain(mid) > Avt:
            lo = mid
        else:
            hi = mid
    RS = (lo + hi) / 2
    check("l2 R_S", RS, levels["l2"]["answer"]["value"])

    VS = ID * RS
    VG = VS + Vt + VOV
    check("l3 V_G", VG, levels["l3"]["answer"]["value"])
    R2 = Rsum * VG / VDD
    R1 = Rsum - R2
    parts = {p["key"]: p for p in levels["l4"]["answer"]["parts"]}
    check("l4 R_1", R1, parts["r1"]["value"])
    check("l4 R_2", R2, parts["r2"]["value"])
    VDS = VD - VS
    check("l5 V_DS", VDS, levels["l5"]["answer"]["value"])
    if not VDS >= VOV:
        failures.append("design not in saturation")

    par.update(RD=RD, RS=RS, R1=R1, R2=R2)
    failures += spice_check(NETLIST.format(**par), {
        "v(g)": VG, "v(d)": VD, "v(s)": VS, "i(vsen)": ID, "v(d)/v(in)": -Avt,
    })

    if failures:
        print(f"FAIL mic-024: {failures}")
        sys.exit(1)
    print("PASS mic-024: all 5 levels independently verified")


if __name__ == "__main__":
    main()
