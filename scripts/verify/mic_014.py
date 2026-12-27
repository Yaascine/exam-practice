#!/usr/bin/env python3
"""Independent verification of mic-014 (common-base basics).

Re-derives bias and region, then input resistance and gains by nodal analysis
(base at AC ground). ngspice cross-check with a forced emitter current.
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

NETLIST = """mic-014 common-base
VCC vcc 0 {VCC}
RC vcc dn {RC}
VSEN dn c 0
VEE ee 0 {VEE}
IEE e ee {IE}
Q1 c 0 e NPN
VIN in 0 DC 0 AC 1
CIN in x 1
RSIG x e {Rsig}
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
op
print v(c) i(vsen)
ac lin 1 1000 1000
print v(c)/v(in)
print -v(e)/i(vin)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-014")
    par = prob["params"]
    IE, beta, RC, VCC = par["IE"], par["beta"], par["RC"], par["VCC"]
    Rsig, VBE, VT = par["Rsig"], par["VBE"], par["VT"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    IC = beta / (beta + 1) * IE
    check("l1 I_C", IC, levels["l1"]["answer"]["value"])
    VC = VCC - IC * RC
    VE = -VBE
    if not VC - VE > 0.2:
        failures.append("not in forward active")

    gm = IC / VT
    rpi = beta / gm
    # Nodal: base grounded, emitter driven through Rsig (v_sig = 1).
    ve = (1 / Rsig) / (1 / Rsig + 1 / rpi + gm)
    vc = gm * ve * RC
    isig = (1 - ve) / Rsig
    Rin = ve / isig
    check("l2 R_in", Rin, levels["l2"]["answer"]["value"])
    if not close(Rin, VT / IE, rel=1e-9):
        failures.append("R_in != V_T/I_E")
    check("l3 A_v (emitter->collector)", vc / ve, levels["l3"]["answer"]["value"])
    check("l4 G_v", vc, levels["l4"]["answer"]["value"])
    check("l4 mistake detector", vc / ve, levels["l4"]["answer"]["mistakes"][0]["value"])

    failures += spice_check(NETLIST.format(**par), {
        "v(c)": VC, "i(vsen)": IC, "v(c)/v(in)": vc, "-v(e)/i(vin)": Rin,
    })

    if failures:
        print(f"FAIL mic-014: {failures}")
        sys.exit(1)
    print("PASS mic-014: all 4 levels independently verified")


if __name__ == "__main__":
    main()
