#!/usr/bin/env python3
"""ngspice cross-check of mic-001.

The hand model (square law, k = 1 mA/V^2, V_t = 1 V, no r_o, no body effect)
maps exactly to SPICE LEVEL=1 with KP=1e-3, VTO=1, LAMBDA=0, W=L=1u and the
body tied to the source. Skips gracefully if ngspice is not installed.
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

NETLIST = """mic-001 operating point cross-check
VDD vdd 0 {VDD}
R1 vdd g {R1}
R2 g 0 {R2}
RD vdd dn {RD}
VSEN dn d 0
RS s 0 {RS}
M1 d g s s NMOD W=1u L=1u
.model NMOD NMOS LEVEL=1 VTO={Vt} KP={k} LAMBDA=0
.control
op
print v(g) v(d) v(s) i(vsen)
.endc
.end
"""


def main():
    if shutil.which("ngspice") is None:
        print("SKIP mic-001 ngspice: ngspice not installed")
        return
    par = json.loads(DATA.read_text())["problems"][0]["params"]
    with tempfile.TemporaryDirectory() as td:
        cir = pathlib.Path(td) / "mic001.cir"
        cir.write_text(NETLIST.format(**par))
        out = subprocess.run(
            ["ngspice", "-b", str(cir)], capture_output=True, text=True, timeout=60
        ).stdout

    values = {}
    for line in out.splitlines():
        m = re.match(r"^\s*([vi]\([a-z0-9_]+\))\s*=\s*([-+]?\d+\.?\d*(?:[eE][-+]?\d+)?)", line)
        if m:
            values[m.group(1)] = float(m.group(2))

    expected = {"v(g)": 4.0, "v(d)": 7.0, "v(s)": 2.0, "i(vsen)": 0.0005}
    failures = []
    for name, exp in expected.items():
        got = values.get(name)
        if got is None:
            failures.append(f"{name}: not found in ngspice output")
            continue
        ok = abs(got - exp) <= max(1e-9, 1e-4 * abs(exp))
        print(f"  {'PASS' if ok else 'FAIL'}  ngspice {name}: {got:.9g} (expected {exp:.9g})")
        if not ok:
            failures.append(name)
    if failures:
        print(f"FAIL mic-001 ngspice: {failures}")
        sys.exit(1)
    print("PASS mic-001 ngspice cross-check")


if __name__ == "__main__":
    main()