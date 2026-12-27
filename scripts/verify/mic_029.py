#!/usr/bin/env python3
"""Independent verification of mic-029 (non-inverting amp, finite open-loop gain).

Solves the feedback circuit by nodal analysis with a finite-gain VCVS model
(not the feedback formula). ngspice cross-checks with an E-element op-amp.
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

NETLIST = """mic-029 non-inverting amplifier
VIN inp 0 DC 1 AC 1
R1 inn 0 {R1}
R2 out inn {R2}
E1 out 0 inp inn {A}
.control
op
print v(out)
ac lin 1 1000 1000
print v(out)/v(inp)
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-029")
    par = prob["params"]
    R1, R2, A = par["R1"], par["R2"], par["A"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    ideal = 1 + R2 / R1
    check("l1 ideal gain", ideal, levels["l1"]["answer"]["value"])
    beta = R1 / (R1 + R2)
    check("l2 feedback factor", beta, levels["l2"]["answer"]["value"])

    # Nodal: v_x at inverting input, v_out = A(v_in - v_x), v_in = 1.
    # v_x/R1 + (v_x-v_out)/R2 = 0 ; A*v_x + v_out = A.
    det = (1 / R1 + 1 / R2) * 1 - (-1 / R2) * A
    vx = (0 * 1 - (-1 / R2) * A) / det
    vout = ((1 / R1 + 1 / R2) * A - 0 * A) / det
    check("l3 actual gain", vout, levels["l3"]["answer"]["value"])
    check("l3 mistake detector (ideal)", ideal, levels["l3"]["answer"]["mistakes"][0]["value"])
    err = (ideal - vout) / ideal * 100
    check("l4 error %", err, levels["l4"]["answer"]["value"])
    # Cross-check with the feedback formula.
    if not close(vout, A / (1 + A * beta)):
        failures.append("nodal gain disagrees with feedback formula")

    failures += spice_check(NETLIST.format(**par), {"v(out)": vout, "v(out)/v(inp)": vout})

    if failures:
        print(f"FAIL mic-029: {failures}")
        sys.exit(1)
    print("PASS mic-029: all 4 levels independently verified")


if __name__ == "__main__":
    main()
