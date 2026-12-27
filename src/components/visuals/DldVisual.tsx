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

export function DldVisual({ visual, solved }: { visual: Dld; solved: Set<string> }) {
  switch (visual.kind) {
    case 'truth-table':
      return <TruthTable v={visual} solved={solved} />;
    case 'kmap':
      return <KMap v={visual} solved={solved} />;
    case 'state-diagram':
      return <StateDiagram v={visual} />;
    default:
      return null;
  }
}