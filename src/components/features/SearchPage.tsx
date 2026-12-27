import { useState } from 'react';
import { href } from '../../lib/router';
import { useProgress, problemStatus } from '../../lib/progress';
import { useAllProblems, ProblemRow } from './common';

export function SearchPage() {
  const problems = useAllProblems();
  const store = useProgress();
  const [q, setQ] = useState('');

  if (!problems) return <div className="page loading">Loading…</div>;

  const query = q.trim().toLowerCase();
  const results = query
    ? problems.filter(
        (p) =>
          p.title.toLowerCase().includes(query) ||
          p.statement.toLowerCase().includes(query) ||
          p.id.toLowerCase().includes(query)
      )
    : problems;

  const randomUnsolved = () => {
    const unsolved = problems.filter((p) => problemStatus(p, store) !== 'solved');
    if (unsolved.length === 0) return;
    const pick = unsolved[Math.floor(Math.random() * unsolved.length)];
    window.location.hash = href.problem(pick.id);
  };

  return (
    <div className="page">
      <nav className="breadcrumb"><a href={href.home()}>Home</a> / Search</nav>
      <h1>Search & discover</h1>
      <div className="filter-row">
        <input
          className="answer-text"
          type="search"
          placeholder="Search by title, topic or ID…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          aria-label="search problems"
        />
        <button type="button" className="btn primary" onClick={randomUnsolved}>🎲 Random unsolved</button>
        <a className="btn" href={href.bookmarks()}>★ Bookmarks</a>
      </div>
      <p className="honest-note">{results.length} problem{results.length === 1 ? '' : 's'}.</p>
      <div className="problem-list">
        {results.map((p) => <ProblemRow key={p.id} p={p} store={store} />)}
      </div>
    </div>
  );
}

export function BookmarksPage() {
  const problems = useAllProblems();
  const store = useProgress();
  if (!problems) return <div className="page loading">Loading…</div>;
  const marked = problems.filter((p) => store.bookmarks.includes(p.id));
  return (
    <div className="page">
      <nav className="breadcrumb"><a href={href.home()}>Home</a> / Bookmarks</nav>
      <h1>Bookmarked problems</h1>
      {marked.length === 0 ? (
        <p className="honest-note">No bookmarks yet. Tap the ☆ on any problem to save it here.</p>
      ) : (
        <div className="problem-list">{marked.map((p) => <ProblemRow key={p.id} p={p} store={store} />)}</div>
      )}
    </div>
  );
}