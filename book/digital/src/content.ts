import type { Lesson, UnitIndex } from './types';

// 원고 폴더에 lNN.json 이 생기면 자동으로 차시가 열린다.
const lessonFiles = import.meta.glob('../../content/unit2_narrative/l*.json', { eager: true, import: 'default' });
const indexFiles = import.meta.glob('../../content/unit2_narrative/index.json', { eager: true, import: 'default' });

export const unitIndex = Object.values(indexFiles)[0] as UnitIndex;
export const lessons: Record<number, Lesson> = {};
for (const mod of Object.values(lessonFiles)) {
  const les = mod as Lesson;
  lessons[les.lesson_no] = les;
}
