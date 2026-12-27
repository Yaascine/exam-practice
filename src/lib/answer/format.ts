const SI_STEPS: { prefix: string; factor: number }[] = [
  { prefix: 'G', factor: 1e9 },
  { prefix: 'M', factor: 1e6 },
  { prefix: 'k', factor: 1e3 },
  { prefix: '', factor: 1 },
  { prefix: 'm', factor: 1e-3 },
  { prefix: 'µ', factor: 1e-6 },
  { prefix: 'n', factor: 1e-9 },
  { prefix: 'p', factor: 1e-12 }
];

function trimNumber(x: number): string {
  if (!isFinite(x)) return String(x);
  const s = x.toPrecision(4);
  return String(parseFloat(s));
}

/** Format a base-unit value with a sensible SI prefix, e.g. 0.0005 A -> "0.5 mA". */
export function formatSI(value: number, unit?: string): string {
  const u = unit ? ` ${unit}` : '';
  if (value === 0) return `0${u}`;
  const a = Math.abs(value);
  for (const step of SI_STEPS) {
    if (a >= step.factor) {
      return `${trimNumber(value / step.factor)} ${step.prefix}${unit ?? ''}`.trim();
    }
  }
  return `${trimNumber(value / 1e-12)} p${unit ?? ''}`.trim();
}

/** Plain number display (no prefix scaling), for unitless answers. */
export function formatPlain(value: number): string {
  return trimNumber(value);
}