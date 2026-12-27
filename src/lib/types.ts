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

export interface BooleanAnswer {
  type: 'boolean';
  expr: string;
  variables?: string[];
  display: string;
  minimal?: boolean;
  literals?: number;
}

export interface ExpressionAnswer {
  type: 'expression';
  expr: string;
  variables?: string[];
  domain?: Record<string, [number, number]>;
  rel?: number;
  display: string;
}

export interface SequenceAnswer {
  type: 'sequence';
  values: string[];
  alternatives?: string[][];
  caseSensitive?: boolean;
  display: string;
}

export interface ComplexityAnswer {
  type: 'complexity';
  value: string;
  display: string;
}

export type PartAnswer = (DecimalAnswer | IntegerAnswer | ChoiceAnswer | ExpressionAnswer) & {
  key: string;
  label: string;
};

export interface MultiAnswer {
  type: 'multi';
  parts: PartAnswer[];
  display: string;
}

export interface VectorAnswer {
  type: 'vector';
  components: PartAnswer[];
  display: string;
}

export type AnswerSpec =
  | DecimalAnswer
  | IntegerAnswer
  | ChoiceAnswer
  | MultiAnswer
  | BooleanAnswer
  | ExpressionAnswer
  | SequenceAnswer
  | ComplexityAnswer
  | VectorAnswer;

export interface Level {
  id: string;
  question: string;
  answer: AnswerSpec;
  hint: string;
  hint2: string;
  solution: string;
  boss?: boolean;
}

export type Visual =
  | { type: 'circuit'; circuit: string; [k: string]: unknown }
  | { type: 'dld'; kind: string; [k: string]: unknown }
  | { type: 'calculus'; kind: string; [k: string]: unknown }
  | { type: 'dsa'; kind: string; [k: string]: unknown }
  | { type: 'ai'; kind: string; [k: string]: unknown };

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
  visual?: Visual;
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