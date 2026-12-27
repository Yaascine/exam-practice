import { describe, it, expect } from 'vitest';
import { checkAnswer } from './checker';
import type { AnswerSpec } from '../types';

const inp = (text: string) => ({ main: { text, prefix: 'none' } });

describe('boolean equivalence (truth tables)', () => {
  const spec: AnswerSpec = { type: 'boolean', expr: "A'B + AB'", display: "A'B + AB' (XOR)" };
  it('accepts XOR forms', () => {
    for (const t of ['A^B', 'A XOR B', 'A⊕B']) {
      expect(checkAnswer(spec, inp(t)).verdict).toBe('correct');
    }
  });
  it('accepts a different but equivalent SOP', () => {
    expect(checkAnswer(spec, inp("(A+B)(A'+B')")).verdict).toBe('correct');
  });
  it('rejects a non-equivalent expression with a counterexample', () => {
    const r = checkAnswer(spec, inp('A+B'));
    expect(r.verdict).toBe('wrong');
    expect(r.message).toMatch(/differs when/);
  });
  it('handles postfix prime and implicit AND', () => {
    const s2: AnswerSpec = { type: 'boolean', expr: "(A+B)'", display: "(A+B)'" };
    expect(checkAnswer(s2, inp("A'B'")).verdict).toBe('correct');
  });
  it('checks literal count when minimal is asked', () => {
    const s3: AnswerSpec = { type: 'boolean', expr: 'AB+AC', display: 'AB+AC', minimal: true, literals: 4 };
    expect(checkAnswer(s3, inp('AB+AC')).verdict).toBe('correct'); // 4 literals
    expect(checkAnswer(s3, inp('AB+AC+AB')).verdict).toBe('wrong'); // equivalent but 6 literals
  });
  it('rejects empty and malformed', () => {
    expect(checkAnswer(spec, inp('')).verdict).toBe('invalid');
    expect(checkAnswer(spec, inp('A +')).verdict).toBe('invalid');
  });
});

describe('maths expression equivalence (sample points)', () => {
  const spec: AnswerSpec = { type: 'expression', expr: '(x+y)^2', display: 'x^2+2xy+y^2' };
  it('accepts expanded form', () => {
    expect(checkAnswer(spec, inp('x^2 + 2x*y + y^2')).verdict).toBe('correct');
  });
  it('rejects a wrong expansion', () => {
    expect(checkAnswer(spec, inp('x^2 + y^2')).verdict).toBe('wrong');
  });
  it('handles derivatives like 2x', () => {
    const d: AnswerSpec = { type: 'expression', expr: '2x', display: '2x' };
    expect(checkAnswer(d, inp('x+x')).verdict).toBe('correct');
  });
});

describe('sequence / traversal', () => {
  const spec: AnswerSpec = {
    type: 'sequence',
    values: ['A', 'B', 'D', 'C'],
    alternatives: [['A', 'B', 'C', 'D']],
    display: 'A B D C'
  };
  it('accepts flexible separators', () => {
    for (const t of ['A,B,D,C', 'A B D C', 'A->B->D->C', 'A → B → D → C']) {
      expect(checkAnswer(spec, inp(t)).verdict).toBe('correct');
    }
  });
  it('accepts a valid tie alternative', () => {
    expect(checkAnswer(spec, inp('A B C D')).verdict).toBe('correct');
  });
  it('rejects wrong order', () => {
    expect(checkAnswer(spec, inp('A C B D')).verdict).toBe('wrong');
  });
});

describe('complexity equivalence', () => {
  const spec: AnswerSpec = { type: 'complexity', value: 'O(n log n)', display: 'O(n log n)' };
  it('accepts equivalent notations', () => {
    for (const t of ['O(n lg n)', 'O(n log2 n)', 'O(n*log n)', 'Θ(n log n)', 'O(n ln n)']) {
      expect(checkAnswer(spec, inp(t)).verdict).toBe('correct');
    }
  });
  it('accepts n^2 forms', () => {
    const s2: AnswerSpec = { type: 'complexity', value: 'O(n^2)', display: 'O(n^2)' };
    for (const t of ['O(n²)', 'O(n*n)', 'O(n^2)']) {
      expect(checkAnswer(s2, inp(t)).verdict).toBe('correct');
    }
  });
  it('rejects a different class', () => {
    expect(checkAnswer(spec, inp('O(n)')).verdict).toBe('wrong');
    expect(checkAnswer(spec, inp('O(n^2)')).verdict).toBe('wrong');
  });
});

describe('vector per-component', () => {
  const spec: AnswerSpec = {
    type: 'vector',
    display: '(2, 3)',
    components: [
      { key: 'x', label: 'x-component', type: 'decimal', value: 2, display: '2' },
      { key: 'y', label: 'y-component', type: 'decimal', value: 3, display: '3' }
    ]
  };
  it('accepts correct components', () => {
    const r = checkAnswer(spec, { x: { text: '2', prefix: 'none' }, y: { text: '3', prefix: 'none' } });
    expect(r.verdict).toBe('correct');
  });
  it('names the wrong component', () => {
    const r = checkAnswer(spec, { x: { text: '2', prefix: 'none' }, y: { text: '9', prefix: 'none' } });
    expect(r.verdict).toBe('wrong');
    expect(r.message).toMatch(/y-component/);
  });
});