#!/usr/bin/env python3
"""Independent verification of mic-010 (CE with current-source load).

Re-derives r_o, R_out and gain from the Early voltages; checks both devices
have headroom. ngspice cross-check: with VAF=50 the simulated gain differs
from the hand model by the (1+V_CE/V_A) factor (~2.5%), because the hand model
evaluates g_m at the nominal current; a 3% tolerance is used for that check.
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

NETLIST = """mic-010 CE with pnp current-source load
VCC vcc 0 {VCC}
IBN 0 bn 10u
IBP bp 0 10u
QN out bn 0 NPN
QP out bp vcc PNP
VIN in 0 DC 0 AC 1
CIN in bn 1
.model NPN NPN BF=100 VAF={VA1} IS=1e-16
.model PNP PNP BF=100 VAF={VA2} IS=1e-16
.options TEMP=28.5675
.control
op
print v(out)
ac lin 1 1000 1000
print v(out)/v(in)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-010")
    par = prob["params"]
    IC, VA1, VA2, VCC, VT = par["IC"], par["VA1"], par["VA2"], par["VCC"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # Both devices need headroom at the mid-supply bias.
    Vout_bias = VCC / 2
    if not (Vout_bias > 0.2 and VCC - Vout_bias > 0.2):
        failures.append("insufficient headroom for both devices")

    gm = IC / VT
    ro1, ro2 = VA1 / IC, VA2 / IC
    check("l1 r_o each", ro1, levels["l1"]["answer"]["value"])
    if not close(ro1, ro2):
        failures.append("problem assumes equal Early voltages in l1")
    Rout = 1 / (1 / ro1 + 1 / ro2)
    check("l2 R_out", Rout, levels["l2"]["answer"]["value"])
    Av = -gm * Rout
    check("l3 A_v", Av, levels["l3"]["answer"]["value"])
    check("l3 mistake detector (single r_o)", -gm * ro1, levels["l3"]["answer"]["mistakes"][0]["value"])

    ro2b = 100 / IC
    Routb = 1 / (1 / ro1 + 1 / ro2b)
    check("l4 A_v (V_A2=100)", -gm * Routb, levels["l4"]["answer"]["value"])

    failures += spice_check(NETLIST.format(**par), {
        "v(out)": Vout_bias, "v(out)/v(in)": Av,
    }, tol=0.03)

    if failures:
        print(f"FAIL mic-010: {failures}")
        sys.exit(1)
    print("PASS mic-010: all 4 levels independently verified")


if __name__ == "__main__":
    main()
