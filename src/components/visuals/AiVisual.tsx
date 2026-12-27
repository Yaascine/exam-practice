import type { Visual } from '../../lib/types';

type Ai = Extract<Visual, { type: 'ai' }>;

function Network({ v, solved }: { v: Ai; solved: Set<string> }) {
  const layers = (v.layers as number[]) ?? [2, 3, 1];
  const weights = v.weights as number[][][] | undefined;
  const values = v.values as number[][] | undefined;
  const reveal = v.revealLevel as string | undefined;
  const showValues = !reveal || solved.has(reveal);
  const W = 440, H = 260;
  const colX = (l: number) => 60 + (l * (W - 120)) / Math.max(1, layers.length - 1);
  const rowY = (l: number, i: number) => H / 2 + (i - (layers[l] - 1) / 2) * 52;
  const labels = (v.labels as string[]) ?? [];

  return (
    <div className="visual-card">
      <svg viewBox={`0 0 ${W} ${H}`} className="net-svg" role="img" aria-label="Neural network">
        {layers.slice(0, -1).map((_, l) =>
          Array.from({ length: layers[l] }, (_, i) =>
            Array.from({ length: layers[l + 1] }, (_, j) => {
              const x1 = colX(l), y1 = rowY(l, i), x2 = colX(l + 1), y2 = rowY(l + 1, j);
              const w = weights?.[l]?.[i]?.[j];
              const lx = x1 + (x2 - x1) * 0.3;
              const ly = y1 + (y2 - y1) * 0.3 - 3;
              return (
                <g key={`${l}-${i}-${j}`}>
                  <line x1={x1 + 16} y1={y1} x2={x2 - 16} y2={y2} stroke="var(--line)" strokeWidth="1.2" />
                  {w !== undefined && (
                    <text x={lx} y={ly} fontSize="8.5" fill="var(--muted)" textAnchor="middle">{w}</text>
                  )}
                </g>
              );
            })
          )
        )}
        {layers.map((count, l) =>
          Array.from({ length: count }, (_, i) => {
            const x = colX(l), y = rowY(l, i);
            const val = values?.[l]?.[i];
            return (
              <g key={`n${l}-${i}`}>
                <circle cx={x} cy={y} r="16" fill="var(--card)" stroke="var(--accent)" strokeWidth="1.5" />
                <text x={x} y={y + 4} textAnchor="middle" fontSize="10" fill="currentColor">
                  {showValues && val !== undefined ? val : ''}
                </text>
              </g>
            );
          })
        )}
        {labels.map((lb, l) => (
          <text key={l} x={colX(l)} y={H - 8} textAnchor="middle" fontSize="10" fill="var(--muted)">{lb}</text>
        ))}
      </svg>
      {!showValues && <p className="visual-note">Neuron values appear as you solve each layer.</p>}
    </div>
  );
}

function Scatter({ v, solved }: { v: Ai; solved: Set<string> }) {
  const points = (v.points as { x: number; y: number; c?: number }[]) ?? [];
  const centroids = (v.centroids as { x: number; y: number }[]) ?? [];
  const reveal = v.revealLevel as string | undefined;
  const showCentroids = centroids.length > 0 && (!reveal || solved.has(reveal));
  const W = 440, H = 260, pad = 30;
  const xs = points.map((p) => p.x), ys = points.map((p) => p.y);
  const xmin = Math.min(...xs, 0), xmax = Math.max(...xs, 1);
  const ymin = Math.min(...ys, 0), ymax = Math.max(...ys, 1);
  const X = (x: number) => pad + ((x - xmin) / (xmax - xmin || 1)) * (W - 2 * pad);
  const Y = (y: number) => H - pad - ((y - ymin) / (ymax - ymin || 1)) * (H - 2 * pad);
  const colors = ['var(--accent)', '#ec4899', 'var(--good)', 'var(--warn)'];
  return (
    <div className="visual-card">
      <svg viewBox={`0 0 ${W} ${H}`} className="plot-svg" role="img" aria-label="Scatter plot">
        <line x1={pad} y1={H - pad} x2={W - pad} y2={H - pad} stroke="var(--line)" />
        <line x1={pad} y1={pad} x2={pad} y2={H - pad} stroke="var(--line)" />
        {points.map((p, i) => (
          <circle key={i} cx={X(p.x)} cy={Y(p.y)} r="4" fill={colors[(p.c ?? 0) % colors.length]} opacity="0.85" />
        ))}
        {showCentroids && centroids.map((c, i) => (
          <g key={`c${i}`}>
            <path d={`M ${X(c.x) - 7} ${Y(c.y)} L ${X(c.x) + 7} ${Y(c.y)} M ${X(c.x)} ${Y(c.y) - 7} L ${X(c.x)} ${Y(c.y) + 7}`} stroke={colors[i % colors.length]} strokeWidth="2.5" />
          </g>
        ))}
      </svg>
      {!showCentroids && centroids.length > 0 && <p className="visual-note">Centroids appear when you solve the level.</p>}
    </div>
  );
}

export function AiVisual({ visual, solved }: { visual: Ai; solved: Set<string> }) {
  switch (visual.kind) {
    case 'network':
      return <Network v={visual} solved={solved} />;
    case 'scatter':
      return <Scatter v={visual} solved={solved} />;
    default:
      return null;
  }
}