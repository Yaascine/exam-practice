#!/usr/bin/env python3
"""Independent verification of mic-022 (CS with current-source load, lambda).

Hand model: g_m = 2I_D/V_OV, r_o = 1/(lambda*I_D) at the stated bias current.
NOTE: ngspice LEVEL=1 with LAMBDA>0 differs from this hand model by the
(1+lambda*V_DS) factor (its g_m uses the actual current while its r_o uses the
nominal one), so no AC SPICE cross-check is used here; the DC bias symmetry
is checked instead. The gain |A_v| = 1/(lambda*V_OV) is convention-independent.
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

NETLIST = """mic-022 CS with PMOS current-source load (DC symmetry check)
VDD vdd 0 {VDD}
M1 d g 0 0 NMOD W=1u L=1u
M2 d vb vdd vdd PMOD W=1u L=1u
VG g 0 DC 1.5
VB vb 0 1.5
.model NMOD NMOS LEVEL=1 VTO=0.5 KP=1e-3 LAMBDA={lam}
.model PMOD PMOS LEVEL=1 VTO=-0.5 KP=1e-3 LAMBDA={lam}
.control
op
print v(d)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-022")
    par = prob["params"]
    ID, VOV, lam, VDD = par["ID"], par["VOV"], par["lam"], par["VDD"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # Both devices at mid-supply: V_DS = V_DD/2 must exceed V_OV.
    VDS = VDD / 2
    if not VDS >= VOV:
        failures.append("devices not in saturation at the stated bias")

    gm = 2 * ID / VOV
    check("l1 g_m", gm, levels["l1"]["answer"]["value"])
    ro = 1 / (lam * ID)
    check("l2 r_o", ro, levels["l2"]["answer"]["value"])
    Rout = 1 / (1 / ro + 1 / ro)
    check("l3 R_out", Rout, levels["l3"]["answer"]["value"])
    Av = -gm * Rout
    check("l4 A_v", Av, levels["l4"]["answer"]["value"])
    if not close(abs(Av), 1 / (lam * VOV)):
        failures.append("|A_v| != 1/(lambda*V_OV)")
    check("l4 mistake detector (single r_o)", -gm * ro, levels["l4"]["answer"]["mistakes"][0]["value"])

    # Boss: lambda for |A_v| = 40 at the same bias.
    lam2 = gm / (2 * ID * 40)
    check("l5 lambda for |A_v|=40", lam2, levels["l5"]["answer"]["value"])

    failures += spice_check(NETLIST.format(**par), {"v(d)": VDS})

    if failures:
        print(f"FAIL mic-022: {failures}")
        sys.exit(1)
    print("PASS mic-022: all 5 levels independently verified")


if __name__ == "__main__":
    main()
