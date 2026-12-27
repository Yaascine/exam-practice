import { useEffect, useState, type CSSProperties } from 'react';
import type { Problem } from '../lib/types';
import { loadSubject, subjectMeta } from '../data';
import { href } from '../lib/router';
import { useProgress, problemStatus } from '../lib/progress';

const STATUS_ICON: Record<string, string> = {
  new: '○',
  progress: '◐',
  solved: '✓',
  helped: '★',
  skipped: '⤼'
};

export function SectionPage({ subjectId, sectionId }: { subjectId: string; sectionId: string }) {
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
  const section = meta.sections.find((s) => s.id === sectionId);
  if (!section) return <div className="page">Unknown section.</div>;
  if (!problems) return <div className="page loading">Loading…</div>;

  const secProblems = problems
    .filter((p) => p.section === sectionId)
    .sort((a, b) => a.number - b.number);

  return (
    <div className="page" style={{ '--subj': meta.color } as CSSProperties}>
      <nav className="breadcrumb">
        <a href={href.home()}>Home</a> / <a href={href.subject(meta.id)}>{meta.name}</a> / {section.name}
      </nav>
      <h1>{section.name}</h1>
      <p className="subject-blurb">
        {secProblems.length} of {section.target} problems available · ordered easy → hard
      </p>
      <div className="problem-list">
        {secProblems.map((p) => {
          const st = problemStatus(p, store);
          return (
            <a key={p.id} className="problem-row" href={href.problem(p.id)}>
              <span className={`status-icon st-${st}`} title={st}>
                {STATUS_ICON[st]}
              </span>
              <span className="problem-row-number">#{p.number}</span>
              <span className="problem-row-title">{p.title}</span>
              <span className={`diff-chip diff-${p.difficulty}`}>{p.difficulty}</span>
              <span className="problem-row-levels">{p.levels.length} levels</span>
            </a>
          );
        })}
      </div>
      {secProblems.length === 0 && (
        <p className="honest-note">This section is still being written. Check back after the next round.</p>
      )}
    </div>
  );
}