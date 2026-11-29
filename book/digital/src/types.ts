// book/content/<unit>/lNN.json 의 모양 (schema: book-lesson/1)
export interface BlankT { id: string; answer: string; accept: string[]; any_of?: string[] }
export interface OpenT { id: string; answer: string; label?: string }
export type TextRun = { t: string; b?: boolean; u?: boolean; small?: boolean; mark?: string };
export type Run = TextRun | { br: true } | { ref: number } | { blank: BlankT } | { open: OpenT };

export interface Note {
  kind: string;
  title?: string;
  grr?: string;
  steps?: { tag: string; runs: Run[] }[];
  items?: { title?: string; runs: Run[] }[];
  runs?: Run[];
}
export interface Paragraph { n?: number; runs: Run[] }
export interface PassageBlock {
  type: 'passage';
  heading?: string;
  sections: { paragraphs: Paragraph[]; notes: Note[] }[];
}
// 블록 종류가 많아 공통 필드만 고정하고 나머지는 렌더러에서 종류별로 읽는다.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type Block = { type: string; [k: string]: any };

export interface Legend { mark: string; label: string; desc: string }
export interface Activity { no: number; step: string; standards: string[]; title: string; blocks: Block[] }
export interface Lesson {
  id: string;
  unit: { no: number; title: string; subtitle: string; essential_question: string };
  lesson_no: number;
  of: number;
  layer: string;
  domain: string;
  title: string;
  standards: string[];
  goal: string;
  marking_legend: Legend[];
  left: Block[];
  activities: Activity[];
  bridges: string[];
  seed: { transfer: string; prompt: string; placeholder: string; answer: string };
  self_check: string[];
  teacher: {
    board_plan: string; intro: string; think_aloud_script: string; wrapup: string;
    qa: Record<string, string>[]; misconceptions: Record<string, string>[];
    support: string; extension: string; rubric: Record<string, string>;
  };
  counts: { blanks: number; opens: number; sequences: number };
}
export interface UnitIndex {
  unit: { no: number; title: string; subtitle: string; essential_question: string };
  lessons: { no: number; layer: string; domain: string; title: string; available: boolean }[];
}
