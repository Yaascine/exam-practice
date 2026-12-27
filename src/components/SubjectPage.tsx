import { useEffect, useState, type CSSProperties } from 'react';
import type { Problem } from '../lib/types';
import { loadSubject, subjectMeta } from '../data';
import { href } from '../lib/router';
import { useProgress, problemStatus } from '../lib/progress';
import { TeX } from './TeX';

export function SubjectPage({ subjectId }: { subjectId: string }) {
  const meta = subjectMeta(subjectId);
  const [problems, setProblems] = useState<Problem[] | null>(null);
  const store = useProgress();

  useEffect(() => {
    if (!meta) return;
    let alive = true;
    loadSubject(meta.id).then((ps) => alive && setProblems(ps));
    return () => {
      alive = false;
    };
  }, [meta?.id]);

  if (!meta) return <div className="page">Unknown subject.</div>;
  if (!problems) return <div className="page loading">Loading…</div>;

  const statusOf = (p: Problem) => problemStatus(p, store);
  const solvedTotal = problems.filter((p) => statusOf(p) === 'solved').length;

  return (
    <div className="page" style={{ '--subj': meta.color } as CSSProperties}>
      <nav className="breadcrumb">
        <a href={href.home()}>Home</a> / {meta.name}
      </nav>
      <h1>{meta.name}</h1>
      <p className="subject-blurb">{meta.blurb}</p>
      <div className="level-actions">
        <a className="btn" href={href.grid(meta.id)}>All questions grid</a>
        <a className="btn" href={href.exam()}>Exam Paper mode</a>
      </div>
      <div className="overall-progress">
        <div className="bar big">
          <div className="bar-fill" style={{ width: `${(solvedTotal / meta.target) * 100}%` }} />
        </div>
        <span>
          {solvedTotal} / {meta.target} solved
        </span>
      </div>
      <div className="section-list">
        {meta.sections.map((sec) => {
          const secProblems = problems.filter((p) => p.section === sec.id);
          const secSolved = secProblems.filter((p) => statusOf(p) === 'solved').length;
          return (
            <a key={sec.id} className="section-card" href={href.section(meta.id, sec.id)}>
              <div className="section-card-head">
                <h2>{sec.name}</h2>
                <span className="subject-count">
                  {secSolved} / {sec.target}
                </span>
              </div>
              <div className="bar">
                <div className="bar-fill" style={{ width: `${(secSolved / sec.target) * 100}%` }} />
              </div>
              <span className="section-available">
                {secProblems.length} problem{secProblems.length === 1 ? '' : 's'} available
              </span>
            </a>
          );
        })}
      </div>
      {problems.length === 0 && (
        <p className="honest-note">
          Problems for this subject are being written and verified. The reference problem lives in
          Microelectronics meanwhile.
        </p>
      )}
      {problems.length > 0 && (
        <p className="honest-note">
          <TeX>{`$\\text{Verified so far: }${problems.length}\\text{ of }${meta.target}$`}</TeX>
        </p>
      )}
    </div>
  );
}