// Data-driven schematic renderer. A problem supplies wires + parts + labels on
// a grid; this draws them with the shared symbol library. Lets any circuit
// topology get an accurate visual without a bespoke component.
import { Wire, Dot, Terminal, Ground, Nmos, Npn, CapV, CapH, SupplyArrow, Label } from './symbols';

interface Part {
  k: string;
  x?: number; y?: number;
  x1?: number; y1?: number; x2?: number; y2?: number;
  o?: 'v' | 'h';
  dir?: number;
  label?: string;
  value?: string;
}
interface Lab { x: number; y: number; t: string; a?: 'start' | 'middle' | 'end'; accent?: boolean; size?: number }
export interface GenericData {
  w?: number; h?: number;
  wires?: number[][][];
  parts?: Part[];
  labels?: Lab[];
}

function ResistorSeg({ x1, y1, x2, y2 }: { x1: number; y1: number; x2: number; y2: number }) {
  const vertical = x1 === x2;
  const len = vertical ? Math.abs(y2 - y1) : Math.abs(x2 - x1);
  const lead = Math.max(6, len * 0.2);
  const body = len - 2 * lead;
  const n = 6;
  const step = body / n;
  const amp = 6;
  let d = '';
  if (vertical) {
    const s = Math.sign(y2 - y1);
    const ya = y1 + s * lead;
    d = `M ${x1} ${y1} L ${x1} ${ya}`;
    for (let i = 0; i < n; i++) {
      const yy = ya + s * step * (i + 0.5);
      const xx = x1 + (i % 2 === 0 ? amp : -amp);
      d += ` L ${xx} ${yy}`;
    }
    d += ` L ${x1} ${y2 - s * lead} L ${x1} ${y2}`;
  } else {
    const s = Math.sign(x2 - x1);
    const xa = x1 + s * lead;
    d = `M ${x1} ${y1} L ${xa} ${y1}`;
    for (let i = 0; i < n; i++) {
      const xx = xa + s * step * (i + 0.5);
      const yy = y1 + (i % 2 === 0 ? amp : -amp);
      d += ` L ${xx} ${yy}`;
    }
    d += ` L ${x2 - s * lead} ${y1} L ${x2} ${y1}`;
  }
  return <path d={d} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" />;
}

function CurrentSource({ x, y, o = 'v', dir = 1 }: { x: number; y: number; o?: 'v' | 'h'; dir?: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5" fill="none">
      <circle cx={x} cy={y} r="14" />
      {o === 'v' ? (
        <g>
          <line x1={x} y1={y - 8 * dir} x2={x} y2={y + 8 * dir} />
          <path d={`M ${x - 3.5} ${y + 4 * dir} L ${x} ${y + 10 * dir} L ${x + 3.5} ${y + 4 * dir}`} fill="currentColor" stroke="none" />
        </g>
      ) : (
        <g>
          <line x1={x - 8 * dir} y1={y} x2={x + 8 * dir} y2={y} />
          <path d={`M ${x + 4 * dir} ${y - 3.5} L ${x + 10 * dir} ${y} L ${x + 4 * dir} ${y + 3.5}`} fill="currentColor" stroke="none" />
        </g>
      )}
    </g>
  );
}

function VSource({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5" fill="none">
      <circle cx={x} cy={y} r="14" />
      <line x1={x - 5} y1={y - 6} x2={x + 5} y2={y - 6} />
      <line x1={x} y1={y - 11} x2={x} y2={y - 1} />
      <line x1={x - 5} y1={y + 7} x2={x + 5} y2={y + 7} />
    </g>
  );
}

function OpAmp({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5" fill="none">
      <path d={`M ${x - 24} ${y - 28} L ${x - 24} ${y + 28} L ${x + 28} ${y} Z`} />
      <line x1={x - 24} y1={y - 14} x2={x - 34} y2={y - 14} />
      <line x1={x - 24} y1={y + 14} x2={x - 34} y2={y + 14} />
      <line x1={x + 28} y1={y} x2={x + 38} y2={y} />
      <text x={x - 18} y={y - 10} fontSize="12" fill="currentColor" stroke="none">−</text>
      <text x={x - 18} y={y + 20} fontSize="12" fill="currentColor" stroke="none">+</text>
    </g>
  );
}

function Pnp({ x, y }: { x: number; y: number }) {
  return (
    <g stroke="currentColor" strokeWidth="1.5" fill="none">
      <line x1={x} y1={y - 20} x2={x} y2={y + 20} />
      <line x1={x + 12} y1={y - 18} x2={x + 12} y2={y + 18} />
      <path d={`M ${x + 12} ${y - 8} L ${x + 40} ${y - 20} L ${x + 40} ${y - 24}`} />
      <path d={`M ${x + 12} ${y + 8} L ${x + 40} ${y + 20} L ${x + 40} ${y + 24}`} />
      <path d={`M ${x + 16} ${y - 10} l -6 -3 l 1 7 Z`} fill="currentColor" stroke="none" />
    </g>
  );
}

export function GenericCircuit({ data }: { data: GenericData }) {
  const w = data.w ?? 440, h = data.h ?? 320;
  return (
    <div className="circuit-wrap">
      <svg viewBox={`0 0 ${w} ${h}`} className="circuit-svg" role="img" aria-label="Circuit schematic">
        {(data.wires ?? []).map((seg, i) => {
          const d = seg.reduce((acc, pt, j) => acc + (j === 0 ? `M ${pt[0]} ${pt[1]}` : ` L ${pt[0]} ${pt[1]}`), '');
          return <Wire key={`w${i}`} d={d} />;
        })}
        {(data.parts ?? []).map((p, i) => {
          switch (p.k) {
            case 'res': return <ResistorSeg key={i} x1={p.x1!} y1={p.y1!} x2={p.x2!} y2={p.y2!} />;
            case 'cap': return p.o === 'h' ? <CapH key={i} x={p.x!} y={p.y!} /> : <CapV key={i} x={p.x!} y={p.y!} />;
            case 'nmos': return <Nmos key={i} x={p.x!} y={p.y!} />;
            case 'npn': return <Npn key={i} x={p.x!} y={p.y!} />;
            case 'pnp': return <Pnp key={i} x={p.x!} y={p.y!} />;
            case 'isrc': return <CurrentSource key={i} x={p.x!} y={p.y!} o={p.o} dir={p.dir} />;
            case 'vsrc': return <VSource key={i} x={p.x!} y={p.y!} />;
            case 'opamp': return <OpAmp key={i} x={p.x!} y={p.y!} />;
            case 'gnd': return <Ground key={i} x={p.x!} y={p.y!} />;
            case 'vdd': return <SupplyArrow key={i} x={p.x!} y={p.y!} />;
            case 'dot': return <Dot key={i} x={p.x!} y={p.y!} />;
            case 'term': return <Terminal key={i} x={p.x!} y={p.y!} />;
            default: return null;
          }
        })}
        {(data.labels ?? []).map((l, i) => (
          <Label key={`l${i}`} x={l.x} y={l.y} anchor={l.a ?? 'start'} accent={l.accent} size={l.size ?? 12}>
            {l.t}
          </Label>
        ))}
      </svg>
    </div>
  );
}