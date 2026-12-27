export type Difficulty = 'easy' | 'medium' | 'hard';

export interface NumericMistake {
  value: number;
  rel?: number;
  message: string;
}

export interface DecimalAnswer {
  type: 'decimal';
  value: number;
  unit?: string;
  rel?: number;
  abs?: number;
  display: string;
  mistakes?: NumericMistake[];
}

export interface IntegerAnswer {
  type: 'integer';
  value: number;
  display: string;
  width?: number;
}

export interface ChoiceAnswer {
  type: 'choice';
  value: string;
  options: string[];
  display: string;
}

export type PartAnswer = (DecimalAnswer | IntegerAnswer | ChoiceAnswer) & {
  key: string;
  label: string;
};

export interface MultiAnswer {
  type: 'multi';
  parts: PartAnswer[];
  display: string;
}

export type AnswerSpec = DecimalAnswer | IntegerAnswer | ChoiceAnswer | MultiAnswer;

export interface Level {
  id: string;
  question: string;
  answer: AnswerSpec;
  hint: string;
  hint2: string;
  solution: string;
  boss?: boolean;
}

export interface Problem {
  id: string;
  subject: string;
  section: string;
  number: number;
  title: string;
  difficulty: Difficulty;
  statement: string;
  given?: { label: string; value: string }[];
  assumptions?: string[];
  params?: Record<string, number>;
  visual?: { type: 'circuit'; circuit: string };
  levels: Level[];
}

export interface SubjectData {
  problems: Problem[];
}

export interface SectionMeta {
  id: string;
  name: string;
  target: number;
}

export interface SubjectMeta {
  id: string;
  idPrefix: string;
  name: string;
  short: string;
  color: string;
  blurb: string;
  target: number;
  sections: SectionMeta[];
}

export interface Catalog {
  semesters: { id: string; name: string; subjects: string[] }[];
  subjects: SubjectMeta[];
}