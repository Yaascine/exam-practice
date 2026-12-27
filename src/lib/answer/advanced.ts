// Equivalence-based checkers: boolean expressions (full truth tables), maths
// expressions (value agreement at many sample points), sequences/traversals,
// and complexity classes. No eval.
import type { BooleanAnswer, ExpressionAnswer, SequenceAnswer, ComplexityAnswer } from '../types';
import type { CheckResult, StudentInput } from './checker';
import { evalExpression, freeVariables } from './parser';

/* ----------------------------- Boolean logic ----------------------------- */

type BNode =
  | { op: 'var'; name: string }
  | { op: 'const'; v: 0 | 1 }
  | { op: 'not'; a: BNode }
  | { op: 'and' | 'or' | 'xor'; a: BNode; b: BNode };

type BTok = { t: 'var'; v: string } | { t: 'num'; v: 0 | 1 } | { t: 'op'; v: string };

function bTokenize(src: string): BTok[] {
  const toks: BTok[] = [];
  let i = 0;
  while (i < src.length) {
    const c = src[i];
    if (/\s/.test(c)) { i++; continue; }
    if (c === '0' || c === '1') { toks.push({ t: 'num', v: c === '1' ? 1 : 0 }); i++; continue; }
    if (/[A-Za-z_]/.test(c)) {
      let j = i;
      while (j < src.length && /[A-Za-z0-9_]/.test(src[j])) j++;
      const word = src.slice(i, j);
      const up = word.toUpperCase();
      if (up === 'AND') toks.push({ t: 'op', v: '&' });
      else if (up === 'OR') toks.push({ t: 'op', v: '|' });
      else if (up === 'XOR') toks.push({ t: 'op', v: '^' });
      else if (up === 'NOT') toks.push({ t: 'op', v: '!' });
      else {
        // Variables are single letters, optionally with a digit subscript
        // (A0). Juxtaposed letters are implicit AND: "AB" -> A, B.
        for (let k = 0; k < word.length; k++) {
          let name = word[k];
          while (k + 1 < word.length && /[0-9_]/.test(word[k + 1])) name += word[++k];
          toks.push({ t: 'var', v: name });
        }
      }
      i = j;
      continue;
    }
    if (c === '*' || c === '&' || c === '·' || c === '∧') { toks.push({ t: 'op', v: '&' }); i++; continue; }
    if (c === '+' || c === '|' || c === '∨') { toks.push({ t: 'op', v: '|' }); i++; continue; }
    if (c === '^' || c === '⊕') { toks.push({ t: 'op', v: '^' }); i++; continue; }
    if (c === '!' || c === '~' || c === '¬') { toks.push({ t: 'op', v: '!' }); i++; continue; }
    if (c === "'" || c === '’') { toks.push({ t: 'op', v: "'" }); i++; continue; }
    if (c === '(' || c === ')') { toks.push({ t: 'op', v: c }); i++; continue; }
    throw new Error(`Unexpected character "${c}"`);
  }
  return toks;
}

class BParser {
  private pos = 0;
  constructor(private toks: BTok[]) {}
  private peek() { return this.toks[this.pos]; }
  private next() { return this.toks[this.pos++]; }
  parse(): BNode {
    if (!this.toks.length) throw new Error('Empty expression');
    const n = this.or();
    if (this.pos !== this.toks.length) throw new Error('Unexpected trailing input');
    return n;
  }
  private or(): BNode {
    let a = this.xor();
    for (;;) {
      const p = this.peek();
      if (p && p.t === 'op' && p.v === '|') { this.next(); a = { op: 'or', a, b: this.xor() }; }
      else break;
    }
    return a;
  }
  private xor(): BNode {
    let a = this.and();
    for (;;) {
      const p = this.peek();
      if (p && p.t === 'op' && p.v === '^') { this.next(); a = { op: 'xor', a, b: this.and() }; }
      else break;
    }
    return a;
  }
  private and(): BNode {
    let a = this.not();
    for (;;) {
      const p = this.peek();
      if (p && p.t === 'op' && p.v === '&') { this.next(); a = { op: 'and', a, b: this.not() }; }
      else if (p && (p.t === 'var' || p.t === 'num' || (p.t === 'op' && (p.v === '(' || p.v === '!')))) {
        a = { op: 'and', a, b: this.not() }; // implicit AND: AB, A(B+C)
      } else break;
    }
    return a;
  }
  private not(): BNode {
    const p = this.peek();
    if (p && p.t === 'op' && p.v === '!') { this.next(); return { op: 'not', a: this.not() }; }
    let a = this.atom();
    for (;;) {
      const q = this.peek();
      if (q && q.t === 'op' && q.v === "'") { this.next(); a = { op: 'not', a }; }
      else break;
    }
    return a;
  }
  private atom(): BNode {
    const t = this.next();
    if (!t) throw new Error('Unexpected end');
    if (t.t === 'var') return { op: 'var', name: t.v };
    if (t.t === 'num') return { op: 'const', v: t.v };
    if (t.t === 'op' && t.v === '(') {
      const n = this.or();
      const c = this.next();
      if (!c || c.t !== 'op' || c.v !== ')') throw new Error('Missing ")"');
      return n;
    }
    throw new Error('Unexpected token');
  }
}

function bVars(n: BNode, out: Set<string>) {
  if (n.op === 'var') out.add(n.name);
  else if (n.op === 'not') bVars(n.a, out);
  else if (n.op !== 'const') { bVars(n.a, out); bVars(n.b, out); }
}
function bEval(n: BNode, env: Record<string, 0 | 1>): 0 | 1 {
  switch (n.op) {
    case 'var': return env[n.name] ?? 0;
    case 'const': return n.v;
    case 'not': return bEval(n.a, env) ? 0 : 1;
    case 'and': return bEval(n.a, env) && bEval(n.b, env) ? 1 : 0;
    case 'or': return bEval(n.a, env) || bEval(n.b, env) ? 1 : 0;
    case 'xor': return bEval(n.a, env) !== bEval(n.b, env) ? 1 : 0;
  }
}
function bLiterals(n: BNode): number {
  if (n.op === 'var') return 1;
  if (n.op === 'const') return 0;
  if (n.op === 'not') return bLiterals(n.a);
  return bLiterals(n.a) + bLiterals(n.b);
}

export function checkBoolean(spec: BooleanAnswer, input: StudentInput): CheckResult {
  const text = input.text.trim();
  if (!text) return { verdict: 'invalid', message: 'Enter a boolean expression' };
  let expected: BNode, student: BNode;
  try { expected = new BParser(bTokenize(spec.expr)).parse(); }
  catch { return { verdict: 'invalid', message: 'Reference expression error' }; }
  try { student = new BParser(bTokenize(text)).parse(); }
  catch (e) { return { verdict: 'invalid', message: `Could not parse: ${(e as Error).message}` }; }

  const vars = new Set<string>();
  bVars(expected, vars); bVars(student, vars);
  const names = [...vars].sort();
  if (names.length > 8) return { verdict: 'invalid', message: 'Too many variables' };

  for (let mask = 0; mask < 1 << names.length; mask++) {
    const env: Record<string, 0 | 1> = {};
    names.forEach((nm, i) => { env[nm] = ((mask >> i) & 1) as 0 | 1; });
    if (bEval(expected, env) !== bEval(student, env)) {
      const assign = names.map((nm) => `${nm}=${env[nm]}`).join(', ');
      return { verdict: 'wrong', message: `Not equivalent — differs when ${assign}.`, readAs: text };
    }
  }
  if (spec.minimal && spec.literals !== undefined) {
    const got = bLiterals(student);
    if (got !== spec.literals) {
      return { verdict: 'wrong', message: `Equivalent, but not minimal — ${got} literals, expected ${spec.literals}.`, readAs: text };
    }
  }
  return { verdict: 'correct', readAs: text };
}

/* --------------------------- Maths expressions --------------------------- */

const SAMPLES = [0.37, 1.23, 2.11, -0.83, 0.91, 1.7, -1.31, 3.07, 0.53, -2.17, 1.09, 2.63, -0.41, 0.77, 4.19, -1.07];

export function checkExpression(spec: ExpressionAnswer, input: StudentInput): CheckResult {
  const text = input.text.trim();
  if (!text) return { verdict: 'invalid', message: 'Enter an expression' };
  const vars = spec.variables ?? freeVariables(spec.expr);
  const studentVars = freeVariables(text);
  const allVars = [...new Set([...vars, ...studentVars])].sort();
  const rel = spec.rel ?? 1e-6;

  const evalAt = (src: string, env: Record<string, number>): number | null => {
    try { const v = evalExpression(src, env); return isFinite(v) ? v : null; }
    catch { return null; }
  };

  let valid = 0;
  for (let i = 0; i < 64; i++) {
    const env: Record<string, number> = {};
    allVars.forEach((nm, k) => {
      const range = spec.domain?.[nm];
      const raw = SAMPLES[(i * 3 + k * 5) % SAMPLES.length];
      env[nm] = range ? range[0] + ((raw + 3) / 8) * (range[1] - range[0]) : raw;
    });
    const a = evalAt(spec.expr, env);
    const b = evalAt(text, env);
    if (a === null || b === null) continue;
    valid++;
    const allowed = Math.max(1e-9, rel * Math.abs(a));
    if (Math.abs(a - b) > allowed) {
      const point = allVars.map((nm) => `${nm}=${env[nm].toFixed(3)}`).join(', ');
      return { verdict: 'wrong', message: `Not equivalent — differs near ${point}.`, readAs: text };
    }
  }
  if (valid < 5) return { verdict: 'invalid', message: 'Could not evaluate that expression on enough points' };
  return { verdict: 'correct', readAs: text };
}

/* ------------------------------ Sequences ------------------------------- */

function seqTokens(text: string): string[] {
  return text
    .replace(/->|→|>/g, ',')
    .split(/[\s,;]+/)
    .map((s) => s.trim())
    .filter(Boolean);
}

export function checkSequence(spec: SequenceAnswer, input: StudentInput): CheckResult {
  const text = input.text.trim();
  if (!text) return { verdict: 'invalid', message: 'Enter the sequence' };
  let got = seqTokens(text);
  const norm = (arr: string[]) => (spec.caseSensitive ? arr : arr.map((s) => s.toLowerCase()));
  got = norm(got);
  const targets = [spec.values, ...(spec.alternatives ?? [])].map(norm);
  const ok = targets.some((t) => t.length === got.length && t.every((v, i) => v === got[i]));
  if (ok) return { verdict: 'correct', readAs: got.join(', ') };
  return { verdict: 'wrong', message: 'Not the right order — check the sequence.', readAs: got.join(', ') };
}

/* ------------------------------ Complexity ------------------------------ */

function canonComplexity(s: string): string {
  let t = s.trim().toLowerCase();
  t = t.replace(/^(o|theta|θ|ω|omega)\s*\(?/, '').replace(/\)$/, '');
  t = t.replace(/\s+/g, '');
  t = t.replace(/²/g, '^2').replace(/³/g, '^3');
  t = t.replace(/lg|log2|log10|log|ln/g, 'log');
  t = t.replace(/\*/g, '');
  t = t.replace(/\^1(?![0-9])/g, '');
  t = t.replace(/n\^2/g, 'n^2');
  // collapse repeated identical factors: nn -> n^2, nnn -> n^3
  t = t.replace(/n{2,}/g, (m) => `n^${m.length}`);
  return t;
}

export function checkComplexity(spec: ComplexityAnswer, input: StudentInput): CheckResult {
  const text = input.text.trim();
  if (!text) return { verdict: 'invalid', message: 'Enter a complexity, e.g. O(n log n)' };
  if (canonComplexity(text) === canonComplexity(spec.value)) return { verdict: 'correct', readAs: text };
  return { verdict: 'wrong', message: 'Not the right growth class.', readAs: text };
}