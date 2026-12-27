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

export interface MistakeEntry {
  id: string;
  levelId: string;
  ts: number;
  kind: 'wrong' | 'revealed' | 'skipped';
  stage: number;
}

export interface ExamDate {
  id: string;
  subject: string;
  date: string;
  label?: string;
}

export interface ProgressStore {
  problems: Record<string, ProblemProg>;
  xp: number;
  bookmarks: string[];
  mistakes: MistakeEntry[];
  examDates: ExamDate[];
  streak: { lastDay: string; count: number };
}

export type ProblemStatus = 'new' | 'progress' | 'solved' | 'helped' | 'skipped';

const KEY = 'course-game-progress-v1';
const DAY = 86400000;

function emptyStore(): ProgressStore {
  return { problems: {}, xp: 0, bookmarks: [], mistakes: [], examDates: [], streak: { lastDay: '', count: 0 } };
}

function normalise(parsed: Partial<ProgressStore>): ProgressStore {
  const base = emptyStore();
  return {
    problems: parsed.problems ?? base.problems,
    xp: typeof parsed.xp === 'number' ? parsed.xp : 0,
    bookmarks: parsed.bookmarks ?? [],
    mistakes: parsed.mistakes ?? [],
    examDates: parsed.examDates ?? [],
    streak: parsed.streak ?? base.streak
  };
}

function load(): ProgressStore {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && typeof parsed === 'object' && parsed.problems) return normalise(parsed);
    }
  } catch {
    // corrupted storage -> start fresh
  }
  return emptyStore();
}

export function todayStr(d = new Date()): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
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
  if (status === 'solved') {
    touchStreak();
    // Graduate any mistake entries for this problem once it is solved cleanly.
    state = { ...state, mistakes: state.mistakes.filter((m) => m.id !== id) };
  } else {
    const kind = status === 'revealed' ? 'revealed' : 'skipped';
    if (!state.mistakes.some((m) => m.id === id && m.levelId === levelId)) {
      state = { ...state, mistakes: [...state.mistakes, { id, levelId, ts: Date.now(), kind, stage: 0 }] };
    }
  }
  if (xp > 0) state = { ...state, xp: state.xp + xp };
  emit();
}

export function recordWrong(id: string, levelId: string) {
  if (!state.mistakes.some((m) => m.id === id && m.levelId === levelId && m.kind === 'wrong')) {
    state = { ...state, mistakes: [...state.mistakes, { id, levelId, ts: Date.now(), kind: 'wrong', stage: 0 }] };
    emit();
  }
}

export function touchStreak() {
  const today = todayStr();
  const yesterday = todayStr(new Date(Date.now() - DAY));
  const s = state.streak;
  if (s.lastDay === today) return;
  const count = s.lastDay === yesterday ? s.count + 1 : 1;
  state = { ...state, streak: { lastDay: today, count } };
}

export function toggleBookmark(id: string) {
  const has = state.bookmarks.includes(id);
  state = { ...state, bookmarks: has ? state.bookmarks.filter((b) => b !== id) : [...state.bookmarks, id] };
  emit();
}

/** Mistakes due for spaced review (1, 3, 7 days by stage). */
export function dueMistakes(now = Date.now()): MistakeEntry[] {
  const interval = [1, 3, 7];
  return state.mistakes.filter((m) => now - m.ts >= interval[Math.min(m.stage, 2)] * DAY);
}

export function advanceMistake(id: string, levelId: string) {
  state = {
    ...state,
    mistakes: state.mistakes
      .map((m) => (m.id === id && m.levelId === levelId ? { ...m, stage: m.stage + 1, ts: Date.now() } : m))
      .filter((m) => m.stage <= 2)
  };
  emit();
}

export function addExamDate(subject: string, date: string, label?: string) {
  state = { ...state, examDates: [...state.examDates, { id: `${subject}-${date}-${Date.now()}`, subject, date, label }] };
  emit();
}

export function removeExamDate(id: string) {
  state = { ...state, examDates: state.examDates.filter((e) => e.id !== id) };
  emit();
}

export function daysUntil(date: string): number {
  const target = new Date(date + 'T00:00:00');
  const now = new Date(todayStr() + 'T00:00:00');
  return Math.round((target.getTime() - now.getTime()) / DAY);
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
    state = normalise(parsed);
    emit();
    return true;
  } catch {
    return false;
  }
}