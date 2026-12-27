#!/usr/bin/env python3
"""Independent verification of mic-008 (basic CE stage).

Re-derives bias, region, g_m and gain from parameters; cross-checks the DC
operating point and AC gain with ngspice (BF=100, TEMP tuned so V_T = 26 mV;
I_C = beta*I_B is exact for a forced base current).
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

NETLIST = """mic-008 CE stage
VCC vcc 0 {VCC}
RC vcc dn {RC}
VSEN dn c 0
IB 0 b {IB}
VIN in 0 DC 0 AC 1
CIN in b 1
Q1 c b 0 NPN
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
op
print v(c) i(vsen)
ac lin 1 1000 1000
print v(c)/v(in)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-008")
    par = prob["params"]
    IB, beta, VCC, RC, VT = par["IB"], par["beta"], par["VCC"], par["RC"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    IC = beta * IB
    check("l1 I_C", IC, levels["l1"]["answer"]["value"])
    VCE = VCC - IC * RC
    check("l2 V_CE", VCE, levels["l2"]["answer"]["value"])
    if not VCE > 0.2:
        failures.append("not in forward active")
    gm = IC / VT
    check("l3 g_m", gm, levels["l3"]["answer"]["value"])
    Av = -gm * RC
    check("l4 A_v", Av, levels["l4"]["answer"]["value"])

    failures += spice_check(NETLIST.format(**par), {
        "v(c)": VCE, "i(vsen)": IC, "v(c)/v(in)": Av,
    })

    if failures:
        print(f"FAIL mic-008: {failures}")
        sys.exit(1)
    print("PASS mic-008: all 4 levels independently verified")


if __name__ == "__main__":
    main()
