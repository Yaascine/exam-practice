#!/usr/bin/env python3
"""Independent verification of mic-030 (inverting amp, finite gain, design bound).

Nodal analysis with a finite-gain VCVS for gain and input resistance; the
minimum open-loop gain is found by BISECTION on the gain magnitude. ngspice
cross-checks gain and input resistance with an E-element op-amp.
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

NETLIST = """mic-030 inverting amplifier
VIN in 0 DC 1 AC 1
R1 in inn {R1}
R2 out inn {R2}
E1 out 0 0 inn {A}
.control
op
print v(out)
print -v(in)/i(vin)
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


def solve_circuit(R1, R2, A, vin=1.0):
    """Nodal: (vx-vin)/R1 + (vx-vout)/R2 = 0 ; vout = -A*vx."""
    # (1/R1+1/R2) vx - vout/R2 = vin/R1 ; A*vx + vout = 0
    det = (1 / R1 + 1 / R2) * 1 - (-1 / R2) * A
    vx = (vin / R1 * 1 - (-1 / R2) * 0) / det
    vout = ((1 / R1 + 1 / R2) * 0 - (vin / R1) * A) / det
    return vx, vout


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-030")
    par = prob["params"]
    R1, R2, A = par["R1"], par["R2"], par["A"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    ideal = -R2 / R1
    check("l1 ideal gain", ideal, levels["l1"]["answer"]["value"])
    vx, vout = solve_circuit(R1, R2, A)
    check("l2 actual gain", vout, levels["l2"]["answer"]["value"])
    check("l2 mistake detector (ideal)", ideal, levels["l2"]["answer"]["mistakes"][0]["value"])
    Rin = 1.0 / ((1 - vx) / R1)
    check("l3 R_in", Rin, levels["l3"]["answer"]["value"])

    # Minimum A for |gain| >= 0.99*|ideal| by bisection (gain increases with A).
    target = 0.99 * R2 / R1
    lo, hi = 1.0, 1e7
    for _ in range(200):
        mid = (lo + hi) / 2
        _, g = solve_circuit(R1, R2, mid)
        if abs(g) < target:
            lo = mid
        else:
            hi = mid
    Amin = (lo + hi) / 2
    check("l4 A_min", Amin, levels["l4"]["answer"]["value"])
    _, gcheck = solve_circuit(R1, R2, Amin)
    if not close(abs(gcheck), target, rel=1e-6):
        failures.append("A_min does not give exactly 99% of ideal")

    failures += spice_check(NETLIST.format(**par), {
        "v(out)": vout, "-v(in)/i(vin)": Rin, "v(out)/v(in)": vout,
    })

    if failures:
        print(f"FAIL mic-030: {failures}")
        sys.exit(1)
    print("PASS mic-030: all 4 levels independently verified")


if __name__ == "__main__":
    main()
