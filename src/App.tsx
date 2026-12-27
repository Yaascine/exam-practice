import { useEffect, useState } from 'react';
import { useRoute, href } from './lib/router';
import { useProgress } from './lib/progress';
import { Home } from './components/Home';
import { SubjectPage } from './components/SubjectPage';
import { SectionPage } from './components/SectionPage';
import { ProblemPage } from './components/ProblemPage';

function ThemeToggle() {
  const [theme, setTheme] = useState(document.documentElement.dataset.theme ?? 'light');
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem('cg-theme', theme);
  }, [theme]);
  return (
    <button
      type="button"
      className="icon-btn"
      aria-label="Toggle light/dark mode"
      onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
    >
      {theme === 'dark' ? '☀️' : '🌙'}
    </button>
  );
}

export default function App() {
  const route = useRoute();
  const store = useProgress();
  return (
    <div className="app">
      <header className="app-header">
        <a className="logo" href={href.home()}>
          ⚡ Course Game
        </a>
        <div className="header-right">
          <span className="xp-chip" title="Experience points">
            ✦ {store.xp} XP
          </span>
          <ThemeToggle />
        </div>
      </header>
      <main>
        {route.page === 'home' && <Home />}
        {route.page === 'subject' && <SubjectPage subjectId={route.subject} />}
        {route.page === 'section' && <SectionPage subjectId={route.subject} sectionId={route.section} />}
        {route.page === 'problem' && <ProblemPage problemId={route.problem} />}
      </main>
      <footer className="app-footer">
        Original problems · every answer verified by code · works offline after the first visit
      </footer>
    </div>
  );
}