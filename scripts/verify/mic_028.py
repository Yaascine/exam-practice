#!/usr/bin/env python3
"""Independent verification of mic-028 (CS/CG/CD comparison at equal g_m).

Re-derives each topology's gain and resistances by nodal/test-source analysis.
ngspice LEVEL=1 cross-checks all three stages with concrete bias circuits
consistent with g_m = 2 mS (k = 2 mA/V^2, V_OV = 1 V, I_D = 1 mA).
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

MODEL = ".model NMOD NMOS LEVEL=1 VTO=1 KP=2e-3 LAMBDA=0"

NET_CS = """mic-028 CS
VDD vdd 0 5
RD vdd dn 2000
VSEN dn d 0
VG g 0 DC 2 AC 1
M1 d g 0 0 NMOD W=1u L=1u
""" + MODEL + """
.control
op
print i(vsen)
ac lin 1 1000 1000
print v(d)/v(g)
.endc
.end
"""

NET_CG = """mic-028 CG
VDD vdd 0 5
RD vdd dn 2000
VSEN dn d 0
VSS ss 0 -5
IEE s ss 1m
VG g 0 DC 3 AC 0
M1 d g s s NMOD W=1u L=1u
VIN in 0 DC 0 AC 1
CIN in s 1
""" + MODEL + """
.control
op
print i(vsen)
ac lin 1 1000 1000
print v(d)/v(in)
.endc
.end
"""

NET_CG_RIN = """mic-028 CG input resistance
VDD vdd 0 5
RD vdd d 2000
VSS ss 0 -5
IEE s ss 1m
VG g 0 DC 3 AC 0
M1 d g s s NMOD W=1u L=1u
ITEST 0 s AC 1
""" + MODEL + """
.control
ac lin 1 1000 1000
print v(s)
.endc
.end
"""

NET_CD = """mic-028 CD
VDD vdd 0 5
RS s 0 2000
VG g 0 DC 4 AC 1
M1 vdd g s s NMOD W=1u L=1u
""" + MODEL + """
.control
ac lin 1 1000 1000
print v(s)/v(g)
.endc
.end
"""

NET_CD_ROUT = """mic-028 CD output resistance
VDD vdd 0 5
RS s 0 2000
VG g 0 DC 4 AC 0
M1 vdd g s s NMOD W=1u L=1u
ITEST 0 s AC 1
""" + MODEL + """
.control
ac lin 1 1000 1000
print v(s)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-028")
    par = prob["params"]
    gm, RD, RS = par["gm"], par["RD"], par["RS"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    check("l1 A_v CS", -gm * RD, levels["l1"]["answer"]["value"])
    parts = {p["key"]: p for p in levels["l2"]["answer"]["parts"]}
    check("l2 A_v CG", gm * RD, parts["av"]["value"])
    check("l2 R_in CG", 1 / gm, parts["rin"]["value"])
    # CD nodal: v_s/R_S = g_m(1-v_s).
    check("l3 A_v CD", gm / (1 / RS + gm), levels["l3"]["answer"]["value"])
    check("l4 R_out CD", 1 / (1 / RS + gm), levels["l4"]["answer"]["value"])

    failures += spice_check(NET_CS, {"i(vsen)": 0.001, "v(d)/v(g)": -gm * RD})
    failures += spice_check(NET_CG, {"i(vsen)": 0.001, "v(d)/v(in)": gm * RD})
    failures += spice_check(NET_CG_RIN, {"v(s)": 1 / gm})
    failures += spice_check(NET_CD, {"v(s)/v(g)": gm / (1 / RS + gm)})
    failures += spice_check(NET_CD_ROUT, {"v(s)": 1 / (1 / RS + gm)})

    if failures:
        print(f"FAIL mic-028: {failures}")
        sys.exit(1)
    print("PASS mic-028: all 4 levels independently verified")


if __name__ == "__main__":
    main()
