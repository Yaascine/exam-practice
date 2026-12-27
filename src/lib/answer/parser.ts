// Safe numeric-expression parser. No eval / new Function.
// Handles: decimals, scientific notation, fractions, + - * / ^, parentheses,
// constants (pi, e), functions (sqrt, exp, ln, log, abs, sin, cos, tan),
// implicit multiplication (2pi, 2sqrt(2), (2)(3)), and an optional typed
// SI prefix + unit suffix such as "0.5m", "0.5 mA", "500u", "2Meg".

export const PREFIX_MULT: Record<string, number> = {
  p: 1e-12,
  n: 1e-9,
  u: 1e-6,
  'µ': 1e-6,
  'μ': 1e-6,
  m: 1e-3,
  '': 1,
  k: 1e3,
  K: 1e3,
  M: 1e6,
  Meg: 1e6,
  meg: 1e6,
  MEG: 1e6,
  G: 1e9
};

// Prefixes ordered longest-first so "Meg" wins over "M".
const PREFIX_KEYS = ['Meg', 'meg', 'MEG', 'p', 'n', 'u', 'µ', 'μ', 'm', 'k', 'K', 'M', 'G'];

export const DROPDOWN_PREFIXES = ['p', 'n', 'µ', 'm', 'none', 'k', 'M', 'G'] as const;
export type DropdownPrefix = (typeof DROPDOWN_PREFIXES)[number];

export function dropdownMult(p: DropdownPrefix | string): number {
  if (p === 'none' || p === '') return 1;
  return PREFIX_MULT[p] ?? 1;
}

export interface ParseResult {
  ok: boolean;
  /** Final value in base units (expression x effective prefix). */
  value?: number;
  /** Value of the bare expression before any prefix. */
  exprValue?: number;
  /** Prefix typed inside the box, normalised, or null if none typed. */
  typedPrefix?: string | null;
  /** Unit typed inside the box, or null. */
  typedUnit?: string | null;
  /** Prefix actually applied (typed wins over dropdown). */
  effectivePrefix?: string;
  /** True when a typed prefix overrode a different dropdown selection. */
  overrodeDropdown?: boolean;
  error?: string;
}

const CONSTANTS: Record<string, number> = {
  pi: Math.PI,
  'π': Math.PI,
  e: Math.E,
  tau: 2 * Math.PI
};

const FUNCTIONS: Record<string, (x: number) => number> = {
  sqrt: Math.sqrt,
  abs: Math.abs,
  exp: Math.exp,
  ln: Math.log,
  log: Math.log10,
  log10: Math.log10,
  log2: Math.log2,
  sin: Math.sin,
  cos: Math.cos,
  tan: Math.tan,
  asin: Math.asin,
  acos: Math.acos,
  atan: Math.atan,
  sinh: Math.sinh,
  cosh: Math.cosh,
  tanh: Math.tanh,
  floor: Math.floor,
  ceil: Math.ceil,
  round: Math.round,
  sign: Math.sign
};

type Tok =
  | { t: 'num'; v: number }
  | { t: 'id'; v: string }
  | { t: 'op'; v: string };

function tokenize(src: string): Tok[] {
  const toks: Tok[] = [];
  let i = 0;
  const n = src.length;
  while (i < n) {
    const c = src[i];
    if (c === ' ' || c === '\t' || c === '\n' || c === '\r') {
      i++;
      continue;
    }
    if (c === '×' || c === '·') {
      toks.push({ t: 'op', v: '*' });
      i++;
      continue;
    }
    if (c === '÷') {
      toks.push({ t: 'op', v: '/' });
      i++;
      continue;
    }
    if (c === '−') {
      toks.push({ t: 'op', v: '-' });
      i++;
      continue;
    }
    if (/[0-9.]/.test(c)) {
      const m = /^(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?/.exec(src.slice(i));
      if (!m || m[0] === '.' || m[0] === '') throw new Error('Bad number');
      // "5e" / "5e-" is a broken exponent, not 5 x e. "2e^2" stays valid.
      if (!m[2] && /[eE]/.test(src[i + m[0].length] ?? '')) {
        const rest = src.slice(i + m[0].length + 1);
        if (rest === '' || /^[+-](?!\d)/.test(rest)) throw new Error('Bad number');
      }
      toks.push({ t: 'num', v: parseFloat(m[0]) });
      i += m[0].length;
      continue;
    }
    if (/[a-zA-ZπµμΩ]/.test(c)) {
      let j = i;
      while (j < n && /[a-zA-Z0-9πµμΩ]/.test(src[j])) j++;
      toks.push({ t: 'id', v: src.slice(i, j) });
      i = j;
      continue;
    }
    if ('+-*/^()'.includes(c)) {
      toks.push({ t: 'op', v: c });
      i++;
      continue;
    }
    throw new Error(`Unexpected character "${c}"`);
  }
  return toks;
}

class Parser {
  private pos = 0;
  constructor(private toks: Tok[], private vars: Record<string, number> = {}) {}

  private peek(): Tok | undefined {
    return this.toks[this.pos];
  }
  private next(): Tok | undefined {
    return this.toks[this.pos++];
  }

  parse(): number {
    if (this.toks.length === 0) throw new Error('Empty expression');
    const v = this.expr();
    if (this.pos !== this.toks.length) throw new Error('Unexpected trailing input');
    if (!isFinite(v)) throw new Error('Result is not a finite number');
    return v;
  }

  private expr(): number {
    let v = this.term();
    for (;;) {
      const p = this.peek();
      if (p && p.t === 'op' && (p.v === '+' || p.v === '-')) {
        this.next();
        const r = this.term();
        v = p.v === '+' ? v + r : v - r;
      } else break;
    }
    return v;
  }

  private term(): number {
    let v = this.unary();
    for (;;) {
      const p = this.peek();
      if (p && p.t === 'op' && (p.v === '*' || p.v === '/')) {
        this.next();
        const r = this.unary();
        if (p.v === '/') {
          if (r === 0) throw new Error('Division by zero');
          v = v / r;
        } else v = v * r;
      } else if (p && (p.t === 'id' || (p.t === 'op' && p.v === '('))) {
        // implicit multiplication: 2pi, 2(3), 2sqrt(2). Two adjacent plain
        // numbers ("1.2.3", "2 3") are malformed, not a product.
        const r = this.unary();
        v = v * r;
      } else break;
    }
    return v;
  }

  private unary(): number {
    const p = this.peek();
    if (p && p.t === 'op' && (p.v === '+' || p.v === '-')) {
      this.next();
      const v = this.unary();
      return p.v === '-' ? -v : v;
    }
    return this.power();
  }

  private power(): number {
    const base = this.atom();
    const p = this.peek();
    if (p && p.t === 'op' && p.v === '^') {
      this.next();
      const exp = this.unary(); // right-associative, allows 2^-3
      const v = Math.pow(base, exp);
      if (!isFinite(v)) throw new Error('Result is not a finite number');
      return v;
    }
    return base;
  }

  private atom(): number {
    const tok = this.next();
    if (!tok) throw new Error('Unexpected end of expression');
    if (tok.t === 'num') return tok.v;
    if (tok.t === 'id') {
      const name = tok.v;
      const nxt = this.peek();
      if (nxt && nxt.t === 'op' && nxt.v === '(') {
        const fn = FUNCTIONS[name];
        if (!fn) throw new Error(`Unknown function "${name}"`);
        this.next(); // consume '('
        const arg = this.expr();
        const close = this.next();
        if (!close || close.t !== 'op' || close.v !== ')') throw new Error('Missing ")"');
        const v = fn(arg);
        if (!isFinite(v)) throw new Error('Result is not a finite number');
        return v;
      }
      if (name in CONSTANTS) return CONSTANTS[name];
      if (name in this.vars) return this.vars[name];
      throw new Error(`Unknown symbol "${name}"`);
    }
    if (tok.t === 'op' && tok.v === '(') {
      const v = this.expr();
      const close = this.next();
      if (!close || close.t !== 'op' || close.v !== ')') throw new Error('Missing ")"');
      return v;
    }
    throw new Error(`Unexpected token "${tok.v}"`);
  }
}

export function evalExpression(src: string, vars: Record<string, number> = {}): number {
  return new Parser(tokenize(src), vars).parse();
}

/** Free variable names in an expression (ids that are not constants/functions). */
export function freeVariables(src: string): string[] {
  const toks = tokenize(src);
  const out = new Set<string>();
  for (let i = 0; i < toks.length; i++) {
    const t = toks[i];
    if (t.t !== 'id') continue;
    const nxt = toks[i + 1];
    const isCall = nxt && nxt.t === 'op' && nxt.v === '(';
    if (isCall || t.v in CONSTANTS || t.v in FUNCTIONS) continue;
    out.add(t.v);
  }
  return [...out].sort();
}

interface Suffix {
  prefix: string | null;
  unit: string | null;
  rest: string;
}

// Split a trailing prefix+unit suffix off the raw string. Only called when the
// whole-string expression parse fails, so "2pi" and "5e-4" are never touched.
function splitSuffix(raw: string): Suffix {
  const m = /^(.*?)([a-zA-ZπµμΩ]+)\s*$/.exec(raw);
  if (!m) return { prefix: null, unit: null, rest: raw };
  const head = m[1].trim();
  const letters = m[2];
  if (head === '') return { prefix: null, unit: null, rest: raw };

  // Whole letter run is a known prefix (e.g. "m", "M", "Meg", "u").
  if (PREFIX_MULT[letters] !== undefined) {
    return { prefix: letters, unit: null, rest: head };
  }
  // Longest prefix + remaining unit (e.g. "mA", "µA", "MegΩ", "kV").
  for (const pk of PREFIX_KEYS) {
    if (letters.startsWith(pk) && letters.length > pk.length) {
      const unit = letters.slice(pk.length);
      return { prefix: pk, unit, rest: head };
    }
  }
  // Otherwise treat the whole run as a unit with no prefix (e.g. "A", "Hz").
  return { prefix: null, unit: letters, rest: head };
}

function normalisePrefix(p: string | null): string | null {
  if (p === null) return null;
  if (p === 'μ') return 'µ';
  if (p === 'meg' || p === 'MEG') return 'Meg';
  if (p === 'K') return 'k';
  return p;
}

/**
 * Parse a student's raw answer text plus the dropdown prefix.
 * A prefix/unit typed in the box wins over the dropdown.
 */
export function parseAnswer(raw: string, dropdown: DropdownPrefix | string = 'none'): ParseResult {
  const text = raw.trim();
  if (text === '') return { ok: false, error: 'Empty answer' };

  const dd = dropdown === 'none' ? '' : dropdown;

  // 1) Try the whole string as a pure expression (covers 2pi, 5e-4, sqrt(2)).
  let wholeError = 'Could not read that as a number';
  try {
    const v = evalExpression(text);
    const mult = dropdownMult(dropdown);
    return {
      ok: true,
      value: v * mult,
      exprValue: v,
      typedPrefix: null,
      typedUnit: null,
      effectivePrefix: dd === '' ? 'none' : dd,
      overrodeDropdown: false
    };
  } catch (e) {
    wholeError = (e as Error).message;
  }

  // 2) Strip a typed prefix/unit suffix and parse the remainder.
  const { prefix, unit, rest } = splitSuffix(text);
  if (prefix === null && unit === null) {
    return { ok: false, error: wholeError };
  }
  let exprValue: number;
  try {
    exprValue = evalExpression(rest);
  } catch (e) {
    return { ok: false, error: (e as Error).message };
  }

  const normPrefix = normalisePrefix(prefix);
  const typedMult = prefix !== null ? PREFIX_MULT[prefix] : 1;
  const overrode = prefix !== null && dd !== '' && typedMult !== dropdownMult(dropdown);
  const effectiveMult = prefix !== null ? typedMult : dropdownMult(dropdown);

  return {
    ok: true,
    value: exprValue * effectiveMult,
    exprValue,
    typedPrefix: normPrefix,
    typedUnit: unit,
    effectivePrefix: normPrefix ?? (dd === '' ? 'none' : dd),
    overrodeDropdown: overrode
  };
}