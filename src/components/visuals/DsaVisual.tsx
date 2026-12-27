import { useState } from 'react';
import type { Visual } from '../../lib/types';

type Dsa = Extract<Visual, { type: 'dsa' }>;

function ArrayView({ v, solved }: { v: Dsa; solved: Set<string> }) {
  const steps = (v.steps as number[][]) ?? [(v.values as number[]) ?? []];
  const reveal = v.revealLevel as string | undefined;
  const unlocked = !reveal || solved.has(reveal);
  const [i, setI] = useState(0);
  const shown = unlocked ? steps : [steps[0]];
  const cur = shown[Math.min(i, shown.length - 1)];
  const prev = i > 0 ? shown[i - 1] : cur;
  const max = Math.max(...steps.flat(), 1);
  return (
    <div className="visual-card">
      <div className="bars">
        {cur.map((val, k) => (
          <div key={k} className="bar-col">
            <div className={`bar-block ${val !== prev[k] ? 'changed' : ''}`} style={{ height: `${(val / max) * 120 + 6}px` }} />
            <span className="bar-val">{val}</span>
          </div>
        ))}
      </div>
      {unlocked && steps.length > 1 && (
        <div className="slider-row">
          <button type="button" className="btn" onClick={() => setI((x) => Math.max(0, x - 1))} disabled={i === 0}>◂</button>
          <span className="visual-note">step {i + 1} / {steps.length}</span>
          <button type="button" className="btn" onClick={() => setI((x) => Math.min(steps.length - 1, x + 1))} disabled={i === steps.length - 1}>▸</button>
        </div>
      )}
      {!unlocked && <p className="visual-note">Step-through unlocks when you solve the level.</p>}
    </div>
  );
}

interface GNode { id: string; x: number; y: number }
interface GEdge { a: string; b: string; w?: number; dir?: boolean }

function GraphView({ v, solved }: { v: Dsa; solved: Set<string> }) {
  const nodes = (v.nodes as GNode[]) ?? [];
  const edges = (v.edges as GEdge[]) ?? [];
  const order = (v.order as string[]) ?? [];
  const reveal = v.revealLevel as string | undefined;
  const showOrder = order.length > 0 && (!reveal || solved.has(reveal));
  const pos = Object.fromEntries(nodes.map((n) => [n.id, n]));
  const rank = Object.fromEntries(order.map((id, i) => [id, i + 1]));
  return (
    <div className="visual-card">
      <svg viewBox="0 0 440 260" className="graph-svg" role="img" aria-label="Graph">
        <defs>
          <marker id="garrow" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">
            <path d="M0,0 L6,3 L0,6 Z" fill="currentColor" />
          </marker>
        </defs>
        {edges.map((e, i) => {
          const a = pos[e.a], b = pos[e.b];
          if (!a || !b) return null;
          const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
          const ux = dx / len, uy = dy / len;
          const sx = a.x + ux * 16, sy = a.y + uy * 16;
          const ex = b.x - ux * (e.dir ? 20 : 16), ey = b.y - uy * (e.dir ? 20 : 16);
          return (
            <g key={i}>
              <line x1={sx} y1={sy} x2={ex} y2={ey} stroke="currentColor" strokeWidth="1.4" markerEnd={e.dir ? 'url(#garrow)' : undefined} />
              {e.w !== undefined && (
                <text x={(sx + ex) / 2 - uy * 8} y={(sy + ey) / 2 + ux * 8} fontSize="11" fill="var(--muted)" textAnchor="middle">{e.w}</text>
              )}
            </g>
          );
        })}
        {nodes.map((n) => (
          <g key={n.id}>
            <circle cx={n.x} cy={n.y} r="16" fill={showOrder && rank[n.id] ? 'var(--accent-soft)' : 'var(--card)'} stroke={showOrder && rank[n.id] ? 'var(--accent)' : 'currentColor'} strokeWidth="1.5" />
            <text x={n.x} y={n.y + 4} textAnchor="middle" fontSize="12" fill="currentColor">{n.id}</text>
            {showOrder && rank[n.id] && (
              <text x={n.x + 14} y={n.y - 12} fontSize="10" fill="var(--accent)" fontWeight="700">{rank[n.id]}</text>
            )}
          </g>
        ))}
      </svg>
      {!showOrder && order.length > 0 && <p className="visual-note">Visit order appears when you solve the level.</p>}
    </div>
  );
}

interface RNode { label: string; children?: RNode[] }
function layoutTree(node: RNode, depth: number, xCounter: { v: number }, out: { label: string; x: number; y: number; parent?: number }[], parent?: number): number {
  const myIndex = out.length;
  const y = depth * 60 + 30;
  if (!node.children || node.children.length === 0) {
    const x = xCounter.v++ * 70 + 40;
    out.push({ label: node.label, x, y, parent });
    return x;
  }
  const childXs = node.children.map((c) => layoutTree(c, depth + 1, xCounter, out, myIndex));
  const x = (childXs[0] + childXs[childXs.length - 1]) / 2;
  out[myIndex] = { label: node.label, x, y, parent };
  return x;
}

function RecursionTree({ v }: { v: Dsa }) {
  const root = v.tree as RNode;
  const nodes: { label: string; x: number; y: number; parent?: number }[] = [];
  if (root) layoutTree(root, 0, { v: 0 }, nodes);
  const width = Math.max(440, nodes.length * 70 + 40);
  const height = Math.max(...nodes.map((n) => n.y), 60) + 40;
  return (
    <div className="visual-card">
      <svg viewBox={`0 0 ${width} ${height}`} className="tree-svg" role="img" aria-label="Recursion tree">
        {nodes.map((n, i) =>
          n.parent !== undefined ? (
            <line key={`e${i}`} x1={nodes[n.parent].x} y1={nodes[n.parent].y + 12} x2={n.x} y2={n.y - 12} stroke="currentColor" strokeWidth="1.2" />
          ) : null
        )}
        {nodes.map((n, i) => (
          <g key={i}>
            <rect x={n.x - 26} y={n.y - 12} width="52" height="24" rx="6" fill="var(--card)" stroke="currentColor" strokeWidth="1.2" />
            <text x={n.x} y={n.y + 4} textAnchor="middle" fontSize="11" fill="currentColor">{n.label}</text>
          </g>
        ))}
      </svg>
    </div>
  );
}

function HashView({ v }: { v: Dsa }) {
  const buckets = (v.buckets as number) ?? 8;
  const entries = (v.entries as { key: string; slot: number }[]) ?? [];
  const bySlot: Record<number, string[]> = {};
  entries.forEach((e) => { (bySlot[e.slot] ??= []).push(e.key); });
  return (
    <div className="visual-card">
      <div className="hash-grid">
        {Array.from({ length: buckets }, (_, s) => (
          <div key={s} className="hash-slot">
            <span className="hash-index">{s}</span>
            <span className="hash-keys">{(bySlot[s] ?? []).join(', ') || '—'}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function DsaVisual({ visual, solved }: { visual: Dsa; solved: Set<string> }) {
  switch (visual.kind) {
    case 'array':
      return <ArrayView v={visual} solved={solved} />;
    case 'graph':
      return <GraphView v={visual} solved={solved} />;
    case 'recursion-tree':
      return <RecursionTree v={visual} />;
    case 'hash':
      return <HashView v={visual} />;
    default:
      return null;
  }
}