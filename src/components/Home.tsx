import { useRef, type CSSProperties } from 'react';
import { catalog } from '../data';
import { href } from '../lib/router';
import { useProgress, solvedCountForPrefix, exportProgress, importProgress } from '../lib/progress';

function continueTarget(subjectId: string, prefix: string, store: ReturnType<typeof useProgress>): string {
  const inProgress = Object.entries(store.problems).find(
    ([id, p]) =>
      id.startsWith(prefix + '-') &&
      !p.skipped &&
      p.totalLevels &&
      Object.values(p.levels).filter((l) => l.status).length > 0 &&
      Object.values(p.levels).filter((l) => l.status === 'solved').length < p.totalLevels
  );
  return inProgress ? href.problem(inProgress[0]) : href.subject(subjectId);
}

export function Home() {
  const store = useProgress();
  const fileRef = useRef<HTMLInputElement>(null);
  const totalSolved = catalog.subjects.reduce(
    (n, s) => n + solvedCountForPrefix(s.idPrefix, store),
    0
  );

  const doExport = () => {
    const blob = new Blob([exportProgress()], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'course-game-progress.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const doImport = (file: File) => {
    file.text().then((txt) => {
      if (!importProgress(txt)) alert('That file could not be read as progress.');
    });
  };

  return (
    <div className="page home">
      <section className="hero">
        <h1>Crack your exams, level by level.</h1>
        <p>
          Every problem is a scenario with 3–6 linked levels. Close answers count, hints are free,
          and nothing is ever locked. {totalSolved} problem{totalSolved === 1 ? '' : 's'} solved so far.
        </p>
      </section>
      <div className="subject-grid">
        {catalog.subjects.map((s) => {
          const solved = solvedCountForPrefix(s.idPrefix, store);
          return (
            <div key={s.id} className="subject-card" style={{ '--subj': s.color } as CSSProperties}>
              <div className="subject-card-head">
                <h2>
                  <a href={href.subject(s.id)}>{s.name}</a>
                </h2>
                <span className="subject-count">
                  {solved} / {s.target}
                </span>
              </div>
              <p className="subject-blurb">{s.blurb}</p>
              <div className="bar">
                <div className="bar-fill" style={{ width: `${(solved / s.target) * 100}%` }} />
              </div>
              <a className="btn primary" href={continueTarget(s.id, s.idPrefix, store)}>
                Continue →
              </a>
            </div>
          );
        })}
      </div>
      <section className="home-tools">
        <h2>Your progress</h2>
        <p>Saved on this device. Export a backup or import one from another device.</p>
        <div className="level-actions">
          <button type="button" className="btn" onClick={doExport}>
            Export progress
          </button>
          <button type="button" className="btn" onClick={() => fileRef.current?.click()}>
            Import progress
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="application/json"
            hidden
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) doImport(f);
              e.target.value = '';
            }}
          />
        </div>
        <p className="honest-note">
          Content is being added in verified rounds — see STATUS.md in the repo for exact counts.
        </p>
      </section>
    </div>
  );
}