import { useEffect, useState } from 'react';

export type Route =
  | { page: 'home' }
  | { page: 'subject'; subject: string }
  | { page: 'section'; subject: string; section: string }
  | { page: 'problem'; problem: string }
  | { page: 'grid'; subject: string }
  | { page: 'search' }
  | { page: 'bookmarks' }
  | { page: 'mistakes' }
  | { page: 'exam' }
  | { page: 'tools' };

export function parseHash(hash: string): Route {
  const parts = hash.replace(/^#\/?/, '').split('/').filter(Boolean);
  if (parts[0] === 's' && parts[1]) {
    if (parts[2]) return { page: 'section', subject: parts[1], section: parts[2] };
    return { page: 'subject', subject: parts[1] };
  }
  if (parts[0] === 'p' && parts[1]) return { page: 'problem', problem: parts[1] };
  if (parts[0] === 'grid' && parts[1]) return { page: 'grid', subject: parts[1] };
  if (parts[0] === 'search') return { page: 'search' };
  if (parts[0] === 'bookmarks') return { page: 'bookmarks' };
  if (parts[0] === 'mistakes') return { page: 'mistakes' };
  if (parts[0] === 'exam') return { page: 'exam' };
  if (parts[0] === 'tools') return { page: 'tools' };
  return { page: 'home' };
}

export function useRoute(): Route {
  const [hash, setHash] = useState(window.location.hash);
  useEffect(() => {
    const onChange = () => {
      setHash(window.location.hash);
      window.scrollTo(0, 0);
    };
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, []);
  return parseHash(hash);
}

export const href = {
  home: () => '#/',
  subject: (id: string) => `#/s/${id}`,
  section: (subject: string, section: string) => `#/s/${subject}/${section}`,
  problem: (id: string) => `#/p/${id}`,
  grid: (subject: string) => `#/grid/${subject}`,
  search: () => '#/search',
  bookmarks: () => '#/bookmarks',
  mistakes: () => '#/mistakes',
  exam: () => '#/exam',
  tools: () => '#/tools'
};