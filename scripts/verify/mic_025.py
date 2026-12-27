#!/usr/bin/env python3
"""Independent verification of mic-025 (source follower basics).

Re-derives overdrive, g_m, gain and R_out by nodal/test-source analysis;
checks saturation. ngspice LEVEL=1 cross-checks bias, gain and R_out.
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

NETLIST = """mic-025 source follower
VDD vdd 0 {VDD}
VSEN vdd dd 0
RS s 0 {RS}
M1 dd g s s NMOD W=1u L=1u
VG g 0 DC {VG} AC 1
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
.control
op
print v(s) i(vsen)
ac lin 1 1000 1000
print v(s)/v(g)
.endc
.end
"""

NETLIST_ROUT = """mic-025 output resistance (gate AC grounded, test current)
VDD vdd 0 {VDD}
RS s 0 {RS}
M1 vdd g s s NMOD W=1u L=1u
VG g 0 DC {VG} AC 0
ITEST 0 s AC 1
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
.control
ac lin 1 1000 1000
print v(s)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-025")
    par = prob["params"]
    ID, k, Vt, RS, VDD = par["ID"], par["k"], par["Vt"], par["RS"], par["VDD"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    VOV = math.sqrt(2 * ID / k)
    check("l1 V_OV", VOV, levels["l1"]["answer"]["value"])
    VS = ID * RS
    VGS = Vt + VOV
    if not VDD - VS >= VOV:
        failures.append("not in saturation")
    gm = k * VOV
    check("l2 g_m", gm, levels["l2"]["answer"]["value"])
    # Nodal: v_g = 1; v_s/R_S = g_m(1-v_s).
    Av = gm / (1 / RS + gm)
    check("l3 A_v", Av, levels["l3"]["answer"]["value"])
    check("l3 mistake detector (unity)", 1.0, levels["l3"]["answer"]["mistakes"][0]["value"])
    # R_out: gate AC grounded, test current into source.
    Rout = 1 / (1 / RS + gm)
    check("l4 R_out", Rout, levels["l4"]["answer"]["value"])

    par["VG"] = VS + VGS
    failures += spice_check(NETLIST.format(**par), {
        "v(s)": VS, "i(vsen)": ID, "v(s)/v(g)": Av,
    })
    failures += spice_check(NETLIST_ROUT.format(**par), {"v(s)": Rout})

    if failures:
        print(f"FAIL mic-025: {failures}")
        sys.exit(1)
    print("PASS mic-025: all 4 levels independently verified")


if __name__ == "__main__":
    main()
