#!/usr/bin/env python3
"""Independent verification of mic-011 (CE with partial emitter bypass).

Re-derives gain and input resistance by nodal analysis of the hybrid-pi model
with only R_E1 unbypassed; repeats with the bypass removed. ngspice cross-check
uses a forced base current (I_C exact) and a 1 F bypass capacitor.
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

NETLIST = """mic-011 partial bypass
VCC vcc 0 {VCC}
RC vcc dn {RC}
VSEN dn c 0
IB 0 b {IB}
RE1 e x {RE1}
RE2 x 0 {RE2}
{byp}
Q1 c b e NPN
VIN in 0 DC 0 AC 1
CIN in b 1
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
op
print v(c) v(e) i(vsen)
ac lin 1 1000 1000
print v(c)/v(in)
print -v(b)/i(vin)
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


def stage(gm, rpi, RC, RE_unbyp):
    """Nodal solution with v_b = 1: returns (A_v, R_in)."""
    ve = (1 / rpi + gm) / (1 / RE_unbyp + 1 / rpi + gm)
    vc = -gm * (1 - ve) * RC
    iin = (1 - ve) / rpi
    return vc, 1 / iin


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-011")
    par = prob["params"]
    IC, beta, RC, RE1, RE2 = par["IC"], par["beta"], par["RC"], par["RE1"], par["RE2"]
    VCC, VT = par["VCC"], par["VT"]
    par["IB"] = IC / beta
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # DC region sanity: V_E ~ I_E*(RE1+RE2), V_C = VCC - IC*RC.
    VE = IC * (RE1 + RE2)
    VC = VCC - IC * RC
    if not VC - VE > 0.2:
        failures.append("not in forward active")

    gm = IC / VT
    rpi = beta / gm
    parts = {p["key"]: p for p in levels["l1"]["answer"]["parts"]}
    check("l1 g_m", gm, parts["gm"]["value"])
    check("l1 r_pi", rpi, parts["rpi"]["value"])

    Av, Rin = stage(gm, rpi, RC, RE1)
    check("l2 A_v", Av, levels["l2"]["answer"]["value"])
    check("l3 R_in", Rin, levels["l3"]["answer"]["value"])
    Av2, _ = stage(gm, rpi, RC, RE1 + RE2)
    check("l4 A_v (no bypass)", Av2, levels["l4"]["answer"]["value"])
    check("l2 mistake detector (no degen)", -gm * RC, levels["l2"]["answer"]["mistakes"][0]["value"])

    failures += spice_check(NETLIST.format(byp="CBYP x 0 1", **par), {
        "v(c)": VC, "i(vsen)": IC, "v(c)/v(in)": Av, "-v(b)/i(vin)": Rin,
    })
    failures += spice_check(NETLIST.format(byp="* bypass removed", **par), {
        "v(c)/v(in)": Av2,
    })

    if failures:
        print(f"FAIL mic-011: {failures}")
        sys.exit(1)
    print("PASS mic-011: all 4 levels independently verified")


if __name__ == "__main__":
    main()
