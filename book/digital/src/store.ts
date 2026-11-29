import { createContext, useCallback, useContext, useSyncExternalStore } from 'react';

// 학습 기록은 이 기기의 브라우저에만 저장한다(로그인·서버 없음).
export interface Field { v?: string; status?: 'ok' | 'no' | 'self-ok' | 'self-no'; tries?: number; shown?: boolean }
export interface MarkRange { pid: string; s: number; e: number; mark: string }
interface State { fields: Record<string, Field>; marks: Record<string, MarkRange[]>; teacher: boolean; scale: number }

const KEY = 'literacy-book:v1';
const initial: State = { fields: {}, marks: {}, teacher: false, scale: 1 };

function load(): State {
  try {
    return { ...initial, ...JSON.parse(localStorage.getItem(KEY) || '{}') };
  } catch {
    return initial;
  }
}

let state = load();
const subs = new Set<() => void>();

export function update(fn: (s: State) => State) {
  state = fn(state);
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch {
    /* 저장 공간이 막혀 있어도 화면은 계속 동작한다 */
  }
  subs.forEach((f) => f());
}
const subscribe = (f: () => void) => {
  subs.add(f);
  return () => {
    subs.delete(f);
  };
};
export function useStore<T>(sel: (s: State) => T): T {
  return useSyncExternalStore(subscribe, () => sel(state));
}

const EMPTY: Field = {};
export function useField(key: string) {
  const f = useStore((s) => s.fields[key] ?? EMPTY);
  const set = useCallback(
    (p: Partial<Field>) => update((s) => ({ ...s, fields: { ...s.fields, [key]: { ...s.fields[key], ...p } } })),
    [key],
  );
  return [f, set] as const;
}

export function resetLesson(lessonId: string) {
  update((s) => ({
    ...s,
    fields: Object.fromEntries(Object.entries(s.fields).filter(([k]) => !k.startsWith(lessonId + ':'))),
    marks: Object.fromEntries(Object.entries(s.marks).filter(([k]) => k !== lessonId)),
  }));
}

export interface LessonCtxT { id: string; teacher: boolean; goPara: (n: number) => void }
export const LessonCtx = createContext<LessonCtxT>({ id: '', teacher: false, goPara: () => {} });
export const useLesson = () => useContext(LessonCtx);

export function speak(text: string) {
  if (!('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.lang = 'ko-KR';
  u.rate = 0.95;
  window.speechSynthesis.speak(u);
}
