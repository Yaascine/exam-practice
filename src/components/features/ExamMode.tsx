import { useEffect, useMemo, useState } from 'react';
import type { AnswerSpec, Level, Problem } from '../../lib/types';
import { catalog, loadSubject, subjectMeta } from '../../data';
import { href } from '../../lib/router';
import { checkAnswer, type StudentInput } from '../../lib/answer/checker';
import { AnswerInput } from '../AnswerInput';
import { TeX } from '../TeX';
import { printPaper } from '../../lib/print';

type Single = Exclude<AnswerSpec, { type: 'multi' } | { type: 'vector' }>;
function levelParts(level: Level): { spec: Single; key: string; label: string }[] {
  if (level.answer.type === 'multi') return level.answer.parts.map((p) => ({ spec: p, key: p.key, label: p.label }));
  if (level.answer.type === 'vector') return level.answer.components.map((p) => ({ spec: p, key: p.key, label: p.label }));
  return [{ spec: level.answer, key: 'main', label: '' }];
}

export function ExamMode() {
  const [subject, setSubject] = useState(catalog.subjects[0].id);
  const [sections, setSections] = useState<Set<string>>(new Set());
  const [length, setLength] = useState(5);
  const [minutes, setMinutes] = useState(30);
  const [paper, setPaper] = useState<Problem[] | null>(null);
  const [inputs, setInputs] = useState<Record<string, StudentInput>>({});
  const [submitted, setSubmitted] = useState(false);
  const [secondsLeft, setSecondsLeft] = useState(0);

  const meta = subjectMeta(subject)!;

  const start = async () => {
    const problems = await loadSubject(subject);
    const pool = problems.filter((p) => sections.size === 0 || sections.has(p.section));
    const shuffled = [...pool].sort(() => Math.random() - 0.5).slice(0, Math.min(length, pool.length));
    if (shuffled.length === 0) return;
    setPaper(shuffled);
    setInputs({});
    setSubmitted(false);
    setSecondsLeft(minutes * 60);
  };

  useEffect(() => {
    if (!paper || submitted) return;
    if (secondsLeft <= 0) {
      setSubmitted(true);
      return;
    }
    const t = setTimeout(() => setSecondsLeft((s) => s - 1), 1000);
    return () => clearTimeout(t);
  }, [paper, submitted, secondsLeft]);

  const results = useMemo(() => {
    if (!paper || !submitted) return null;
    let correct = 0;
    let total = 0;
    const bySection: Record<string, { correct: number; total: number }> = {};
    const detail: { p: Problem; level: Level; ok: boolean }[] = [];
    for (const p of paper) {
      bySection[p.section] ??= { correct: 0, total: 0 };
      for (const lv of p.levels) {
        const parts = levelParts(lv);
        const ins: Record<string, StudentInput> = {};
        parts.forEach((pt) => {
          ins[pt.key] = inputs[`${p.id}|${lv.id}|${pt.key}`] ?? { text: '', prefix: 'none' };
        });
        const r = checkAnswer(lv.answer, ins);
        const ok = r.verdict === 'correct';
        total++;
        bySection[p.section].total++;
        if (ok) {
          correct++;
          bySection[p.section].correct++;
        }
        detail.push({ p, level: lv, ok });
      }
    }
    return { correct, total, bySection, detail };
  }, [paper, submitted, inputs]);

  if (!paper) {
    return (
      <div className="page">
        <nav className="breadcrumb"><a href={href.home()}>Home</a> / Exam Paper</nav>
        <h1>Exam Paper mode</h1>
        <p className="honest-note">A real paper: no hints, answers checked only at the end, marks per part, then full solutions and a weak-section breakdown.</p>
        <div className="exam-setup">
          <label>Subject
            <select value={subject} onChange={(e) => { setSubject(e.target.value); setSections(new Set()); }}>
              {catalog.subjects.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </label>
          <fieldset>
            <legend>Sections (none = all)</legend>
            {meta.sections.map((s) => (
              <label key={s.id} className="check-label">
                <input
                  type="checkbox"
                  checked={sections.has(s.id)}
                  onChange={() => setSections((prev) => { const n = new Set(prev); n.has(s.id) ? n.delete(s.id) : n.add(s.id); return n; })}
                />
                {s.name}
              </label>
            ))}
          </fieldset>
          <label>Number of problems
            <input type="number" min={1} max={20} value={length} onChange={(e) => setLength(Number(e.target.value))} />
          </label>
          <label>Time (minutes)
            <input type="number" min={1} max={180} value={minutes} onChange={(e) => setMinutes(Number(e.target.value))} />
          </label>
          <button type="button" className="btn primary" onClick={start}>Start paper</button>
        </div>
      </div>
    );
  }

  const mm = String(Math.floor(secondsLeft / 60)).padStart(2, '0');
  const ss = String(secondsLeft % 60).padStart(2, '0');

  return (
    <div className="page exam-page">
      <div className="exam-bar">
        <strong>{meta.name} — Exam Paper</strong>
        {!submitted && <span className={`timer ${secondsLeft < 60 ? 'low' : ''}`}>⏱ {mm}:{ss}</span>}
        {!submitted && <button type="button" className="btn primary" onClick={() => setSubmitted(true)}>Submit paper</button>}
        {submitted && <button type="button" className="btn" onClick={() => printPaper(paper, `${meta.name} — Exam Paper`)}>Print / PDF</button>}
        {submitted && <button type="button" className="btn" onClick={() => setPaper(null)}>New paper</button>}
      </div>

      {submitted && results && (
        <div className="exam-result">
          <h2>Score: {results.correct} / {results.total} ({Math.round((results.correct / results.total) * 100)}%)</h2>
          <div className="breakdown">
            {Object.entries(results.bySection).map(([sid, r]) => (
              <div key={sid} className="problem-row">
                <span className="problem-row-title">{meta.sections.find((s) => s.id === sid)?.name}</span>
                <span className={`diff-chip ${r.correct === r.total ? 'diff-easy' : r.correct === 0 ? 'diff-hard' : 'diff-medium'}`}>
                  {r.correct}/{r.total}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {paper.map((p, idx) => (
        <div key={p.id} className="exam-problem">
          <h3>{idx + 1}. {p.title}</h3>
          <TeX block>{p.statement}</TeX>
          {p.levels.map((lv, j) => {
            const parts = levelParts(lv);
            const res = results?.detail.find((d) => d.p.id === p.id && d.level.id === lv.id);
            return (
              <div key={lv.id} className="exam-part">
                <div className="level-q"><b>{idx + 1}.{j + 1}</b> <TeX>{lv.question}</TeX>
                  {submitted && res && <span className={`status-chip ${res.ok ? 'st-solved' : 'st-helped'}`}>{res.ok ? '✓' : '✗'} {lv.answer.display}</span>}
                </div>
                {parts.map((pt) => (
                  <AnswerInput
                    key={pt.key}
                    spec={pt.spec}
                    label={parts.length > 1 ? pt.label : undefined}
                    disabled={submitted}
                    input={inputs[`${p.id}|${lv.id}|${pt.key}`] ?? { text: '', prefix: 'none' }}
                    onChange={(inp) => setInputs((prev) => ({ ...prev, [`${p.id}|${lv.id}|${pt.key}`]: inp }))}
                  />
                ))}
                {submitted && (
                  <details className="solution-details"><summary>Solution</summary><div className="solution"><TeX block>{lv.solution}</TeX></div></details>
                )}
              </div>
            );
          })}
        </div>
      ))}
      {!submitted && <button type="button" className="btn primary" onClick={() => setSubmitted(true)}>Submit paper</button>}
    </div>
  );
}