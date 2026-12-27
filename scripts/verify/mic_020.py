#!/usr/bin/env python3
"""Independent verification of mic-020 (fixed-bias CS core).

Re-derives bias, region, g_m (two forms) and gain; ngspice LEVEL=1 maps the
square law exactly (KP=k, VTO=Vt, LAMBDA=0, body tied to source).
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

NETLIST = """mic-020 fixed-bias CS
VDD vdd 0 {VDD}
RD vdd dn {RD}
VSEN dn d 0
VGS g 0 DC {VGS} AC 1
M1 d g 0 0 NMOD W=1u L=1u
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-020")
    par = prob["params"]
    VDD, VGS, RD, Vt, k = par["VDD"], par["VGS"], par["RD"], par["Vt"], par["k"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VOV = VGS - Vt
    ID = 0.5 * k * VOV ** 2
    check("l1 I_D", ID, levels["l1"]["answer"]["value"])
    check("l1 mistake detector (uses V_GS)", 0.5 * k * VGS ** 2, levels["l1"]["answer"]["mistakes"][0]["value"])
    VDS = VDD - ID * RD
    check("l2 V_DS", VDS, levels["l2"]["answer"]["value"])
    if not (VGS > Vt and VDS >= VOV):
        failures.append("not in saturation")
    gm = k * VOV
    if not close(gm, 2 * ID / VOV):
        failures.append("g_m forms disagree")
    check("l3 g_m", gm, levels["l3"]["answer"]["value"])
    check("l4 A_v", -gm * RD, levels["l4"]["answer"]["value"])

    failures += spice_check(NETLIST.format(**par), {
        "v(d)": VDS, "i(vsen)": ID, "v(d)/v(g)": -gm * RD,
    })

    if failures:
        print(f"FAIL mic-020: {failures}")
        sys.exit(1)
    print("PASS mic-020: all 4 levels independently verified")


if __name__ == "__main__":
    main()
