#!/usr/bin/env python3
"""Independent verification of mic-017 (current-source-biased follower + load).

Nodal analysis for the gain chain and R_out; cutoff-swing limit from KCL with
i_E = 0. ngspice cross-check: forced I_EE makes I_C exact; AC gain and R_out
match the hand model (V_T tuned to 26 mV).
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

NETLIST = """mic-017 follower with current-source bias
VCC vcc 0 {VCC}
VSEN vcc c 0
VEE ee 0 {VEE}
IEE e ee {IEE}
Q1 c b e NPN
VSIG in 0 DC {VB} AC 1
RSIG in b {Rsig}
RL e y {RL}
CL y 0 1
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
op
print i(vsen)
ac lin 1 1000 1000
print v(e)/v(in)
.endc
.end
"""

NETLIST_ROUT = """mic-017 output resistance (input zeroed, load excluded)
VCC vcc 0 {VCC}
VEE ee 0 {VEE}
IEE e ee {IEE}
Q1 vcc b e NPN
VSIG in 0 DC {VB} AC 0
RSIG in b {Rsig}
ITEST 0 e AC 1
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
ac lin 1 1000 1000
print v(e)
.endc
.end
"""


def close(a, b, rel=1e-6, abs_=1e-12):
    return abs(a - b) <= max(abs_, rel * abs(b))


def solve2(A, b):
    det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    return [
        (b[0] * A[1][1] - A[0][1] * b[1]) / det,
        (A[0][0] * b[1] - b[0] * A[1][0]) / det,
    ]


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
    prob = next(p for p in data["problems"] if p["id"] == "mic-017")
    par = prob["params"]
    IEE, beta, RL, Rsig = par["IEE"], par["beta"], par["RL"], par["Rsig"]
    VCC, VB, VBE, VT = par["VCC"], par["VB"], par["VBE"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    IC = beta / (beta + 1) * IEE
    VE = VB - VBE
    if not VCC - VE > 0.2:
        failures.append("not in forward active")
    gm = IC / VT
    rpi = beta / gm
    parts = {p["key"]: p for p in levels["l1"]["answer"]["parts"]}
    check("l1 g_m", gm, parts["gm"]["value"])
    check("l1 r_pi", rpi, parts["rpi"]["value"])

    # Driven case: emitter load is RL (current source is AC open).
    A = [
        [1 / Rsig + 1 / rpi, -1 / rpi],
        [-(1 / rpi + gm), 1 / RL + 1 / rpi + gm],
    ]
    vb, ve = solve2(A, [1 / Rsig, 0.0])
    check("l2 A_v (base->emitter)", ve / vb, levels["l2"]["answer"]["value"])
    check("l3 G_v", ve, levels["l3"]["answer"]["value"])
    check("l3 mistake detector", ve / vb, levels["l3"]["answer"]["mistakes"][0]["value"])

    # R_out: input zeroed, load excluded, test current into emitter.
    A = [
        [1 / Rsig + 1 / rpi, -1 / rpi],
        [-(1 / rpi + gm), 1 / rpi + gm],
    ]
    _, ve_t = solve2(A, [0.0, 1.0])
    check("l4 R_out", ve_t, levels["l4"]["answer"]["value"])

    # Boss: cutoff when i_E = 0 -> all of I_EE flows through RL.
    check("l5 v_out,min", -IEE * RL, levels["l5"]["answer"]["value"])

    failures += spice_check(NETLIST.format(**par), {
        "i(vsen)": IC, "v(e)/v(in)": ve,
    })
    failures += spice_check(NETLIST_ROUT.format(**par), {"v(e)": ve_t})

    if failures:
        print(f"FAIL mic-017: {failures}")
        sys.exit(1)
    print("PASS mic-017: all 5 levels independently verified")


if __name__ == "__main__":
    main()
