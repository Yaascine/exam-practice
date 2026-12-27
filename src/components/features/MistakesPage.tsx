import { href } from '../../lib/router';
import { useProgress, dueMistakes, daysUntil } from '../../lib/progress';
import { useAllProblems } from './common';

const DAY = 86400000;

export function MistakesPage() {
  const problems = useAllProblems();
  const store = useProgress();
  if (!problems) return <div className="page loading">Loading…</div>;

  const byId = Object.fromEntries(problems.map((p) => [p.id, p]));
  const due = dueMistakes();
  const dueIds = new Set(due.map((m) => m.id));
  const entries = [...store.mistakes].sort((a, b) => a.ts - b.ts);

  return (
    <div className="page">
      <nav className="breadcrumb"><a href={href.home()}>Home</a> / Mistakes</nav>
      <h1>Mistakes & review</h1>
      <p className="honest-note">
        Wrong, revealed and skipped levels land here. They return for review after 1, 3 and 7 days;
        solving a problem cleanly graduates it.
      </p>
      {entries.length === 0 && <p className="honest-note">Nothing here yet — nice work.</p>}
      {due.length > 0 && (
        <div className="banner-correct" style={{ marginBottom: '0.8rem' }}>
          {due.length} item{due.length === 1 ? '' : 's'} due for review today.
        </div>
      )}
      <div className="problem-list">
        {entries.map((m, i) => {
          const p = byId[m.id];
          if (!p) return null;
          const ageDays = Math.floor((Date.now() - m.ts) / DAY);
          const isDue = dueIds.has(m.id);
          return (
            <div key={i} className="problem-row">
              <span className={`status-icon ${isDue ? 'st-helped' : 'st-skipped'}`}>{isDue ? '⏰' : '•'}</span>
              <span className="problem-row-title">
                <a href={href.problem(p.id)}>{p.title}</a>
                <span className="visual-note"> · {m.kind} · {ageDays}d ago · stage {m.stage + 1}/3</span>
              </span>
              <a className="btn" href={href.problem(p.id)}>{isDue ? 'Review now' : 'Redo'}</a>
            </div>
          );
        })}
      </div>
      <h2 style={{ marginTop: '1.4rem' }}>Exam countdown</h2>
      {store.examDates.length === 0 ? (
        <p className="honest-note">Add exam dates on the home page to see a daily target here.</p>
      ) : (
        <div className="problem-list">
          {store.examDates.map((e) => {
            const d = daysUntil(e.date);
            return (
              <div key={e.id} className="problem-row">
                <span className="problem-row-title">{e.label || e.subject}</span>
                <span className="visual-note">{e.date}</span>
                <span className={`diff-chip ${d < 3 ? 'diff-hard' : d < 7 ? 'diff-medium' : 'diff-easy'}`}>
                  {d < 0 ? 'past' : `${d} days`}
                </span>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}