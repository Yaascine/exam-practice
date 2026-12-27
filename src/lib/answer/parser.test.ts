import { describe, it, expect } from 'vitest';
import { evalExpression, parseAnswer } from './parser';

describe('evalExpression', () => {
  it('parses plain decimals', () => {
    expect(evalExpression('0.5')).toBeCloseTo(0.5);
    expect(evalExpression('12')).toBe(12);
    expect(evalExpression('.25')).toBeCloseTo(0.25);
  });

  it('parses scientific notation', () => {
    expect(evalExpression('5e-4')).toBeCloseTo(0.0005);
    expect(evalExpression('1.5e3')).toBeCloseTo(1500);
    expect(evalExpression('2E+2')).toBeCloseTo(200);
  });

  it('parses fractions', () => {
    expect(evalExpression('4/3')).toBeCloseTo(1.3333333);
    expect(evalExpression('1/2')).toBeCloseTo(0.5);
  });

  it('parses constants and functions', () => {
    expect(evalExpression('pi')).toBeCloseTo(Math.PI);
    expect(evalExpression('2pi')).toBeCloseTo(2 * Math.PI);
    expect(evalExpression('sqrt(2)')).toBeCloseTo(Math.SQRT2);
    expect(evalExpression('2sqrt(2)')).toBeCloseTo(2 * Math.SQRT2);
    expect(evalExpression('e^2')).toBeCloseTo(Math.E * Math.E);
    expect(evalExpression('exp(1)')).toBeCloseTo(Math.E);
  });

  it('handles operator precedence and parentheses', () => {
    expect(evalExpression('2+3*4')).toBe(14);
    expect(evalExpression('(2+3)*4')).toBe(20);
    expect(evalExpression('2^3^2')).toBe(512); // right-assoc
    expect(evalExpression('-2^2')).toBe(-4); // unary binds looser than ^
    expect(evalExpression('2^-2')).toBeCloseTo(0.25);
  });

  it('handles implicit multiplication', () => {
    expect(evalExpression('(2)(3)')).toBe(6);
    expect(evalExpression('2(3+1)')).toBe(8);
  });

  it('rejects malformed input', () => {
    expect(() => evalExpression('')).toThrow();
    expect(() => evalExpression('abc')).toThrow();
    expect(() => evalExpression('1..2')).toThrow();
    expect(() => evalExpression('5e')).toThrow();
    expect(() => evalExpression('((3)')).toThrow();
    expect(() => evalExpression('1/0')).toThrow();
    expect(() => evalExpression('2 3')).toThrow();
    expect(() => evalExpression('1.2.3')).toThrow();
    expect(() => evalExpression('2+')).toThrow();
    expect(() => evalExpression('sqrt(2')).toThrow();
  });
});

describe('parseAnswer with dropdown prefix', () => {
  it('applies the dropdown prefix', () => {
    const r = parseAnswer('0.5', 'm');
    expect(r.ok).toBe(true);
    expect(r.value).toBeCloseTo(0.0005);
  });

  it('none means base units', () => {
    const r = parseAnswer('500', 'none');
    expect(r.value).toBeCloseTo(500);
  });

  it('distinguishes m and M', () => {
    expect(parseAnswer('1', 'm').value).toBeCloseTo(1e-3);
    expect(parseAnswer('1', 'M').value).toBeCloseTo(1e6);
  });
});

describe('parseAnswer with typed prefix/unit', () => {
  it('reads 0.5m as milli', () => {
    const r = parseAnswer('0.5m', 'none');
    expect(r.ok).toBe(true);
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.typedPrefix).toBe('m');
  });

  it('reads 0.5 mA with a space', () => {
    const r = parseAnswer('0.5 mA', 'none');
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.typedPrefix).toBe('m');
    expect(r.typedUnit).toBe('A');
  });

  it('reads 500u as micro', () => {
    const r = parseAnswer('500u', 'none');
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.typedPrefix).toBe('u');
  });

  it('reads 500 µA', () => {
    const r = parseAnswer('500 µA', 'none');
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.typedPrefix).toBe('µ');
    expect(r.typedUnit).toBe('A');
  });

  it('reads Meg as mega', () => {
    const r = parseAnswer('2Meg', 'none');
    expect(r.value).toBeCloseTo(2e6);
    expect(r.typedPrefix).toBe('Meg');
  });

  it('reads k and G', () => {
    expect(parseAnswer('6k', 'none').value).toBeCloseTo(6000);
    expect(parseAnswer('1G', 'none').value).toBeCloseTo(1e9);
  });

  it('does not confuse scientific notation with a prefix', () => {
    const r = parseAnswer('5e-4', 'none');
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.typedPrefix).toBeNull();
  });

  it('does not treat 2pi as pico', () => {
    const r = parseAnswer('2pi', 'none');
    expect(r.value).toBeCloseTo(2 * Math.PI);
    expect(r.typedPrefix).toBeNull();
  });

  it('typed prefix overrides the dropdown', () => {
    const r = parseAnswer('0.5m', 'k');
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.overrodeDropdown).toBe(true);
    expect(r.typedPrefix).toBe('m');
  });

  it('typed prefix same as dropdown is not an override', () => {
    const r = parseAnswer('0.5m', 'm');
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.overrodeDropdown).toBe(false);
  });

  it('unit-only suffix uses the dropdown prefix', () => {
    const r = parseAnswer('0.5 A', 'm');
    expect(r.value).toBeCloseTo(0.0005);
    expect(r.typedUnit).toBe('A');
    expect(r.typedPrefix).toBeNull();
  });

  it('rejects empty and malformed', () => {
    expect(parseAnswer('', 'none').ok).toBe(false);
    expect(parseAnswer('   ', 'none').ok).toBe(false);
    expect(parseAnswer('abc', 'none').ok).toBe(false);
    expect(parseAnswer('m', 'none').ok).toBe(false);
    expect(parseAnswer('1/0', 'none').ok).toBe(false);
  });
});