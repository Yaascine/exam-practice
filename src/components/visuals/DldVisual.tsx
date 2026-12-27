import { Fragment, useMemo, useState } from 'react';
import type { Visual } from '../../lib/types';

type Dld = Extract<Visual, { type: 'dld' }>;

function TruthTable({ v, solved }: { v: Dld; solved: Set<string> }) {
  const vars = (v.vars as string[]) ?? [];
  const rows = (v.rows as number[][]) ?? [];
  const outputs = (v.outputs as { name: string; values: number[] }[]) ?? [];
  const reveal = v.revealLevel as string | undefined;
  const show = !reveal || solved.has(reveal);
  return (
    <div className="visual-card">
      <table className="tt">
        <thead>
          <tr>
            {vars.map((x) => <th key={x}>{x}</th>)}
            {outputs.map((o) => <th key={o.name} className="tt-out">{o.name}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((b, j) => <td key={j}>{b}</td>)}
              {outputs.map((o) => (
                <td key={o.name} className="tt-out">{show ? o.values[i] : '?'}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {!show && <p className="visual-note">Output column hidden until you solve the level.</p>}
    </div>
  );
}

const GRAY2 = [0, 1, 3, 2];

function KMap({ v, solved }: { v: Dld; solved: Set<string> }) {
  const n = (v.vars as number) ?? 2;
  const minterms = new Set((v.minterms as number[]) ?? []);
  const dc = new Set((v.dontcares as number[]) ?? []);
  const groups = (v.groups as number[][]) ?? [];
  const reveal = v.revealLevel as string | undefined;
  const showGroups = !reveal || solved.has(reveal);
  const [picked, setPicked] = useState<Set<number>>(new Set());

  const { rowLabels, colLabels, cellIndex } = useMemo(() => {
    if (n === 2) return { rowLabels: ['0', '1'], colLabels: ['0', '1'], cellIndex: (r: number, c: number) => r * 2 + c };
    if (n === 3) return { rowLabels: ['0', '1'], colLabels: ['00', '01', '11', '10'], cellIndex: (r: number, c: number) => r * 4 + GRAY2[c] };
    return { rowLabels: ['00', '01', '11', '10'], colLabels: ['00', '01', '11', '10'], cellIndex: (r: number, c: number) => GRAY2[r] * 4 + GRAY2[c] };
  }, [n]);

  const groupOf = (m: number) => (showGroups ? groups.findIndex((g) => g.includes(m)) : -1);
  const colors = ['var(--accent)', 'var(--good)', 'var(--warn)', '#ec4899'];

  return (
    <div className="visual-card">
      <div className="kmap" style={{ gridTemplateColumns: `auto repeat(${colLabels.length}, 2.4rem)` }}>
        <div className="kmap-corner" />
        {colLabels.map((c) => <div key={c} className="kmap-label">{c}</div>)}
        {rowLabels.map((rl, r) => (
          <Fragment key={rl}>
            <div className="kmap-label">{rl}</div>
            {colLabels.map((_, c) => {
              const m = cellIndex(r, c);
              const g = groupOf(m);
              const val = minterms.has(m) ? '1' : dc.has(m) ? 'd' : '0';
              return (
                <button
                  key={`${r}-${c}`}
                  type="button"
                  className={`kmap-cell ${picked.has(m) ? 'picked' : ''}`}
                  style={g >= 0 ? { boxShadow: `inset 0 0 0 2px ${colors[g % colors.length]}` } : undefined}
                  onClick={() => setPicked((p) => { const q = new Set(p); q.has(m) ? q.delete(m) : q.add(m); return q; })}
                  title={`minterm ${m}`}
                >
                  {val}
                </button>
              );
            })}
          </Fragment>
        ))}
      </div>
      <p className="visual-note">Click cells to practise grouping{showGroups ? '; coloured rings show the minimal groups.' : '.'}</p>
    </div>
  );
}

interface StateNode { id: string; label?: string; x: number; y: number }
interface Transition { from: string; to: string; label: string }

function StateDiagram({ v }: { v: Dld }) {
  const states = (v.states as StateNode[]) ?? [];
  const transitions = (v.transitions as Transition[]) ?? [];
  const seq = (v.inputSequence as string[]) ?? [];
  const start = (v.start as string) ?? states[0]?.id;
  const [step, setStep] = useState(0);
  const [current, setCurrent] = useState(start);
  const [trace, setTrace] = useState<string[]>([start]);

  const pos = Object.fromEntries(states.map((s) => [s.id, s]));
  const stepClock = () => {
    if (step >= seq.length) return;
    const input = seq[step];
    const t = transitions.find((tr) => tr.from === current && tr.label.split('/')[0] === input);
    const next = t ? t.to : current;
    setCurrent(next);
    setTrace((tr) => [...tr, next]);
    setStep((s) => s + 1);
  };
  const reset = () => { setStep(0); setCurrent(start); setTrace([start]); };

  return (
    <div className="visual-card">
      <svg viewBox="0 0 440 240" className="state-svg" role="img" aria-label="State diagram">
        <defs>
          <marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill="currentColor" />
          </marker>
        </defs>
        {transitions.map((t, i) => {
          const a = pos[t.from], b = pos[t.to];
          if (!a || !b) return null;
          if (t.from === t.to) {
            return (
              <g key={i}>
                <path d={`M ${a.x - 12} ${a.y - 20} C ${a.x - 30} ${a.y - 55}, ${a.x + 30} ${a.y - 55}, ${a.x + 12} ${a.y - 20}`} fill="none" stroke="currentColor" strokeWidth="1.3" markerEnd="url(#arrow)" />
                <text x={a.x} y={a.y - 48} textAnchor="middle" fontSize="11" fill="currentColor">{t.label}</text>
              </g>
            );
          }
          const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
          const dx = b.x - a.x, dy = b.y - a.y;
          const len = Math.hypot(dx, dy) || 1;
          const ux = dx / len, uy = dy / len;
          const sx = a.x + ux * 22, sy = a.y + uy * 22;
          const ex = b.x - ux * 24, ey = b.y - uy * 24;
          const cx = mx - uy * 18, cy = my + ux * 18;
          return (
            <g key={i}>
              <path d={`M ${sx} ${sy} Q ${cx} ${cy} ${ex} ${ey}`} fill="none" stroke="currentColor" strokeWidth="1.3" markerEnd="url(#arrow)" />
              <text x={cx} y={cy - 4} textAnchor="middle" fontSize="11" fill="currentColor">{t.label}</text>
            </g>
          );
        })}
        {states.map((s) => (
          <g key={s.id}>
            <circle cx={s.x} cy={s.y} r="20" fill={s.id === current ? 'var(--accent-soft)' : 'var(--card)'} stroke={s.id === current ? 'var(--accent)' : 'currentColor'} strokeWidth={s.id === current ? 2.5 : 1.4} />
            <text x={s.x} y={s.y + 4} textAnchor="middle" fontSize="12" fill="currentColor">{s.label ?? s.id}</text>
          </g>
        ))}
      </svg>
      <div className="clock-row">
        <button type="button" className="btn primary" onClick={stepClock} disabled={step >= seq.length}>
          Clock ▸ ({step}/{seq.length})
        </button>
        <button type="button" className="btn" onClick={reset}>Reset</button>
        <span className="visual-note">input: {seq.join(' ') || '—'} · trace: {trace.join(' → ')}</span>
      </div>
    </div>
  );
}

interface Gate { id: string; type: string; in: string[]; x: number; y: number }

function gateEval(type: string, ins: number[]): number {
  const a = ins[0] ?? 0, b = ins[1] ?? 0;
  switch (type) {
    case 'AND': return a & b;
    case 'OR': return a | b;
    case 'NOT': return a ? 0 : 1;
    case 'NAND': return a & b ? 0 : 1;
    case 'NOR': return a | b ? 0 : 1;
    case 'XOR': return a ^ b;
    case 'XNOR': return a ^ b ? 0 : 1;
    default: return 0;
  }
}

function GateSchematic({ v }: { v: Dld }) {
  const inputs = (v.inputs as string[]) ?? [];
  const gates = (v.gates as Gate[]) ?? [];
  const output = v.output as string;
  const [vals, setVals] = useState<Record<string, number>>(Object.fromEntries(inputs.map((i) => [i, 0])));

  const compute = (id: string, seen: Set<string>): number => {
    if (id in vals) return vals[id];
    if (seen.has(id)) return 0;
    seen.add(id);
    const g = gates.find((x) => x.id === id);
    if (!g) return 0;
    const ins = g.in.map((s) => compute(s, seen));
    return gateEval(g.type, ins);
  };
  const outVal = output ? compute(output, new Set()) : 0;
  const inputY = (i: number) => 50 + i * 60;
  const pos: Record<string, { x: number; y: number }> = Object.fromEntries(inputs.map((n, i) => [n, { x: 40, y: inputY(i) }]));
  gates.forEach((g) => { pos[g.id] = { x: g.x, y: g.y }; });

  return (
    <div className="visual-card">
      <svg viewBox="0 0 440 240" className="state-svg" role="img" aria-label="Logic gate schematic">
        {gates.map((g) =>
          g.in.map((s, k) => {
            const a = pos[s], b = pos[g.id];
            if (!a || !b) return null;
            return <line key={`${g.id}-${k}`} x1={a.x + 14} y1={a.y} x2={b.x - 22} y2={b.y + (k - (g.in.length - 1) / 2) * 10} stroke="currentColor" strokeWidth="1.3" />;
          })
        )}
        {inputs.map((n, i) => (
          <g key={n}>
            <circle cx={40} cy={inputY(i)} r="12" fill={vals[n] ? 'var(--accent-soft)' : 'var(--card)'} stroke="currentColor" strokeWidth="1.4" />
            <text x={40} y={inputY(i) + 4} textAnchor="middle" fontSize="11" fill="currentColor">{vals[n]}</text>
            <text x={40} y={inputY(i) - 18} textAnchor="middle" fontSize="11" fill="var(--muted)">{n}</text>
          </g>
        ))}
        {gates.map((g) => (
          <g key={g.id}>
            <rect x={g.x - 22} y={g.y - 16} width="44" height="32" rx="6" fill="var(--card)" stroke="currentColor" strokeWidth="1.4" />
            <text x={g.x} y={g.y + 4} textAnchor="middle" fontSize="10" fill="currentColor">{g.type}</text>
            <text x={g.x + 30} y={g.y - 18} textAnchor="middle" fontSize="10" fill="var(--accent)">{compute(g.id, new Set())}</text>
          </g>
        ))}
        {output && pos[output] && (
          <g>
            <line x1={pos[output].x + 22} y1={pos[output].y} x2={410} y2={pos[output].y} stroke="currentColor" strokeWidth="1.3" />
            <circle cx={410} cy={pos[output].y} r="12" fill={outVal ? 'var(--good-soft)' : 'var(--card)'} stroke="var(--good)" strokeWidth="1.6" />
            <text x={410} y={pos[output].y + 4} textAnchor="middle" fontSize="11" fill="currentColor">{outVal}</text>
            <text x={410} y={pos[output].y - 18} textAnchor="middle" fontSize="11" fill="var(--muted)">F</text>
          </g>
        )}
      </svg>
      <div className="clock-row">
        {inputs.map((n) => (
          <button key={n} type="button" className={`chip-btn ${vals[n] ? 'active' : ''}`} onClick={() => setVals((p) => ({ ...p, [n]: p[n] ? 0 : 1 }))}>
            {n} = {vals[n]}
          </button>
        ))}
        <span className="visual-note">Toggle inputs; the output propagates live.</span>
      </div>
    </div>
  );
}

function TimingDiagram({ v }: { v: Dld }) {
  const signals = (v.signals as { name: string; values: number[] }[]) ?? [];
  const cycles = Math.max(...signals.map((s) => s.values.length), 1);
  const [t, setT] = useState(0);
  const W = 440, rowH = 34, left = 60, cw = (W - left - 20) / cycles;
  const wave = (values: number[], y: number) => {
    let d = `M ${left} ${y + (values[0] ? 0 : 16)}`;
    for (let i = 0; i < cycles; i++) {
      const x0 = left + i * cw, x1 = left + (i + 1) * cw;
      const lvl = y + (values[i] ? 0 : 16);
      d += ` L ${x0} ${lvl} L ${x1} ${lvl}`;
    }
    return d;
  };
  const clockVals = Array.from({ length: cycles * 2 }, (_, i) => i % 2);
  return (
    <div className="visual-card">
      <svg viewBox={`0 0 ${W} ${rowH * (signals.length + 1) + 20}`} className="state-svg" role="img" aria-label="Timing diagram">
        <line x1={left + t * cw} y1={0} x2={left + t * cw} y2={rowH * (signals.length + 1)} stroke="var(--accent)" strokeWidth="1" strokeDasharray="3 3" />
        <text x={8} y={rowH / 2 + 4} fontSize="11" fill="var(--muted)">CLK</text>
        <path d={wave(clockVals, 8)} fill="none" stroke="currentColor" strokeWidth="1.3" />
        {signals.map((s, i) => {
          const y = rowH * (i + 1) + 8;
          return (
            <g key={s.name}>
              <text x={8} y={y + 12} fontSize="11" fill="var(--muted)">{s.name}</text>
              <path d={wave(s.values, y)} fill="none" stroke="var(--accent)" strokeWidth="1.5" />
            </g>
          );
        })}
      </svg>
      <div className="clock-row">
        <button type="button" className="btn" onClick={() => setT((x) => Math.max(0, x - 1))} disabled={t === 0}>◂</button>
        <span className="visual-note">cycle {t + 1} / {cycles}</span>
        <button type="button" className="btn" onClick={() => setT((x) => Math.min(cycles - 1, x + 1))} disabled={t === cycles - 1}>▸</button>
      </div>
    </div>
  );
}

export function DldVisual({ visual, solved }: { visual: Dld; solved: Set<string> }) {
  switch (visual.kind) {
    case 'truth-table':
      return <TruthTable v={visual} solved={solved} />;
    case 'kmap':
      return <KMap v={visual} solved={solved} />;
    case 'state-diagram':
      return <StateDiagram v={visual} />;
    case 'gates':
      return <GateSchematic v={visual} />;
    case 'timing':
      return <TimingDiagram v={visual} />;
    default:
      return null;
  }
}