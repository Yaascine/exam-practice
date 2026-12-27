#!/usr/bin/env python3
"""Independent verification of mic-012 (design R_E for a target gain).

Finds R_E by BISECTION on the nodal-analysis gain (not the algebraic design
formula), then re-derives R_in, the loaded overall gain (full nodal solve with
R_sig), and the beta=50 input resistance. ngspice cross-checks the design.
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

NETLIST = """mic-012 designed degenerated CE
VCC vcc 0 {VCC}
RC vcc dn {RC}
VSEN dn c 0
IB 0 b {IB}
RE e 0 {RE}
Q1 c b e NPN
VIN in 0 DC 0 AC 1
CIN in x 1
{rsig}
.model NPN NPN BF={beta} IS=1e-16
.options TEMP=28.5675
.control
ac lin 1 1000 1000
print v(c)/v(in)
print -v(b)/i(vin)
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


def solve2(A, b):
    det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
    return [
        (b[0] * A[1][1] - A[0][1] * b[1]) / det,
        (A[0][0] * b[1] - b[0] * A[1][0]) / det,
    ]


def gain_with_RE(gm, rpi, RC, RE):
    ve = (1 / rpi + gm) / (1 / RE + 1 / rpi + gm)
    return -gm * (1 - ve) * RC


def main():
    data = json.loads(DATA.read_text())
    prob = next(p for p in data["problems"] if p["id"] == "mic-012")
    par = prob["params"]
    IC, beta, RC, Avt, Rsig = par["IC"], par["beta"], par["RC"], par["Avtarget"], par["Rsig"]
    VCC, VT = par["VCC"], par["VT"]
    par["IB"] = IC / beta
    levels = {lv["id"]: lv for lv in prob["levels"]}
    failures = []

    def check(name, got, expected):
        ok = close(got, expected)
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: computed {got:.9g}, stored {expected:.9g}")
        if not ok:
            failures.append(name)

    gm = IC / VT
    rpi = beta / gm

    # Design R_E by bisection on |A_v(RE)| = target (gain decreases with RE).
    lo, hi = 1.0, 10000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if abs(gain_with_RE(gm, rpi, RC, mid)) > Avt:
            lo = mid
        else:
            hi = mid
    RE = (lo + hi) / 2
    check("l1 R_E", RE, levels["l1"]["answer"]["value"])
    par["RE"] = RE

    Rin = rpi + (beta + 1) * RE
    check("l2 R_in", Rin, levels["l2"]["answer"]["value"])

    # Full nodal solve with R_sig: unknowns v_b, v_e (v_sig = 1).
    A = [
        [1 / Rsig + 1 / rpi, -1 / rpi],
        [-(1 / rpi + gm), 1 / RE + 1 / rpi + gm],
    ]
    vb, ve = solve2(A, [1 / Rsig, 0.0])
    vc = -gm * (vb - ve) * RC
    check("l3 G_v", vc, levels["l3"]["answer"]["value"])

    rpi50 = 50 / gm
    Rin50 = rpi50 + 51 * RE
    check("l4 R_in (beta=50)", Rin50, levels["l4"]["answer"]["value"])

    failures += spice_check(NETLIST.format(rsig="VSHORT x b 0", **par), {
        "v(c)/v(in)": -Avt, "-v(b)/i(vin)": Rin,
    })
    failures += spice_check(NETLIST.format(rsig="RSIG x b 1000", **par), {
        "v(c)/v(in)": vc,
    })

    if failures:
        print(f"FAIL mic-012: {failures}")
        sys.exit(1)
    print("PASS mic-012: all 4 levels independently verified")


if __name__ == "__main__":
    main()
