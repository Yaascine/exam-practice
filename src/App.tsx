import { useEffect, useState } from 'react';
import { useRoute, href } from './lib/router';
import { useProgress } from './lib/progress';
import { Home } from './components/Home';
import { SubjectPage } from './components/SubjectPage';
import { SectionPage } from './components/SectionPage';
import { ProblemPage } from './components/ProblemPage';
import { GridPage } from './components/features/GridPage';
import { SearchPage, BookmarksPage } from './components/features/SearchPage';
import { MistakesPage } from './components/features/MistakesPage';
import { ExamMode } from './components/features/ExamMode';
import { ToolsPage } from './components/features/ToolsPage';

function ThemeToggle() {
  const [theme, setTheme] = useState(document.documentElement.dataset.theme ?? 'light');
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem('cg-theme', theme);
  }, [theme]);
  return (
    <button type="button" className="icon-btn" aria-label="Toggle light/dark mode" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>
      {theme === 'dark' ? '☀️' : '🌙'}
    </button>
  );
}

const NAV = [
  ['Home', href.home()],
  ['Search', href.search()],
  ['Bookmarks', href.bookmarks()],
  ['Mistakes', href.mistakes()],
  ['Exam', href.exam()],
  ['Tools', href.tools()]
] as const;

export default function App() {
  const route = useRoute();
  const store = useProgress();
  return (
    <div className="app">
      <header className="app-header">
        <a className="logo" href={href.home()}>⚡ Course Game</a>
        <div className="header-right">
          {store.streak.count > 0 && <span className="xp-chip streak" title="Daily streak">🔥 {store.streak.count}</span>}
          <span className="xp-chip" title="Experience points">✦ {store.xp} XP</span>
          <ThemeToggle />
        </div>
      </header>
      <nav className="app-nav">
        {NAV.map(([label, h]) => <a key={label} href={h}>{label}</a>)}
      </nav>
      <main>
        {route.page === 'home' && <Home />}
        {route.page === 'subject' && <SubjectPage subjectId={route.subject} />}
        {route.page === 'section' && <SectionPage subjectId={route.subject} sectionId={route.section} />}
        {route.page === 'problem' && <ProblemPage problemId={route.problem} />}
        {route.page === 'grid' && <GridPage subjectId={route.subject} />}
        {route.page === 'search' && <SearchPage />}
        {route.page === 'bookmarks' && <BookmarksPage />}
        {route.page === 'mistakes' && <MistakesPage />}
        {route.page === 'exam' && <ExamMode />}
        {route.page === 'tools' && <ToolsPage />}
      </main>
      <footer className="app-footer">Original problems · every answer verified by code · works offline after the first visit</footer>
    </div>
  );
}