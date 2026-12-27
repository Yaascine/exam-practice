import { describe, it, expect } from 'vitest';
import { checkAnswer, previewInput } from './checker';
import type { AnswerSpec } from '../types';

const dec = (value: number, unit?: string, extra?: object): AnswerSpec =>
  ({ type: 'decimal', value, unit, display: String(value), ...extra }) as AnswerSpec;

const inp = (text: string, prefix = 'none') => ({ main: { text, prefix } });

describe('decimal tolerance (3%)', () => {
  const spec = dec(4 / 3);
  it('accepts 4/3, 1.333, 1.33, 1.3', () => {
    for (const t of ['4/3', '1.333', '1.33', '1.3']) {
      expect(checkAnswer(spec, inp(t)).verdict).toBe('correct');
    }
  });
  it('rejects values outside 3%', () => {
    expect(checkAnswer(spec, inp('1.2')).verdict).toBe('wrong');
    expect(checkAnswer(spec, inp('1.5')).verdict).toBe('wrong');
  });
});

describe('sign and prefix mistake detection', () => {
  it('detects a sign error', () => {
    const r = checkAnswer(dec(-6), inp('6'));
    expect(r.verdict).toBe('wrong');
    expect(r.message).toMatch(/sign/i);
  });

  it('detects a wrong prefix (right number, wrong scale)', () => {
    const r = checkAnswer(dec(0.0005, 'A'), inp('0.5', 'none'));
    expect(r.verdict).toBe('wrong');
    expect(r.message).toMatch(/prefix/i);
  });

  it('accepts the right value typed with a prefix', () => {
    const r = checkAnswer(dec(0.0005, 'A'), inp('0.5m'));
    expect(r.verdict).toBe('correct');
  });

  it('rejects a wrong sign even within magnitude', () => {
    const r = checkAnswer(dec(5, 'V'), inp('-5'));
    expect(r.verdict).toBe('wrong');
  });
});

describe('custom mistake detectors', () => {
  it('flags the rejected MOSFET root with a helpful message', () => {
    const spec = dec(0.0005, 'A', {
      mistakes: [{ value: 0.001125, rel: 0.01, message: 'That root gives V_GS < V_t — reject it.' }]
    });
    const r = checkAnswer(spec, inp('1.125m'));
    expect(r.verdict).toBe('wrong');
    expect(r.message).toMatch(/reject/i);
  });
});

describe('zero / near-zero uses absolute tolerance', () => {
  const spec = dec(0, 'V', { abs: 0.01 });
  it('accepts small offsets', () => {
    expect(checkAnswer(spec, inp('0.005')).verdict).toBe('correct');
  });
  it('rejects larger offsets', () => {
    expect(checkAnswer(spec, inp('0.05')).verdict).toBe('wrong');
  });
});

describe('integer answers', () => {
  const spec: AnswerSpec = { type: 'integer', value: 7, display: '7' };
  it('ignores spaces and leading zeros', () => {
    expect(checkAnswer(spec, inp(' 007 ')).verdict).toBe('correct');
  });
  it('rejects wrong values and non-integers', () => {
    expect(checkAnswer(spec, inp('8')).verdict).toBe('wrong');
    expect(checkAnswer(spec, inp('7.5')).verdict).toBe('invalid');
  });
  it('enforces width when set', () => {
    const w: AnswerSpec = { type: 'integer', value: 101, display: '0101', width: 4 };
    expect(checkAnswer(w, inp('0101')).verdict).toBe('correct');
    expect(checkAnswer(w, inp('101')).verdict).toBe('wrong');
  });
});

describe('choice answers', () => {
  const spec: AnswerSpec = {
    type: 'choice',
    value: 'saturation',
    options: ['cutoff', 'triode', 'saturation'],
    display: 'saturation'
  };
  it('is case-insensitive', () => {
    expect(checkAnswer(spec, inp('Saturation')).verdict).toBe('correct');
  });
  it('rejects other options', () => {
    expect(checkAnswer(spec, inp('triode')).verdict).toBe('wrong');
  });
});

describe('multi-part answers', () => {
  const spec: AnswerSpec = {
    type: 'multi',
    display: '5 V, saturation',
    parts: [
      { key: 'vds', label: 'V_DS', type: 'decimal', value: 5, unit: 'V', display: '5 V' },
      {
        key: 'region',
        label: 'region',
        type: 'choice',
        value: 'saturation',
        options: ['cutoff', 'triode', 'saturation'],
        display: 'saturation'
      }
    ]
  };
  it('accepts when all parts are right', () => {
    const r = checkAnswer(spec, {
      vds: { text: '5', prefix: 'none' },
      region: { text: 'saturation', prefix: 'none' }
    });
    expect(r.verdict).toBe('correct');
  });
  it('names the wrong part', () => {
    const r = checkAnswer(spec, {
      vds: { text: '5', prefix: 'none' },
      region: { text: 'triode', prefix: 'none' }
    });
    expect(r.verdict).toBe('wrong');
    expect(r.message).toMatch(/region/);
    expect(r.parts?.region.verdict).toBe('wrong');
    expect(r.parts?.vds.verdict).toBe('correct');
  });
});

describe('empty and malformed input', () => {
  it('returns invalid, never correct', () => {
    expect(checkAnswer(dec(4, 'V'), inp('')).verdict).toBe('invalid');
    expect(checkAnswer(dec(4, 'V'), inp('abc')).verdict).toBe('invalid');
    expect(checkAnswer(dec(4, 'V'), inp('1..2')).verdict).toBe('invalid');
  });
});

describe('live preview', () => {
  it('shows Read as with SI scaling', () => {
    expect(previewInput(dec(0.0005, 'A'), { text: '0.5m', prefix: 'none' })).toContain('0.5 mA');
  });
  it('notes a typed prefix overriding the dropdown', () => {
    const s = previewInput(dec(0.0005, 'A'), { text: '0.5m', prefix: 'k' });
    expect(s).toMatch(/dropdown ignored/);
  });
});