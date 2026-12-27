import { useSyncExternalStore } from 'react';
import type { Problem } from './types';

export type LevelStatus = 'solved' | 'skipped' | 'revealed';

export interface LevelProg {
  status?: LevelStatus;
  attempts: number;
}

export interface ProblemProg {
  levels: Record<string, LevelProg>;
  totalLevels?: number;
  skipped?: boolean;
  visited?: boolean;
}

export interface ProgressStore {
  problems: Record<string, ProblemProg>;
  xp: number;
}

export type ProblemStatus = 'new' | 'progress' | 'solved' | 'helped' | 'skipped';

const KEY = 'course-game-progress-v1';

function load(): ProgressStore {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && typeof parsed === 'object' && parsed.problems) return parsed;
    }
  } catch {
    // corrupted storage -> start fresh
  }
  return { problems: {}, xp: 0 };
}

let state = load();
const listeners = new Set<() => void>();

function emit() {
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch {
    // storage full/unavailable: keep in-memory state
  }
  listeners.forEach((l) => l());
}

function subscribe(l: () => void) {
  listeners.add(l);
  return () => listeners.delete(l);
}

export function useProgress(): ProgressStore {
  return useSyncExternalStore(subscribe, () => state);
}

export function getProgress(): ProgressStore {
  return state;
}

function mutateProblem(id: string, fn: (p: ProblemProg) => void) {
  const prev = state.problems[id] ?? { levels: {} };
  const next: ProblemProg = { ...prev, levels: { ...prev.levels } };
  fn(next);
  state = { ...state, problems: { ...state.problems, [id]: next } };
  emit();
}

export function markVisited(id: string, totalLevels: number) {
  mutateProblem(id, (p) => {
    p.visited = true;
    p.totalLevels = totalLevels;
  });
}

export function addAttempt(id: string, levelId: string) {
  mutateProblem(id, (p) => {
    const lv = p.levels[levelId] ?? { attempts: 0 };
    p.levels[levelId] = { ...lv, attempts: lv.attempts + 1 };
  });
}

export function markLevel(id: string, levelId: string, status: LevelStatus, xp: number) {
  mutateProblem(id, (p) => {
    const attempts = p.levels[levelId]?.attempts ?? 0;
    p.levels[levelId] = { status, attempts };
    p.skipped = false;
  });
  if (xp > 0) {
    state = { ...state, xp: state.xp + xp };
    emit();
  }
}

export function markProblemSkipped(id: string) {
  mutateProblem(id, (p) => {
    p.skipped = true;
  });
}

export function resetProblem(id: string) {
  state = {
    ...state,
    problems: Object.fromEntries(Object.entries(state.problems).filter(([k]) => k !== id))
  };
  emit();
}

export function problemStatus(prob: Problem, store: ProgressStore): ProblemStatus {
  const p = store.problems[prob.id];
  if (!p) return 'new';
  if (p.skipped) return 'skipped';
  const statuses = prob.levels.map((lv) => p.levels[lv.id]?.status);
  const done = statuses.filter(Boolean).length;
  if (done === 0) return p.visited ? 'progress' : 'new';
  if (done < prob.levels.length) return 'progress';
  return statuses.every((s) => s === 'solved') ? 'solved' : 'helped';
}

export function levelIsDone(p: ProblemProg | undefined, levelId: string): boolean {
  return !!p?.levels[levelId]?.status;
}

/** Count fully-solved problems from the store alone (no content load needed). */
export function solvedCountForPrefix(prefix: string, store: ProgressStore): number {
  return Object.entries(store.problems).filter(([id, p]) => {
    if (!id.startsWith(prefix + '-') || p.skipped || !p.totalLevels) return false;
    const solved = Object.values(p.levels).filter((l) => l.status === 'solved').length;
    return solved === p.totalLevels;
  }).length;
}

export function exportProgress(): string {
  return JSON.stringify(state, null, 2);
}

export function importProgress(json: string): boolean {
  try {
    const parsed = JSON.parse(json);
    if (!parsed || typeof parsed !== 'object' || typeof parsed.problems !== 'object') return false;
    state = { problems: parsed.problems ?? {}, xp: typeof parsed.xp === 'number' ? parsed.xp : 0 };
    emit();
    return true;
  } catch {
    return false;
  }
}