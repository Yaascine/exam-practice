#!/usr/bin/env python3
"""Independent verification of calc-027 (Fourier transform of e^{-|t|},
convention F(w) = integral f(t) e^{-i w t} dt). Transform by Simpson on the
two half-lines (truncation at |t|=40, tail < 2e-17); the frequency integral
for the inversion check uses the substitution w = tan(u). Stdlib only."""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src" / "data" / "subjects" / "calculus.json"
PI = math.pi


def simpson(f, a, b, n=20000):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def ev(expr, **vars):
    env = {"__builtins__": {}, "sin": math.sin, "cos": math.cos, "sqrt": math.sqrt,
           "exp": math.exp, "abs": abs, "pi": math.pi, "e": math.e}
    env.update(vars)
    return eval(expr.replace("^", "**"), env)


def main():
    prob = next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == "calc-027")
    lv = {x["id"]: x for x in prob["levels"]}
    fails = []

    def close(name, got, exp, tol=1e-4):
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'} {name}: computed {got:.8f}, stored {exp}")
        if not ok:
            fails.append(name)

    T = 40.0

    def Fnum(w):
        re = simpson(lambda t: math.exp(t) * math.cos(w * t), -T, 0) \
           + simpson(lambda t: math.exp(-t) * math.cos(w * t), 0, T)
        im = -simpson(lambda t: math.exp(t) * math.sin(w * t), -T, 0) \
             - simpson(lambda t: math.exp(-t) * math.sin(w * t), 0, T)
        return re, im

    close("l2 F(0)", Fnum(0.0)[0], lv["l2"]["answer"]["value"])
    for w in (0.3, 1.0, 2.5):
        re, im = Fnum(w)
        close(f"l3 F expr at w={w}", re, ev(lv["l3"]["answer"]["expr"], w=w))
        close(f"l1 real (imag=0) at w={w}", im, 0, tol=1e-9)
        re_m, _ = Fnum(-w)
        close(f"l1 even at w={w}", re_m, re, tol=1e-9)
    if lv["l1"]["answer"]["value"] != "real and even":
        fails.append("l1 choice value")

    # l4: integral of F over all frequencies, w = tan(u) substitution.
    # F(tan u) * sec^2 u = 2/(1+tan^2 u) * (1+tan^2 u) = 2, kept unsimplified.
    eps = 1e-4
    umax = PI / 2 - eps

    def g(u):
        w = math.tan(u)
        return ev(lv["l3"]["answer"]["expr"], w=w) / math.cos(u) ** 2

    core = simpson(g, -umax, umax, n=40000)
    W = math.tan(umax)
    tails = 2 * (PI / 2 - math.atan(W)) * 2  # two tails of 2/(1+w^2)
    close("l4 integral of F = 2pi", core + tails, lv["l4"]["answer"]["value"], tol=1e-3)

    if fails:
        print("FAIL calc-027:", fails)
        sys.exit(1)
    print("PASS calc-027: numerical transform and inversion integral confirm all levels")


if __name__ == "__main__":
    main()
