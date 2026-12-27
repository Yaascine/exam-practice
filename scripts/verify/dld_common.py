#!/usr/bin/env python3
"""Shared helpers for the independent DLD verifiers (dld_NNN.py).

Provides: JSON loading, a boolean-expression truth-table evaluator (same
grammar as the app checker), a Quine-McCluskey + exhaustive-cover SOP
minimiser, and small state-simulation utilities. Each dld_NNN.py re-derives
its answers from the problem definition and compares against the stored JSON.
Running this file directly performs a short self-test.
"""
import itertools
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "src/data/subjects/digital-logic.json"


def load(pid):
    return next(p for p in json.loads(DATA.read_text())["problems"] if p["id"] == pid)


def levels(prob):
    return {x["id"]: x for x in prob["levels"]}


class Checker:
    def __init__(self, pid):
        self.pid = pid
        self.fails = []

    def check(self, name, got, exp):
        ok = got == exp
        print(f"  {'PASS' if ok else 'FAIL'} {name}: {got} (stored {exp})")
        if not ok:
            self.fails.append(name)

    def ok(self, name, cond):
        print(f"  {'PASS' if cond else 'FAIL'} {name}")
        if not cond:
            self.fails.append(name)

    def finish(self):
        if self.fails:
            print(f"FAIL {self.pid}: {self.fails}")
            raise SystemExit(1)
        print(f"PASS {self.pid}")


# ---------------- boolean expression evaluator ----------------
def _tokenize(src):
    toks = []
    i = 0
    while i < len(src):
        c = src[i]
        if c.isspace():
            i += 1; continue
        if c in "01":
            toks.append(("num", int(c))); i += 1; continue
        if c.isalpha() or c == "_":
            j = i
            while j < len(src) and (src[j].isalnum() or src[j] == "_"):
                j += 1
            word = src[i:j]
            up = word.upper()
            if up == "AND": toks.append(("op", "&"))
            elif up == "OR": toks.append(("op", "|"))
            elif up == "XOR": toks.append(("op", "^"))
            elif up == "NOT": toks.append(("op", "!"))
            else:
                k = 0
                while k < len(word):
                    name = word[k]
                    while k + 1 < len(word) and (word[k + 1].isdigit() or word[k + 1] == "_"):
                        k += 1; name += word[k]
                    toks.append(("var", name)); k += 1
            i = j; continue
        if c in "*&·∧": toks.append(("op", "&"))
        elif c in "+|∨": toks.append(("op", "|"))
        elif c in "^⊕": toks.append(("op", "^"))
        elif c in "!~¬": toks.append(("op", "!"))
        elif c in "'’": toks.append(("op", "'"))
        elif c in "()": toks.append(("op", c))
        else:
            raise ValueError(f"bad char {c}")
        i += 1
    return toks


class _BParser:
    def __init__(self, toks):
        self.t = toks; self.p = 0

    def peek(self):
        return self.t[self.p] if self.p < len(self.t) else None

    def next(self):
        x = self.t[self.p]; self.p += 1; return x

    def parse(self):
        n = self.or_()
        if self.p != len(self.t):
            raise ValueError("trailing input")
        return n

    def or_(self):
        a = self.xor_()
        while self.peek() == ("op", "|"):
            self.next(); a = ("or", a, self.xor_())
        return a

    def xor_(self):
        a = self.and_()
        while self.peek() == ("op", "^"):
            self.next(); a = ("xor", a, self.and_())
        return a

    def and_(self):
        a = self.not_()
        while True:
            p = self.peek()
            if p == ("op", "&"):
                self.next(); a = ("and", a, self.not_())
            elif p and (p[0] in ("var", "num") or (p[0] == "op" and p[1] in ("(", "!"))):
                a = ("and", a, self.not_())
            else:
                break
        return a

    def not_(self):
        if self.peek() == ("op", "!"):
            self.next(); return ("not", self.not_())
        a = self.atom()
        while self.peek() == ("op", "'"):
            self.next(); a = ("not", a)
        return a

    def atom(self):
        t = self.next()
        if t[0] == "var": return ("var", t[1])
        if t[0] == "num": return ("const", t[1])
        if t == ("op", "("):
            n = self.or_()
            if self.next() != ("op", ")"):
                raise ValueError("missing )")
            return n
        raise ValueError("unexpected token")


def bparse(src):
    return _BParser(_tokenize(src)).parse()


def beval(n, env):
    op = n[0]
    if op == "var": return env.get(n[1], 0)
    if op == "const": return n[1]
    if op == "not": return 1 - beval(n[1], env)
    a = beval(n[1], env); b = beval(n[2], env)
    if op == "and": return a & b
    if op == "or": return a | b
    if op == "xor": return a ^ b
    raise ValueError(op)


def bvars(n, out=None):
    if out is None: out = set()
    if n[0] == "var": out.add(n[1])
    elif n[0] == "not": bvars(n[1], out)
    elif n[0] not in ("const",): bvars(n[1], out); bvars(n[2], out)
    return out


def bliterals(n):
    if n[0] == "var": return 1
    if n[0] == "const": return 0
    if n[0] == "not": return bliterals(n[1])
    return bliterals(n[1]) + bliterals(n[2])


def bits(m, n):
    return tuple((m >> (n - 1 - i)) & 1 for i in range(n))


def check_boolean(ck, name, stored_answer, ref_func, varnames):
    """ref_func(*bits) is the independently-derived truth value. Compare the
    stored expression on every assignment of varnames (and any extra vars)."""
    expr = stored_answer["expr"]
    node = bparse(expr)
    allvars = sorted(bvars(node) | set(varnames))
    good = True
    for mask in range(1 << len(allvars)):
        env = {v: (mask >> i) & 1 for i, v in enumerate(allvars)}
        args = tuple(env[v] for v in varnames)
        if beval(node, env) != ref_func(*args):
            good = False
            break
    ck.ok(f"{name} expr truth-table matches reference", good)
    if stored_answer.get("minimal") and stored_answer.get("literals") is not None:
        ck.check(f"{name} literal count", bliterals(node), stored_answer["literals"])


def check_int(ck, name, got, ans):
    ck.check(name, got, ans["value"])
    if ans.get("width") is not None:
        ck.check(f"{name} width", len(str(ans["display"]).lstrip("+-")), ans["width"])


def check_seq(ck, name, got, ans):
    targets = [ans["values"]] + ans.get("alternatives", [])
    ck.ok(f"{name} sequence", any(list(got) == list(t) for t in targets))


def check_choice(ck, name, got, ans):
    ck.check(name, got, ans["value"])


# ---------------- SOP minimisation (QM + exhaustive min-literal cover) ----------------
def _combine(a, b):
    diff = [i for i in range(len(a)) if a[i] != b[i]]
    if len(diff) == 1:
        c = list(a); c[diff[0]] = -1; return tuple(c)
    return None


def _covers(imp, m, n):
    b = bits(m, n)
    return all(imp[i] == -1 or imp[i] == b[i] for i in range(n))


def _primes(on, dc, n):
    terms = {bits(m, n): {m} for m in on + dc}
    primes = set()
    while True:
        used = set(); new = {}
        items = list(terms.items())
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                c = _combine(items[i][0], items[j][0])
                if c is not None:
                    used.add(items[i][0]); used.add(items[j][0])
                    cov = items[i][1] | items[j][1]
                    new[c] = new.get(c, set()) | cov
        for t, cov in terms.items():
            if t not in used:
                primes.add((t, frozenset(cov & set(on))))
        if not new:
            break
        terms = new
    return [(t, c) for (t, c) in primes if c]


def min_sop_literals(on, dc, n):
    """Return the minimum number of literals in any SOP cover of `on` with
    don't-cares `dc` (n variables). Exhaustive over prime implicants."""
    on = sorted(set(on)); dc = sorted(set(dc))
    if not on:
        return 0
    best = {}
    for t, c in _primes(on, dc, n):
        nl = sum(1 for v in t if v != -1)
        if c not in best or nl < best[c][0]:
            best[c] = (nl, t)
    covs = [(nl, t, frozenset(m for m in on if _covers(t, m, n))) for nl, t in best.values()]
    onset = set(on)
    bestsol = [None]

    def search(idx, covered, lits):
        if bestsol[0] is not None and lits >= bestsol[0]:
            return
        if covered == onset:
            bestsol[0] = lits; return
        if idx >= len(covs):
            return
        nl, t, cv = covs[idx]
        search(idx + 1, covered | cv, lits + nl)
        search(idx + 1, covered, lits)

    search(0, frozenset(), 0)
    return bestsol[0]


def on_set(func, n):
    return [m for m in range(1 << n) if func(*bits(m, n))]


# ---------------- state simulation ----------------
def jk(q, j, k):
    return int((j and not q) or (not k and q))


def sim(nff, input_fns, xseq, start=0, outfn=None):
    """input_fns: list of f(state_bits, x)->next bit (MSB first). Returns list
    of (state_before, x, state_after, output)."""
    st = start; tr = []
    for x in xseq:
        sb = bits(st, nff)
        nb = tuple(f(sb, x) for f in input_fns)
        ns = sum(nb[i] << (nff - 1 - i) for i in range(nff))
        o = outfn(sb, x) if outfn else None
        tr.append((st, x, ns, o)); st = ns
    return tr


def fmt(st, n):
    return format(st, "0%db" % n)


if __name__ == "__main__":
    # self-test so verify.mjs can run this file harmlessly
    assert beval(bparse("AB+AC"), {"A": 1, "B": 0, "C": 1}) == 1
    assert beval(bparse("A^B"), {"A": 1, "B": 1}) == 0
    assert beval(bparse("A1B0'"), {"A1": 1, "B0": 0}) == 1
    assert bliterals(bparse("BD+B'D'")) == 4
    assert min_sop_literals([3, 5, 6, 7], [], 3) == 6
    assert jk(0, 1, 1) == 1 and jk(1, 0, 1) == 0
    print("PASS dld_common (helper self-test)")
