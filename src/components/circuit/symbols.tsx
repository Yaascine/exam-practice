// Reusable SVG circuit symbols. All schematics are drawn from these on a
// 10px grid: supply at top, ground at bottom, signal left to right.
// Stroke uses currentColor; solved annotations use the accent colour.
import type { ReactNode } from 'react';

export function Wire({ d }: { d: string }) {
  return <path d={d} fill="none" stroke="currentColor" strokeWidth="1.5" />;
}

export function Dot({ x, y }: { x: number; y: number }) {
  return <circle cx={x} cy={y} r="3" fill="currentColor" />;
}

export function Terminal({ x, y }: { x: number; y: number }) {
  return <circle cx={x} cy={y} r="3.5" fill="none" stroke="currentColor" strokeWidth="1.5" />;
}

/** Vertical resistor between y1 and y2 at x; body occupies the middle 60px. */
export function ResistorV({ x, y1, y2 }: { x: number; y1: number; y2: number }) {
  const mid = (y1 + y2) / 2;
  const top = mid - 30;
  const bot = mid + 30;
  const zig = `M ${x} ${top} l 6 5 l -12 10 l 12 10 l -12 10 l 12 10 l -6 5`;
  return (
    <g>
      <Wire d={`M ${x} ${y1} L ${x} ${top}`} />
      <path d={zig} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" />
      <Wire d={`M ${x} ${bot} L ${x} ${y2}`} />
    </g>
  );
}

export function Ground({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5">
      <line x1={x} y1={y} x2={x} y2={y + 8} />
      <line x1={x - 9} y1={y + 8} x2={x + 9} y2={y + 8} />
      <line x1={x - 5.5} y1={y + 13} x2={x + 5.5} y2={y + 13} />
      <line x1={x - 2} y1={y + 18} x2={x + 2} y2={y + 18} />
    </g>
  );
}

/** Supply arrow pointing up from the rail. */
export function SupplyArrow({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5" fill="none">
      <line x1={x} y1={y} x2={x} y2={y - 14} />
      <path d={`M ${x - 4} ${y - 9} L ${x} ${y - 16} L ${x + 4} ${y - 9}`} />
    </g>
  );
}

/** Vertical capacitor (two horizontal plates) centred at (x, y). */
export function CapV({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5">
      <line x1={x - 12} y1={y - 4} x2={x + 12} y2={y - 4} />
      <line x1={x - 12} y1={y + 4} x2={x + 12} y2={y + 4} />
    </g>
  );
}

/** Horizontal capacitor (two vertical plates) centred at (x, y). */
export function CapH({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5">
      <line x1={x - 4} y1={y - 12} x2={x - 4} y2={y + 12} />
      <line x1={x + 4} y1={y - 12} x2={x + 4} y2={y + 12} />
    </g>
  );
}

/**
 * NMOS at (x, y) = gate-plate centre. Gate plate at x, channel at x+12,
 * drain lead exits top-right at (x+40, y-24), source lead bottom-right
 * at (x+40, y+24). Arrow on the source points into the channel (NMOS).
 */
export function Nmos({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5" fill="none">
      <line x1={x} y1={y - 20} x2={x} y2={y + 20} />
      <line x1={x + 12} y1={y - 20} x2={x + 12} y2={y + 20} />
      <path d={`M ${x + 12} ${y - 14} L ${x + 40} ${y - 14} L ${x + 40} ${y - 24}`} />
      <path d={`M ${x + 12} ${y + 14} L ${x + 40} ${y + 14} L ${x + 40} ${y + 24}`} />
      <path d={`M ${x + 20} ${y + 14} l 8 -4.5 v 9 Z`} fill="currentColor" stroke="none" />
    </g>
  );
}

/**
 * NPN BJT at (x, y) = base-plate centre. Base plate at x, bar at x+12,
 * collector lead top-right (x+40, y-24), emitter lead bottom-right
 * (x+40, y+24) with the arrow pointing OUT (NPN).
 */
export function Npn({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5" fill="none">
      <line x1={x} y1={y - 20} x2={x} y2={y + 20} />
      <line x1={x + 12} y1={y - 18} x2={x + 12} y2={y + 18} />
      <path d={`M ${x + 12} ${y - 8} L ${x + 40} ${y - 20} L ${x + 40} ${y - 24}`} />
      <path d={`M ${x + 12} ${y + 8} L ${x + 40} ${y + 20} L ${x + 40} ${y + 24}`} />
      <path d={`M ${x + 30} ${y + 16} l 8 1 l -5 -7 Z`} fill="currentColor" stroke="none" />
    </g>
  );
}

/** Downward current arrow with label, drawn beside a branch. */
export function CurrentArrow({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="var(--accent)" strokeWidth="1.5" fill="var(--accent)">
      <line x1={x} y1={y} x2={x} y2={y + 16} />
      <path d={`M ${x - 3.5} ${y + 12} L ${x} ${y + 19} L ${x + 3.5} ${y + 12}`} stroke="none" />
    </g>
  );
}

export function Label({
  x,
  y,
  children,
  anchor = 'start',
  accent = false,
  size = 12
}: {
  x: number;
  y: number;
  children: ReactNode;
  anchor?: 'start' | 'middle' | 'end';
  accent?: boolean;
  size?: number;
}) {
  return (
    <text
      x={x}
      y={y}
      textAnchor={anchor}
      fontSize={size}
      fill={accent ? 'var(--accent)' : 'currentColor'}
      fontFamily="ui-sans-serif, system-ui, sans-serif"
    >
      {children}
    </text>
  );
}