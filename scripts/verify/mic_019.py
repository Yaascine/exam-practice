#!/usr/bin/env python3
"""Independent verification of mic-019 (MOS current mirror).

Solves the reference-branch equation by bisection, re-derives the copied
current, compliance and the lambda error. ngspice LEVEL=1 cross-checks the
lambda=0 mirror exactly, and the lambda=0.1 case with an ideal reference
(the stiff-reference approximation is good to ~0.2%).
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

NETLIST0 = """mic-019 mirror, lambda=0
VDD vdd 0 {VDD}
RREF vdd g {RREF}
M1 g g 0 0 NMOD1 W=1u L=1u
M2 d g 0 0 NMOD2 W=1u L=1u
VOUT dn 0 3
VSEN dn d 0
.model NMOD1 NMOS LEVEL=1 VTO={Vt} KP={k1} LAMBDA=0
.model NMOD2 NMOS LEVEL=1 VTO={Vt} KP={k2} LAMBDA=0
.control
op
print v(g) i(vsen)
.endc
.end
"""

NETLISTL = """mic-019 mirror, lambda=0.1, ideal reference
VDD vdd 0 {VDD}
IREF vdd g 0.5m
M1 g g 0 0 NMOD1 W=1u L=1u
M2 d g 0 0 NMOD2 W=1u L=1u
VOUT dn 0 {Vout}
VSEN dn d 0
.model NMOD1 NMOS LEVEL=1 VTO={Vt} KP={k1} LAMBDA={lam}
.model NMOD2 NMOS LEVEL=1 VTO={Vt} KP={k2} LAMBDA={lam}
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
    prob = next(p for p in data["problems"] if p["id"] == "mic-019")
    par = prob["params"]
    VDD, RREF, k1, k2, Vt = par["VDD"], par["RREF"], par["k1"], par["k2"], par["Vt"]
    lam, Vout = par["lam"], par["Vout"]
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    # Reference branch: (VDD-VGS)/RREF = k1/2 (VGS-Vt)^2. Bisect on [Vt, VDD].
    def f(vgs):
        return (VDD - vgs) / RREF - 0.5 * k1 * (vgs - Vt) ** 2

    lo, hi = Vt, VDD
    assert f(lo) > 0 and f(hi) < 0
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    VGS = (lo + hi) / 2
    check("l1 V_GS", VGS, levels["l1"]["answer"]["value"])
    IREF = (VDD - VGS) / RREF
    # Diode-connected device is always saturated when on.
    if not VGS > Vt:
        failures.append("reference device off")
    Iout = IREF * k2 / k1
    check("l2 I_out", Iout, levels["l2"]["answer"]["value"])
    Voutmin = VGS - Vt
    check("l3 V_out,min", Voutmin, levels["l3"]["answer"]["value"])
    if not Vout >= Voutmin:
        failures.append("output device not saturated in l4")
    Iout_l = Iout * (1 + lam * Vout) / (1 + lam * VGS)
    check("l4 I_out (lambda)", Iout_l, levels["l4"]["answer"]["value"])
    check("l4 mistake detector (no lambda)", Iout, levels["l4"]["answer"]["mistakes"][0]["value"])

    failures += spice_check(NETLIST0.format(**par), {"v(g)": VGS, "i(vsen)": Iout})
    failures += spice_check(NETLISTL.format(**par), {"i(vsen)": Iout_l})

    if failures:
        print(f"FAIL mic-019: {failures}")
        sys.exit(1)
    print("PASS mic-019: all 4 levels independently verified")


if __name__ == "__main__":
    main()
