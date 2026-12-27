#!/usr/bin/env python3
"""Independent verification of mic-021 (CS with diode-connected load).

Re-derives overdrives, output bias, region and gain by nodal analysis
(load presents 1/g_m2). ngspice LEVEL=1 cross-checks bias and AC gain.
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

NETLIST = """mic-021 diode-connected load
VDD vdd 0 {VDD}
VSEN vdd dd 0
M2 dd dd d d NMOD2 W=1u L=1u
M1 d g 0 0 NMOD1 W=1u L=1u
VG g 0 DC {VGS1} AC 1
.model NMOD1 NMOS LEVEL=1 VTO={Vt} KP={k1} LAMBDA=0
.model NMOD2 NMOS LEVEL=1 VTO={Vt} KP={k2} LAMBDA=0
.control
op
print v(d) i(vsen)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-021")
    par = prob["params"]
    VDD, ID, k1, k2, Vt = par["VDD"], par["ID"], par["k1"], par["k2"], par["Vt"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VOV1 = math.sqrt(2 * ID / k1)
    check("l1 V_OV1", VOV1, levels["l1"]["answer"]["value"])
    VOV2 = math.sqrt(2 * ID / k2)
    VGS2 = Vt + VOV2
    Vout = VDD - VGS2
    check("l2 V_out", Vout, levels["l2"]["answer"]["value"])
    if not Vout >= VOV1:
        failures.append("driver not in saturation")
    gm1 = 2 * ID / VOV1
    gm2 = 2 * ID / VOV2
    parts = {p["key"]: p for p in levels["l3"]["answer"]["parts"]}
    check("l3 g_m1", gm1, parts["gm1"]["value"])
    check("l3 g_m2", gm2, parts["gm2"]["value"])
    # Nodal at output: v_out*g_m2 + g_m1*v_in = 0 (load = diode, 1/g_m2).
    Av = -gm1 / gm2
    check("l4 A_v", Av, levels["l4"]["answer"]["value"])
    if not close(Av, -math.sqrt(k1 / k2)):
        failures.append("gain != -sqrt(k1/k2)")
    check("l4 mistake detector (k ratio)", -k1 / k2, levels["l4"]["answer"]["mistakes"][0]["value"])

    par["VGS1"] = Vt + VOV1
    failures += spice_check(NETLIST.format(**par), {
        "v(d)": Vout, "i(vsen)": ID, "v(d)/v(g)": Av,
    })

    if failures:
        print(f"FAIL mic-021: {failures}")
        sys.exit(1)
    print("PASS mic-021: all 4 levels independently verified")


if __name__ == "__main__":
    main()
