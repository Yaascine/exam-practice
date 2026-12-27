#!/usr/bin/env python3
"""Independent verification of mic-009 (loaded CE with source resistance).

Re-derives R_in, stage gain, overall gain by NODAL ANALYSIS of the hybrid-pi
circuit, and R_out with the input zeroed. ngspice cross-checks bias, overall
gain and output resistance.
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

NETLIST = """mic-009 loaded CE
VCC vcc 0 {VCC}
RC vcc dn {RC}
VSEN dn c 0
RL c y {RL}
CL y 0 1
IB 0 b {IB}
VIN in 0 DC 0 AC 1
CIN in x 1
RSIG x b {Rsig}
Q1 c b 0 NPN
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
op
print v(c) i(vsen)
ac lin 1 1000 1000
print v(c)/v(in) v(b)/v(in)
.endc
.end
"""

NETLIST_ROUT = """mic-009 output resistance (input zeroed, load removed)
VCC vcc 0 {VCC}
RC vcc c {RC}
IB 0 b {IB}
ITEST 0 c AC 1
Q1 c b 0 NPN
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
ac lin 1 1000 1000
print v(c)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-009")
    par = prob["params"]
    IC, beta, VCC, RC, RL, Rsig, VT = (
        par["IC"], par["beta"], par["VCC"], par["RC"], par["RL"], par["Rsig"], par["VT"]
    )
    par["IB"] = IC / beta
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    if not VCC - IC * RC > 0.2:
        failures.append("not in forward active")
    gm = IC / VT
    rpi = beta / gm
    check("l1 R_in", rpi, levels["l1"]["answer"]["value"])

    # Nodal analysis: unknowns v_b, v_c; v_sig = 1.
    # (v_b-1)/Rsig + v_b/rpi = 0
    # v_c/RC + v_c/RL + gm*v_b = 0
    vb = 1.0 / (1 + Rsig / rpi)
    vc = -gm * vb / (1 / RC + 1 / RL)
    check("l2 A_v (base->collector)", vc / vb, levels["l2"]["answer"]["value"])
    check("l3 G_v", vc, levels["l3"]["answer"]["value"])

    # R_out: input zeroed -> v_b = 0 -> controlled source off; load excluded.
    Rout = 1.0 / (1 / RC)
    check("l4 R_out", Rout, levels["l4"]["answer"]["value"])

    failures += spice_check(NETLIST.format(**par), {
        "v(c)": VCC - IC * RC, "i(vsen)": IC, "v(c)/v(in)": vc, "v(b)/v(in)": vb,
    })
    failures += spice_check(NETLIST_ROUT.format(**par), {"v(c)": Rout})

    if failures:
        print(f"FAIL mic-009: {failures}")
        sys.exit(1)
    print("PASS mic-009: all 4 levels independently verified")


if __name__ == "__main__":
    main()
