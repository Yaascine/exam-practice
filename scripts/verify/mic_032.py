#!/usr/bin/env python3
"""Independent verification of mic-032 (MOS triode-region operation).

Re-derives the region test, triode current, channel resistance and the
saturation edge. ngspice LEVEL=1 reproduces the triode equation exactly.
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

NETLIST = """mic-032 triode operation
VG g 0 {VGS}
VD dn 0 {VDS}
VSEN dn d 0
M1 d g 0 0 NMOD W=1u L=1u
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
.control
op
print i(vsen)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-032")
    par = prob["params"]
    VGS, VDS, Vt, k = par["VGS"], par["VDS"], par["Vt"], par["k"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VOV = VGS - Vt
    region = "cutoff" if VGS <= Vt else ("triode" if VDS < VOV else "saturation")
    stored = levels["l1"]["answer"]["value"]
    ok = region == stored
    print(f"  {'PASS' if ok else 'FAIL'}  l1 region: computed {region}, stored {stored}")
    if not ok:
        failures.append("l1 region")

    ID = k * (VOV * VDS - VDS ** 2 / 2)
    check("l2 I_D", ID, levels["l2"]["answer"]["value"])
    check("l2 mistake detector (sat formula)", 0.5 * k * VOV ** 2, levels["l2"]["answer"]["mistakes"][0]["value"])
    check("l3 R_DS", VDS / ID, levels["l3"]["answer"]["value"])
    check("l4 V_DS edge", VOV, levels["l4"]["answer"]["value"])
    # At the edge, triode and saturation expressions must agree.
    if not close(k * (VOV * VOV - VOV ** 2 / 2), 0.5 * k * VOV ** 2):
        failures.append("triode/saturation boundary inconsistent")

    failures += spice_check(NETLIST.format(**par), {"i(vsen)": ID})

    if failures:
        print(f"FAIL mic-032: {failures}")
        sys.exit(1)
    print("PASS mic-032: all 4 levels independently verified")


if __name__ == "__main__":
    main()
