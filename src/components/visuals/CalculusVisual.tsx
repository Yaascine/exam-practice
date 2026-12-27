import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import type { Visual } from '../../lib/types';
import { evalExpression } from '../../lib/answer/parser';

type Calc = Extract<Visual, { type: 'calculus' }>;

function Fourier({ v }: { v: Calc }) {
  const period = (v.period as number) ?? 2 * Math.PI;
  const a0 = (v.a0 as number) ?? 0;
  const an = (v.an as number[]) ?? [];
  const bn = (v.bn as number[]) ?? [];
  const maxN = Math.max(an.length, bn.length);
  const range = (v.xRange as [number, number]) ?? [-Math.PI, Math.PI];
  const target = v.fn as string | undefined;
  const [N, setN] = useState(Math.min(3, maxN));
  const w = (2 * Math.PI) / period;

  const W = 440, H = 220, pad = 28;
  const samples = 240;
  const partial = (x: number) => {
    let s = a0 / 2;
    for (let n = 1; n <= N; n++) {
      s += (an[n - 1] ?? 0) * Math.cos(n * w * x) + (bn[n - 1] ?? 0) * Math.sin(n * w * x);
    }
    return s;
  };
  const targetFn = (x: number) => {
    if (!target) return null;
    try { return evalExpression(target, { x }); } catch { return null; }
  };

  const ys: number[] = [];
  for (let i = 0; i <= samples; i++) {
    const x = range[0] + ((range[1] - range[0]) * i) / samples;
    ys.push(partial(x));
    const t = targetFn(x);
    if (t !== null && isFinite(t)) ys.push(t);
  }
  const ymin = Math.min(...ys), ymax = Math.max(...ys);
  const span = ymax - ymin || 1;
  const X = (x: number) => pad + ((x - range[0]) / (range[1] - range[0])) * (W - 2 * pad);
  const Y = (y: number) => H - pad - ((y - ymin) / span) * (H - 2 * pad);

  const path = (f: (x: number) => number | null) => {
    let d = '';
    for (let i = 0; i <= samples; i++) {
      const x = range[0] + ((range[1] - range[0]) * i) / samples;
      const y = f(x);
      if (y === null || !isFinite(y)) continue;
      d += `${d ? 'L' : 'M'} ${X(x).toFixed(1)} ${Y(y).toFixed(1)} `;
    }
    return d;
  };

  return (
    <div className="visual-card">
      <svg viewBox={`0 0 ${W} ${H}`} className="plot-svg" role="img" aria-label="Fourier partial sum">
        <line x1={pad} y1={Y(0)} x2={W - pad} y2={Y(0)} stroke="var(--line)" strokeWidth="1" />
        {target && <path d={path(targetFn)} fill="none" stroke="var(--muted)" strokeWidth="1.5" strokeDasharray="4 3" />}
        <path d={path(partial)} fill="none" stroke="var(--accent)" strokeWidth="2" />
      </svg>
      <div className="slider-row">
        <label htmlFor="fourier-n">Terms: {N}</label>
        <input id="fourier-n" type="range" min={0} max={maxN} value={N} onChange={(e) => setN(Number(e.target.value))} />
        <span className="visual-note">{target ? 'dashed = target, solid = partial sum' : 'partial sum'}</span>
      </div>
    </div>
  );
}

function ThreeScene({ v }: { v: Calc }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const W = el.clientWidth || 440, H = 300;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(W, H);
    renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
    el.appendChild(renderer.domElement);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;

    scene.add(new THREE.AmbientLight(0xffffff, 0.7));
    const dir = new THREE.DirectionalLight(0xffffff, 1);
    dir.position.set(3, 5, 4);
    scene.add(dir);
    scene.add(new THREE.AxesHelper(2));

    const accent = new THREE.Color(getComputedStyle(el).getPropertyValue('--accent').trim() || '#2563eb');

    if (v.kind === 'surface3d') {
      const fn = (v.fn as string) ?? 'x^2+y^2';
      const xr = (v.xRange as [number, number]) ?? [-2, 2];
      const yr = (v.yRange as [number, number]) ?? [-2, 2];
      const n = 40;
      const geo = new THREE.BufferGeometry();
      const pos: number[] = [];
      const idx: number[] = [];
      const z = (x: number, y: number) => { try { return evalExpression(fn, { x, y }); } catch { return 0; } };
      for (let i = 0; i <= n; i++) {
        for (let j = 0; j <= n; j++) {
          const x = xr[0] + ((xr[1] - xr[0]) * i) / n;
          const y = yr[0] + ((yr[1] - yr[0]) * j) / n;
          pos.push(x, z(x, y), y);
        }
      }
      for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {
          const a = i * (n + 1) + j, b = a + 1, c = a + (n + 1), d = c + 1;
          idx.push(a, c, b, b, c, d);
        }
      }
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setIndex(idx);
      geo.computeVertexNormals();
      const mat = new THREE.MeshStandardMaterial({ color: accent, side: THREE.DoubleSide, transparent: true, opacity: 0.85, flatShading: false });
      scene.add(new THREE.Mesh(geo, mat));
      camera.position.set(4, 4, 5);
    } else {
      const rx = (v.rx as string) ?? 'cos(t)';
      const ry = (v.ry as string) ?? 'sin(t)';
      const rz = (v.rz as string) ?? 't';
      const tr = (v.tRange as [number, number]) ?? [0, 6.28];
      const pts: THREE.Vector3[] = [];
      for (let i = 0; i <= 300; i++) {
        const t = tr[0] + ((tr[1] - tr[0]) * i) / 300;
        const env = { t };
        try {
          pts.push(new THREE.Vector3(evalExpression(rx, env), evalExpression(rz, env), evalExpression(ry, env)));
        } catch { /* skip */ }
      }
      const geo = new THREE.BufferGeometry().setFromPoints(pts);
      scene.add(new THREE.Line(geo, new THREE.LineBasicMaterial({ color: accent })));
      camera.position.set(4, 3, 5);
    }
    controls.target.set(0, 0, 0);
    let raf = 0;
    const loop = () => { controls.update(); renderer.render(scene, camera); raf = requestAnimationFrame(loop); };
    loop();
    return () => {
      cancelAnimationFrame(raf);
      controls.dispose();
      renderer.dispose();
      el.removeChild(renderer.domElement);
    };
  }, [v]);
  return (
    <div className="visual-card">
      <div ref={ref} className="three-wrap" />
      <p className="visual-note">Drag to rotate · scroll to zoom.</p>
    </div>
  );
}

function Plot2D({ v }: { v: Calc }) {
  const fns = (v.fns as { expr: string; color?: string }[]) ?? [];
  const range = (v.xRange as [number, number]) ?? [-3, 3];
  const W = 440, H = 240, pad = 28, samples = 200;
  const colors = ['var(--accent)', '#ec4899', 'var(--good)', 'var(--warn)'];
  const evalF = (expr: string, x: number) => { try { const y = evalExpression(expr, { x }); return isFinite(y) ? y : null; } catch { return null; } };
  const ys: number[] = [];
  fns.forEach((f) => { for (let i = 0; i <= samples; i++) { const y = evalF(f.expr, range[0] + ((range[1] - range[0]) * i) / samples); if (y !== null) ys.push(y); } });
  const ymin = Math.min(...ys, -1), ymax = Math.max(...ys, 1);
  const X = (x: number) => pad + ((x - range[0]) / (range[1] - range[0])) * (W - 2 * pad);
  const Y = (y: number) => H - pad - ((y - ymin) / (ymax - ymin || 1)) * (H - 2 * pad);
  const path = (expr: string) => {
    let d = '';
    for (let i = 0; i <= samples; i++) {
      const x = range[0] + ((range[1] - range[0]) * i) / samples;
      const y = evalF(expr, x);
      if (y === null) continue;
      d += `${d ? 'L' : 'M'} ${X(x).toFixed(1)} ${Y(y).toFixed(1)} `;
    }
    return d;
  };
  return (
    <div className="visual-card">
      <svg viewBox={`0 0 ${W} ${H}`} className="plot-svg" role="img" aria-label="Function plot">
        <line x1={pad} y1={Y(0)} x2={W - pad} y2={Y(0)} stroke="var(--line)" />
        <line x1={X(0)} y1={pad} x2={X(0)} y2={H - pad} stroke="var(--line)" />
        {fns.map((f, i) => <path key={i} d={path(f.expr)} fill="none" stroke={f.color ?? colors[i % colors.length]} strokeWidth="2" />)}
      </svg>
    </div>
  );
}

function VectorField2D({ v }: { v: Calc }) {
  const P = (v.P as string) ?? 'x';
  const Q = (v.Q as string) ?? 'y';
  const xr = (v.xRange as [number, number]) ?? [-3, 3];
  const yr = (v.yRange as [number, number]) ?? [-3, 3];
  const n = (v.grid as number) ?? 9;
  const W = 440, H = 260, pad = 24;
  const X = (x: number) => pad + ((x - xr[0]) / (xr[1] - xr[0])) * (W - 2 * pad);
  const Y = (y: number) => H - pad - ((y - yr[0]) / (yr[1] - yr[0])) * (H - 2 * pad);
  const arrows: { x: number; y: number; dx: number; dy: number }[] = [];
  let maxMag = 0;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const x = xr[0] + ((xr[1] - xr[0]) * (i + 0.5)) / n;
    const y = yr[0] + ((yr[1] - yr[0]) * (j + 0.5)) / n;
    try {
      const px = evalExpression(P, { x, y }), py = evalExpression(Q, { x, y });
      const m = Math.hypot(px, py);
      if (isFinite(m) && m > 1e-9) { maxMag = Math.max(maxMag, m); arrows.push({ x, y, dx: px, dy: py }); }
    } catch { /* skip */ }
  }
  const scale = 16 / (maxMag || 1);
  return (
    <div className="visual-card">
      <svg viewBox={`0 0 ${W} ${H}`} className="plot-svg" role="img" aria-label="Vector field">
        <defs><marker id="vf" markerWidth="6" markerHeight="6" refX="4" refY="2.5" orient="auto"><path d="M0,0 L5,2.5 L0,5 Z" fill="var(--accent)" /></marker></defs>
        <line x1={pad} y1={Y(0)} x2={W - pad} y2={Y(0)} stroke="var(--line)" />
        <line x1={X(0)} y1={pad} x2={X(0)} y2={H - pad} stroke="var(--line)" />
        {arrows.map((a, i) => {
          const cx = X(a.x), cy = Y(a.y);
          const dx = a.dx * scale, dy = -a.dy * scale;
          return <line key={i} x1={cx - dx / 2} y1={cy - dy / 2} x2={cx + dx / 2} y2={cy + dy / 2} stroke="var(--accent)" strokeWidth="1.3" markerEnd="url(#vf)" />;
        })}
      </svg>
    </div>
  );
}

export function CalculusVisual({ visual }: { visual: Calc; solved: Set<string> }) {
  if (visual.kind === 'fourier') return <Fourier v={visual} />;
  if (visual.kind === 'surface3d' || visual.kind === 'curve3d') return <ThreeScene v={visual} />;
  if (visual.kind === 'plot2d') return <Plot2D v={visual} />;
  if (visual.kind === 'vectorfield2d') return <VectorField2D v={visual} />;
  return null;
}