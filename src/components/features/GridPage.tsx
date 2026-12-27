import { useEffect, useState, type CSSProperties } from 'react';
import type { Problem } from '../../lib/types';
import { loadSubject, subjectMeta } from '../../data';
import { href } from '../../lib/router';
import { useProgress, problemStatus, type ProblemStatus } from '../../lib/progress';
import { STATUS_ICON } from './common';

export function GridPage({ subjectId }: { subjectId: string }) {
  const meta = subjectMeta(subjectId);
  const [problems, setProblems] = useState<Problem[] | null>(null);
  const store = useProgress();
  const [section, setSection] = useState('all');
  const [diff, setDiff] = useState('all');
  const [status, setStatus] = useState('all');

  useEffect(() => {
    if (!meta) return;
    let alive = true;
    loadSubject(meta.id).then((ps) => alive && setProblems(ps));
    return () => { alive = false; };
  }, [meta?.id]);

  if (!meta) return <div className="page">Unknown subject.</div>;
  if (!problems) return <div className="page loading">Loading…</div>;

  const filtered = problems.filter((p) => {
    if (section !== 'all' && p.section !== section) return false;
    if (diff !== 'all' && p.difficulty !== diff) return false;
    if (status !== 'all' && problemStatus(p, store) !== status) return false;
    return true;
  });

  return (
    <div className="page" style={{ '--subj': meta.color } as CSSProperties}>
      <nav className="breadcrumb"><a href={href.home()}>Home</a> / <a href={href.subject(meta.id)}>{meta.name}</a> / All questions</nav>
      <h1>{meta.name} — question grid</h1>
      <div className="filter-row">
        <select value={section} onChange={(e) => setSection(e.target.value)} aria-label="section filter">
          <option value="all">All sections</option>
          {meta.sections.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
        <select value={diff} onChange={(e) => setDiff(e.target.value)} aria-label="difficulty filter">
          <option value="all">All difficulties</option>
          <option value="easy">Easy</option><option value="medium">Medium</option><option value="hard">Hard</option>
        </select>
        <select value={status} onChange={(e) => setStatus(e.target.value)} aria-label="status filter">
          <option value="all">All statuses</option>
          <option value="new">New</option><option value="progress">In progress</option>
          <option value="solved">Solved</option><option value="helped">With help</option><option value="skipped">Skipped</option>
        </select>
      </div>
      <div className="legend">
        {(['new', 'progress', 'solved', 'helped', 'skipped'] as ProblemStatus[]).map((s) => (
          <span key={s} className={`status-chip st-${s}`}>{STATUS_ICON[s]} {s}</span>
        ))}
      </div>
      {meta.sections
        .filter((s) => section === 'all' || s.id === section)
        .map((sec) => {
          const cells = filtered.filter((p) => p.section === sec.id).sort((a, b) => a.number - b.number);
          if (cells.length === 0) return null;
          return (
            <div key={sec.id} className="grid-section">
              <h2>{sec.name}</h2>
              <div className="qgrid">
                {cells.map((p) => {
                  const st = problemStatus(p, store);
                  return (
                    <a key={p.id} href={href.problem(p.id)} className={`qcell st-${st}`} title={`${p.id}: ${p.title} (${st})`}>
                      <span className="qcell-num">{p.number}</span>
                      <span className="qcell-icon">{STATUS_ICON[st]}</span>
                    </a>
                  );
                })}
              </div>
            </div>
          );
        })}
      {filtered.length === 0 && <p className="honest-note">No problems match these filters yet.</p>}
    </div>
  );
}