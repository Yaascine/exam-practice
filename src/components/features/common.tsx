import { useEffect, useState } from 'react';
import type { Problem } from '../../lib/types';
import { loadAll, subjectMeta } from '../../data';
import { href } from '../../lib/router';
import { problemStatus, type ProblemStatus } from '../../lib/progress';
import type { ProgressStore } from '../../lib/progress';

export const STATUS_ICON: Record<ProblemStatus, string> = {
  new: '○',
  progress: '◐',
  solved: '✓',
  helped: '★',
  skipped: '⤼'
};

export function useAllProblems(): Problem[] | null {
  const [problems, setProblems] = useState<Problem[] | null>(null);
  useEffect(() => {
    let alive = true;
    loadAll().then((ps) => alive && setProblems(ps));
    return () => {
      alive = false;
    };
  }, []);
  return problems;
}

export function ProblemRow({ p, store }: { p: Problem; store: ProgressStore }) {
  const st = problemStatus(p, store);
  const meta = subjectMeta(p.subject);
  return (
    <a className="problem-row" href={href.problem(p.id)}>
      <span className={`status-icon st-${st}`} title={st}>{STATUS_ICON[st]}</span>
      <span className="problem-row-number">{p.id}</span>
      <span className="problem-row-title">{p.title}</span>
      <span className="subject-tag" style={{ color: meta?.color }}>{meta?.short}</span>
      <span className={`diff-chip diff-${p.difficulty}`}>{p.difficulty}</span>
    </a>
  );
}