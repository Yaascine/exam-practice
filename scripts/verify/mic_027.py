#!/usr/bin/env python3
"""Independent verification of mic-027 (common-gate stage).

Nodal analysis with the gate at AC ground and R_S at the source; R_in by test
source; region check. ngspice LEVEL=1 cross-checks bias and both gains.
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

NETLIST = """mic-027 common-gate
VDD vdd 0 {VDD}
RD vdd dn {RD}
VSEN dn d 0
RS s 0 {RS}
VG g 0 DC {VG} AC 0
M1 d g s s NMOD W=1u L=1u
VIN in 0 DC 0 AC 1
CIN in x 1
RSIG x s {Rsig}
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
.control
op
print v(d) v(s) i(vsen)
ac lin 1 1000 1000
print v(d)/v(in)
print v(d)/v(s)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-027")
    par = prob["params"]
    ID, k, Vt, RD, RS = par["ID"], par["k"], par["Vt"], par["RD"], par["RS"]
    VG, VDD, Rsig = par["VG"], par["VDD"], par["Rsig"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VOV = math.sqrt(2 * ID / k)
    gm = k * VOV
    check("l1 g_m", gm, levels["l1"]["answer"]["value"])
    # Bias consistency and region.
    VS = ID * RS
    if not close(VG - VS, Vt + VOV):
        failures.append("stated gate bias inconsistent with the bias current")
    VD = VDD - ID * RD
    if not VD - VS >= VOV:
        failures.append("not in saturation")

    # R_in looking into the source (test source, gate grounded, R_S excluded).
    Rin = 1 / gm
    check("l2 R_in", Rin, levels["l2"]["answer"]["value"])

    # Nodal: v_g = 0; (v_s-1)/Rsig + v_s/RS + gm*v_s = 0; v_d = gm*v_s*RD.
    vs = (1 / Rsig) / (1 / Rsig + 1 / RS + gm)
    vd = gm * vs * RD
    check("l3 A_v (source->drain)", vd / vs, levels["l3"]["answer"]["value"])
    check("l4 G_v", vd, levels["l4"]["answer"]["value"])
    check("l4 mistake detector", vd / vs, levels["l4"]["answer"]["mistakes"][0]["value"])

    failures += spice_check(NETLIST.format(**par), {
        "v(d)": VD, "v(s)": VS, "i(vsen)": ID, "v(d)/v(in)": vd, "v(d)/v(s)": vd / vs,
    })

    if failures:
        print(f"FAIL mic-027: {failures}")
        sys.exit(1)
    print("PASS mic-027: all 4 levels independently verified")


if __name__ == "__main__":
    main()
