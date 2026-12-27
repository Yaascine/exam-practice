import catalogJson from './catalog.json';
import type { Catalog, Problem, SubjectData, SubjectMeta } from '../lib/types';

export const catalog = catalogJson as Catalog;

export function subjectMeta(id: string): SubjectMeta | undefined {
  return catalog.subjects.find((s) => s.id === id);
}

export function subjectForProblem(problemId: string): SubjectMeta | undefined {
  const prefix = problemId.split('-')[0];
  return catalog.subjects.find((s) => s.idPrefix === prefix);
}

export function loadAll(): Promise<Problem[]> {
  return Promise.all(catalog.subjects.map((s) => loadSubject(s.id))).then((arr) => arr.flat());
}

const cache = new Map<string, Promise<Problem[]>>();

// Each subject's content is a separate chunk, loaded only when opened.
export function loadSubject(id: string): Promise<Problem[]> {
  if (!cache.has(id)) {
    cache.set(
      id,
      import(`./subjects/${id}.json`).then((m) => (m.default as SubjectData).problems)
    );
  }
  return cache.get(id)!;
}