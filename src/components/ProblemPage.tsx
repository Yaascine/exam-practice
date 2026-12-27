import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react';
import type { AnswerSpec, Level, Problem } from '../lib/types';
import { loadSubject, subjectForProblem } from '../data';
import { href } from '../lib/router';
import {
  useProgress,
  markVisited,
  addAttempt,
  markLevel,
  markProblemSkipped,
  resetProblem,
  levelIsDone,
  problemStatus,
  recordWrong,
  toggleBookmark
} from '../lib/progress';
import { checkAnswer, type CheckResult, type StudentInput } from '../lib/answer/checker';
import { printPaper } from '../lib/print';
import { TeX } from './TeX';
import { AnswerInput } from './AnswerInput';
import { ProblemVisual } from './visuals/ProblemVisual';

const REPO = 'Yaascine/exam-practice';

function StatusChip({ status }: { status: string }) {
  const map: Record<string, [string, string]> = {
    solved: ['✓', 'solved'],
    skipped: ['⤼', 'skipped'],
    revealed: ['◉', 'revealed'],
    helped: ['★', 'with help'],
    progress: ['◐', 'in progress'],
    new: ['○', 'new']
  };
  const [icon, label] = map[status] ?? ['○', status];
  return (
    <span className={`status-chip st-${status}`}>
      {icon} {label}
    </span>
  );
}

function DoneLevel({ problem, level, index }: { problem: Problem; level: Level; index: number }) {
  const store = useProgress();
  const prog = store.problems[problem.id]?.levels[level.id];
  const status = prog?.status ?? 'solved';
  return (
    <div className={`level-card done ${level.boss ? 'boss' : ''}`}>
      <div className="level-head">
        <span className="level-num">{level.boss ? '★' : index + 1}</span>
        <span className="level-q">
          <TeX>{level.question}</TeX>
        </span>
        <StatusChip status={status} />
      </div>
      <div className="level-answer-line">
        {status === 'skipped' ? 'Skipped — value needed for later levels: ' : 'Exact value: '}
        <strong>{level.answer.display}</strong>
      </div>
      {status === 'revealed' ? (
        <div className="solution">
          <TeX block>{level.solution}</TeX>
        </div>
      ) : (
        <details className="solution-details">
          <summary>Review solution</summary>
          <div className="solution">
            <TeX block>{level.solution}</TeX>
          </div>
        </details>
      )}
    </div>
  );
}

function CurrentLevel({
  level,
  index,
  hintStage,
  onHint,
  onCheck,
  onReveal,
  onSkip
}: {
  level: Level;
  index: number;
  hintStage: number;
  onHint: () => void;
  onCheck: (inputs: Record<string, StudentInput>) => CheckResult;
  onReveal: () => void;
  onSkip: () => void;
}) {
  const isMulti = level.answer.type === 'multi' || level.answer.type === 'vector';
  type Single = Exclude<AnswerSpec, { type: 'multi' } | { type: 'vector' }>;
  const parts: { spec: Single; key: string; label: string }[] =
    level.answer.type === 'multi'
      ? level.answer.parts.map((p) => ({ spec: p, key: p.key, label: p.label }))
      : level.answer.type === 'vector'
        ? level.answer.components.map((p) => ({ spec: p, key: p.key, label: p.label }))
        : [{ spec: level.answer, key: 'main', label: '' }];
  const [inputs, setInputs] = useState<Record<string, StudentInput>>(() =>
    Object.fromEntries(parts.map((p) => [p.key, { text: '', prefix: 'none' }]))
  );
  const [feedback, setFeedback] = useState<CheckResult | null>(null);
  const [confirming, setConfirming] = useState(false);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    const result = onCheck(inputs);
    setFeedback(result.verdict === 'correct' ? null : result);
  };

  return (
    <div className={`level-card current ${level.boss ? 'boss' : ''}`} id="current-level">
      <div className="level-head">
        <span className="level-num">{level.boss ? '★' : index + 1}</span>
        <span className="level-q">
          <TeX>{level.question}</TeX>
        </span>
        {level.boss && <span className="boss-badge">BOSS</span>}
      </div>
      <form onSubmit={submit}>
        {parts.map((p, i) => (
          <AnswerInput
            key={p.key}
            spec={p.spec}
            label={isMulti ? p.label : undefined}
            input={inputs[p.key] ?? { text: '', prefix: 'none' }}
            autoFocus={i === 0}
            onChange={(inp) => setInputs((prev) => ({ ...prev, [p.key]: inp }))}
          />
        ))}
        {feedback && feedback.verdict !== 'correct' && (
          <div className={`feedback ${feedback.verdict}`} role="alert">
            <TeX>{feedback.message ?? 'Try again.'}</TeX>
            {feedback.parts &&
              parts.map((p) =>
                feedback.parts?.[p.key]?.message && feedback.parts[p.key].verdict !== 'correct' ? (
                  <div key={p.key} className="feedback-part">
                    <TeX>{`${p.label ? p.label + ': ' : ''}${feedback.parts![p.key].message}`}</TeX>
                  </div>
                ) : null
              )}
          </div>
        )}
        <div className="level-actions">
          <button type="submit" className="btn primary">
            Check (Enter)
          </button>
          <button type="button" className="btn" onClick={onHint} disabled={hintStage >= 2}>
            {hintStage === 0 ? 'Hint (H)' : hintStage === 1 ? 'Show formula' : 'Hints shown'}
          </button>
          <button type="button" className="btn ghost" onClick={() => setConfirming(true)}>
            Show solution
          </button>
          <button type="button" className="btn ghost" onClick={onSkip}>
            Skip level
          </button>
        </div>
      </form>
      {hintStage >= 1 && (
        <div className="hint">
          <TeX>{level.hint}</TeX>
        </div>
      )}
      {hintStage >= 2 && (
        <div className="hint">
          <TeX>{level.hint2}</TeX>
        </div>
      )}
      {confirming && (
        <div className="confirm-box" role="alertdialog" aria-label="Confirm show solution">
          <p>Show the full solution? This level will be marked as revealed (solved with help).</p>
          <div className="level-actions">
            <button
              type="button"
              className="btn primary"
              onClick={() => {
                setConfirming(false);
                onReveal();
              }}
            >
              Yes, show it
            </button>
            <button type="button" className="btn" onClick={() => setConfirming(false)}>
              Keep trying
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export function ProblemPage({ problemId }: { problemId: string }) {
  const meta = subjectForProblem(problemId);
  const [problems, setProblems] = useState<Problem[] | null>(null);
  const store = useProgress();
  const [banner, setBanner] = useState<string | null>(null);
  const [hintStage, setHintStage] = useState(0);
  const currentRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!meta) return;
    let alive = true;
    loadSubject(meta.id).then((ps) => alive && setProblems(ps));
    return () => {
      alive = false;
    };
  }, [meta?.id]);

  const ordered = useMemo(() => {
    if (!problems || !meta) return [];
    const sectionOrder = new Map(meta.sections.map((s, i) => [s.id, i]));
    return [...problems].sort(
      (a, b) =>
        (sectionOrder.get(a.section) ?? 0) - (sectionOrder.get(b.section) ?? 0) || a.number - b.number
    );
  }, [problems, meta]);

  const problem = ordered.find((p) => p.id === problemId);
  const idx = ordered.findIndex((p) => p.id === problemId);
  const prev = idx > 0 ? ordered[idx - 1] : undefined;
  const next = idx >= 0 && idx < ordered.length - 1 ? ordered[idx + 1] : undefined;

  useEffect(() => {
    if (problem) markVisited(problem.id, problem.levels.length);
    setBanner(null);
    setHintStage(0);
  }, [problemId]);

  const prog = problem ? store.problems[problem.id] : undefined;
  const currentIdx = problem ? problem.levels.findIndex((lv) => !levelIsDone(prog, lv.id)) : -1;
  const currentLevel = problem && currentIdx >= 0 ? problem.levels[currentIdx] : undefined;

  useEffect(() => {
    setHintStage(0);
    if (banner && currentRef.current) {
      currentRef.current.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }, [currentLevel?.id]);

  // Keyboard: H = hint, N = next problem (only when not typing).
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      if (e.key === 'h' || e.key === 'H') {
        setHintStage((s) => Math.min(2, s + 1));
      } else if ((e.key === 'n' || e.key === 'N') && next) {
        window.location.hash = href.problem(next.id);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [next?.id]);

  if (!meta) return <div className="page">Unknown problem ID.</div>;
  if (!problems) return <div className="page loading">Loading…</div>;
  if (!problem) return <div className="page">Problem not found. <a href={href.subject(meta.id)}>Back to {meta.name}</a></div>;

  const solvedSet = new Set(
    problem.levels.filter((lv) => levelIsDone(prog, lv.id)).map((lv) => lv.id)
  );
  const status = problemStatus(problem, store);
  const section = meta.sections.find((s) => s.id === problem.section);

  const handleCheck = (inputs: Record<string, StudentInput>): CheckResult => {
    if (!currentLevel) return { verdict: 'invalid' };
    addAttempt(problem.id, currentLevel.id);
    const result = checkAnswer(currentLevel.answer, inputs);
    if (result.verdict === 'correct') {
      markLevel(problem.id, currentLevel.id, 'solved', currentLevel.boss ? 25 : 10);
      setBanner(`Correct! Exact value: ${currentLevel.answer.display}`);
    } else if (result.verdict === 'wrong') {
      recordWrong(problem.id, currentLevel.id);
    }
    return result;
  };

  const nav = (
    <div className="problem-nav">
      <button
        type="button"
        className="btn ghost"
        onClick={() => {
          markProblemSkipped(problem.id);
          if (next) window.location.hash = href.problem(next.id);
          else window.location.hash = href.subject(meta.id);
        }}
      >
        Skip problem
      </button>
      <div className="nav-spacer" />
      <a className={`btn ${!prev ? 'disabled' : ''}`} href={prev ? href.problem(prev.id) : undefined} aria-disabled={!prev}>
        ← Previous
      </a>
      <a className={`btn ${!next ? 'disabled' : ''}`} href={next ? href.problem(next.id) : undefined} aria-disabled={!next}>
        Next (N) →
      </a>
    </div>
  );

  return (
    <div className="page problem-page">
      <nav className="breadcrumb">
        <a href={href.home()}>Home</a> / <a href={href.subject(meta.id)}>{meta.name}</a> /{' '}
        <a href={href.section(meta.id, problem.section)}>{section?.name}</a>
      </nav>
      <header className="problem-header">
        <div className="problem-title-row">
          <h1>
            <span className="problem-number">#{problem.number}</span> {problem.title}
          </h1>
          <span className={`diff-chip diff-${problem.difficulty}`}>{problem.difficulty}</span>
          <button
            type="button"
            className={`icon-btn bookmark-btn ${store.bookmarks.includes(problem.id) ? 'active' : ''}`}
            aria-label="Bookmark this problem"
            title="Bookmark"
            onClick={() => toggleBookmark(problem.id)}
          >
            {store.bookmarks.includes(problem.id) ? '★' : '☆'}
          </button>
        </div>
        <div className="problem-statement">
          <TeX block>{problem.statement}</TeX>
        </div>
        {problem.given && (
          <table className="given-table">
            <tbody>
              {problem.given.map((g, i) => (
                <tr key={i}>
                  <td>
                    <TeX>{g.label}</TeX>
                  </td>
                  <td>{g.value}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {problem.assumptions && (
          <ul className="assumptions">
            {problem.assumptions.map((a, i) => (
              <li key={i}>
                <TeX>{a}</TeX>
              </li>
            ))}
          </ul>
        )}
      </header>

      {problem.visual && (
        <ProblemVisual visual={problem.visual} params={problem.params ?? {}} solved={solvedSet} />
      )}

      {nav}

      <div className="levels">
        {problem.levels.map((lv, i) =>
          levelIsDone(prog, lv.id) ? (
            <DoneLevel key={lv.id} problem={problem} level={lv} index={i} />
          ) : null
        )}
        {banner && <div className="banner-correct">{banner}</div>}
        {currentLevel ? (
          <div ref={currentRef}>
            <CurrentLevel
              key={currentLevel.id}
              level={currentLevel}
              index={currentIdx}
              hintStage={hintStage}
              onHint={() => setHintStage((s) => Math.min(2, s + 1))}
              onCheck={handleCheck}
              onReveal={() => markLevel(problem.id, currentLevel.id, 'revealed', 0)}
              onSkip={() => markLevel(problem.id, currentLevel.id, 'skipped', 0)}
            />
          </div>
        ) : (
          <div className="level-card complete">
            <h2>Problem complete {status === 'solved' ? '🎉' : ''}</h2>
            <p>
              Status: <StatusChip status={status} />
              {status !== 'solved' && ' — you can redo it any time; nothing is locked.'}
            </p>
            <div className="level-actions">
              <button type="button" className="btn" onClick={() => resetProblem(problem.id)}>
                Redo problem
              </button>
              {next && (
                <a className="btn primary" href={href.problem(next.id)}>
                  Next problem →
                </a>
              )}
            </div>
          </div>
        )}
      </div>

      {nav}

      <footer className="problem-footer">
        <span className="problem-id">ID: {problem.id}</span>
        <button type="button" className="btn ghost" onClick={() => printPaper([problem], `${meta.name} — ${problem.title}`)}>
          Print / PDF
        </button>
        <a
          href={`https://github.com/${REPO}/issues/new?title=${encodeURIComponent(
            `[${problem.id}] content issue`
          )}&body=${encodeURIComponent(`Problem ID: ${problem.id}\n\nWhat is wrong:\n`)}`}
          target="_blank"
          rel="noreferrer"
        >
          Report a mistake
        </a>
      </footer>
    </div>
  );
}