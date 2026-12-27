import type { AnswerSpec, DecimalAnswer, PartAnswer } from '../types';
import { parseAnswer, type DropdownPrefix, type ParseResult } from './parser';
import { formatPlain } from './format';
import { checkBoolean, checkExpression, checkSequence, checkComplexity } from './advanced';

export interface CheckResult {
  verdict: 'correct' | 'wrong' | 'invalid';
  message?: string;
  /** For multi-part answers: verdict per part key. */
  parts?: Record<string, CheckResult>;
  /** Human-readable interpretation of the input, e.g. "0.5 mA". */
  readAs?: string;
}

export interface StudentInput {
  text: string;
  prefix: DropdownPrefix | string;
}

const DEFAULT_REL = 0.03;

function withinTolerance(got: number, expected: number, rel: number, abs?: number): boolean {
  const allowed = Math.max(abs ?? 0, rel * Math.abs(expected));
  return Math.abs(got - expected) <= allowed;
}

function readAsPreview(p: ParseResult, unit?: string): string | undefined {
  if (!p.ok || p.exprValue === undefined) return undefined;
  const prefix = p.effectivePrefix ?? 'none';
  const sym = prefix === 'none' ? '' : prefix === 'Meg' ? 'M' : prefix;
  const base = `${formatPlain(p.exprValue)} ${sym}${unit ?? ''}`.trim();
  if (p.overrodeDropdown) {
    return `${base} (typed prefix “${p.typedPrefix}” used, dropdown ignored)`;
  }
  return base;
}

function checkDecimal(spec: DecimalAnswer, input: StudentInput): CheckResult {
  const p = parseAnswer(input.text, input.prefix);
  if (!p.ok || p.value === undefined) {
    return { verdict: 'invalid', message: p.error ?? 'Could not read that answer' };
  }
  const readAs = readAsPreview(p, spec.unit);
  const got = p.value;
  const expected = spec.value;
  const rel = spec.rel ?? DEFAULT_REL;

  if (withinTolerance(got, expected, rel, spec.abs)) {
    return { verdict: 'correct', readAs };
  }

  // Custom, problem-specific mistake detectors first (e.g. the rejected root).
  if (spec.mistakes) {
    for (const m of spec.mistakes) {
      if (withinTolerance(got, m.value, m.rel ?? 0.01)) {
        return { verdict: 'wrong', message: m.message, readAs };
      }
    }
  }

  // Sign error.
  if (expected !== 0 && withinTolerance(got, -expected, rel, spec.abs)) {
    return { verdict: 'wrong', message: 'That looks like a sign error — check the polarity/direction.', readAs };
  }

  // Right number, wrong prefix: off by a power of 1000.
  if (expected !== 0) {
    const ratio = got / expected;
    if (ratio > 0) {
      const k = Math.round(Math.log10(ratio) / 3);
      if (k !== 0 && Math.abs(k) <= 4 && Math.abs(ratio / Math.pow(1000, k) - 1) <= 0.01) {
        return { verdict: 'wrong', message: 'Check your prefix — the number is right but the scale is off.', readAs };
      }
    }
  }

  // Wrong unit typed.
  if (p.typedUnit && spec.unit && p.typedUnit.toLowerCase() !== spec.unit.toLowerCase()) {
    return {
      verdict: 'wrong',
      message: `Check your unit — this level asks for ${spec.unit}.`,
      readAs
    };
  }

  return { verdict: 'wrong', message: 'Not quite — try again.', readAs };
}

function checkInteger(spec: AnswerSpec & { type: 'integer' }, input: StudentInput): CheckResult {
  const cleaned = input.text.replace(/\s+/g, '');
  if (!/^[+-]?\d+$/.test(cleaned)) {
    return { verdict: 'invalid', message: 'Enter a whole number' };
  }
  const got = parseInt(cleaned, 10);
  if (spec.width !== undefined) {
    const digits = cleaned.replace(/^[+-]/, '').length;
    if (digits !== spec.width) {
      return { verdict: 'wrong', message: `This answer needs exactly ${spec.width} digits.` };
    }
  }
  if (got === spec.value) return { verdict: 'correct' };
  return { verdict: 'wrong', message: 'Not quite — try again.' };
}

function checkChoice(spec: AnswerSpec & { type: 'choice' }, input: StudentInput): CheckResult {
  const got = input.text.trim().toLowerCase();
  if (got === '') return { verdict: 'invalid', message: 'Pick an option' };
  if (got === spec.value.trim().toLowerCase()) return { verdict: 'correct' };
  return { verdict: 'wrong', message: 'Not quite — try again.' };
}

function checkPart(part: PartAnswer, input: StudentInput): CheckResult {
  switch (part.type) {
    case 'decimal':
      return checkDecimal(part, input);
    case 'integer':
      return checkInteger(part, input);
    case 'choice':
      return checkChoice(part, input);
    case 'expression':
      return checkExpression(part, input);
  }
}

function checkParts(parts: PartAnswer[], inputs: Record<string, StudentInput>): CheckResult {
  const results: Record<string, CheckResult> = {};
  let allCorrect = true;
  let anyInvalid = false;
  for (const part of parts) {
    const input = inputs[part.key] ?? { text: '', prefix: 'none' };
    const r = checkPart(part, input);
    results[part.key] = r;
    if (r.verdict !== 'correct') allCorrect = false;
    if (r.verdict === 'invalid') anyInvalid = true;
  }
  if (allCorrect) return { verdict: 'correct', parts: results };
  const wrongLabels = parts.filter((pt) => results[pt.key].verdict !== 'correct').map((pt) => pt.label);
  return {
    verdict: anyInvalid ? 'invalid' : 'wrong',
    parts: results,
    message: `Check: ${wrongLabels.join(', ')}.`
  };
}

/** Check one level's answer. `inputs` is keyed by part key for multi/vector. */
export function checkAnswer(spec: AnswerSpec, inputs: Record<string, StudentInput>): CheckResult {
  if (spec.type === 'multi') return checkParts(spec.parts, inputs);
  if (spec.type === 'vector') return checkParts(spec.components, inputs);
  const input = inputs['main'] ?? { text: '', prefix: 'none' };
  switch (spec.type) {
    case 'boolean':
      return checkBoolean(spec, input);
    case 'expression':
      return checkExpression(spec, input);
    case 'sequence':
      return checkSequence(spec, input);
    case 'complexity':
      return checkComplexity(spec, input);
    default:
      return checkPart({ ...spec, key: 'main', label: '' } as PartAnswer, input);
  }
}

/** Live preview for the input box ("Read as ..."). */
export function previewInput(spec: AnswerSpec, input: StudentInput): string {
  if (spec.type === 'choice') return input.text ? `Selected: ${input.text}` : '';
  if (spec.type === 'integer') return input.text.trim() ? `Read as ${input.text.trim()}` : '';
  if (spec.type === 'boolean' || spec.type === 'expression' || spec.type === 'sequence' || spec.type === 'complexity') {
    return input.text.trim() ? `Read as ${input.text.trim()}` : '';
  }
  const p = parseAnswer(input.text, input.prefix);
  if (!p.ok) return input.text.trim() ? '…' : '';
  const unit = spec.type === 'decimal' ? spec.unit : undefined;
  return `Read as ${readAsPreview(p, unit) ?? ''}`;
}