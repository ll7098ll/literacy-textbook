import { useEffect, useMemo, useState } from 'react';
import type { Lesson } from './types';
import { lessons, unitIndex } from './content';
import { BlockView, Check } from './Blocks';
import { LessonCtx, resetLesson, update, useField, useStore, type Field } from './store';

/* ── 진도 계산 ───────────────────────────────────────────────────────── */
function fieldIds(les: Lesson) {
  const ids: string[] = [];
  const walk = (o: unknown) => {
    if (Array.isArray(o)) o.forEach(walk);
    else if (o && typeof o === 'object') {
      const r = o as Record<string, unknown>;
      if (r.blank) ids.push((r.blank as { id: string }).id);
      else if (r.open) ids.push((r.open as { id: string }).id);
      else {
        if (r.type === 'sequence') ids.push(r.id as string);
        Object.values(r).forEach(walk);
      }
    }
  };
  walk(les.left);
  walk(les.activities);
  ids.push('seed', ...les.self_check.map((_, i) => `check:${i}`));
  return ids;
}
function progressOf(les: Lesson, fields: Record<string, Field>) {
  const ids = fieldIds(les);
  const done = ids.filter((k) => {
    const f = fields[`${les.id}:${k}`];
    return f && ((f.v ?? '').trim() !== '' || f.status);
  }).length;
  return { done, total: ids.length, pct: Math.round((done / ids.length) * 100) };
}

function useRoute() {
  const [hash, setHash] = useState(window.location.hash);
  useEffect(() => {
    const on = () => setHash(window.location.hash);
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  const m = hash.match(/^#\/l\/(\d+)/);
  return m ? Number(m[1]) : null;
}

export function App() {
  const lessonNo = useRoute();
  const teacher = useStore((s) => s.teacher);
  const scale = useStore((s) => s.scale);
  const [seedsOpen, setSeedsOpen] = useState(false);
  const lesson = lessonNo ? lessons[lessonNo] : undefined;
  useEffect(() => {
    document.documentElement.style.setProperty('--scale', String(scale));
  }, [scale]);
  const setScale = (d: number) => update((s) => ({ ...s, scale: Math.min(1.3, Math.max(0.85, +(s.scale + d).toFixed(2))) }));

  return (
    <div className={`app ${teacher ? 'teacher' : ''}`}>
      <header className="topbar">
        <a className="brand" href="#/">
          <span className="brand-mark">{unitIndex.unit.no}</span>
          <span>
            <b>읽고 생각하고 표현하고</b>
            <small>{unitIndex.unit.title}</small>
          </span>
        </a>
        <div className="top-actions">
          <button className="btn ghost" onClick={() => setSeedsOpen(true)}>씨앗 보관함</button>
          <div className="seg" role="group" aria-label="글자 크기">
            <button onClick={() => setScale(-0.05)} aria-label="글자 작게">가<sub>−</sub></button>
            <button onClick={() => setScale(0.05)} aria-label="글자 크게">가<sup>+</sup></button>
          </div>
          <label className="switch">
            <input type="checkbox" checked={teacher} onChange={(e) => update((s) => ({ ...s, teacher: e.target.checked }))} />
            <span>교사용 보기</span>
          </label>
        </div>
      </header>
      {lesson ? <LessonView key={lesson.id} lesson={lesson} teacher={teacher} /> : <Home />}
      {seedsOpen && <SeedDrawer onClose={() => setSeedsOpen(false)} />}
    </div>
  );
}

function Home() {
  const fields = useStore((s) => s.fields);
  return (
    <main className="home">
      <section className="hero">
        <div className="kicker">초등 6학년 문해력 교과서 · 디지털 시안</div>
        <h1>{unitIndex.unit.title}</h1>
        <p className="sub">{unitIndex.unit.subtitle}</p>
        <blockquote>{unitIndex.unit.essential_question}</blockquote>
      </section>
      <ol className="lesson-grid">
        {unitIndex.lessons.map((l) => {
          const les = lessons[l.no];
          const p = les ? progressOf(les, fields) : null;
          const body = (
            <>
              <span className="no">{l.no}</span>
              <span className="meta">{l.domain.replace(/^\d+\.\s*/, '')} · {l.layer}</span>
              <span className="title">{l.title}</span>
              {p ? (
                <span className="bar" aria-label={`진도 ${p.pct}%`}><i style={{ width: `${p.pct}%` }} /><em>{p.pct}%</em></span>
              ) : (
                <span className="soon">준비 중</span>
              )}
            </>
          );
          return (
            <li key={l.no}>
              {les ? <a className="lesson-card" href={`#/l/${l.no}`}>{body}</a> : <div className="lesson-card off">{body}</div>}
            </li>
          );
        })}
      </ol>
      <section className="extras">
        <h2>함께 보기</h2>
        <div className="extra-grid">
          <div className="extra">
            <b>종이책 조판 시안 (B5, 14쪽)</b>
            <p>같은 원고로 만든 인쇄용 PDF입니다. 교정용은 화면에서 실제 책 크기로 보고, 재단선 PDF는 인쇄소에 넘기는 형식입니다.</p>
            <div className="extra-links">
              {PDFS.map(([label, file]) => (
                <a key={file} href={`print/${encodeURIComponent(file)}`} target="_blank" rel="noreferrer">{label}</a>
              ))}
            </div>
          </div>
          <div className="extra">
            <b>기존 HTML 교과서 · 지도서 (80차시)</b>
            <p>5개 단원 전체를 펼침면으로 보는 이전 판입니다.</p>
            <div className="extra-links">
              <a href="textbooks/index.html">통합 포털 열기</a>
              <a href="https://github.com/ll7098ll/literacy-textbook" target="_blank" rel="noreferrer">GitHub 저장소</a>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

const PDFS: [string, string][] = [
  ['학생용 · 교정용', '문해력교과서_2단원_파일럿_학생용_교정용.pdf'],
  ['교사용 · 교정용', '문해력교과서_2단원_파일럿_교사용_교정용.pdf'],
  ['학생용 · 재단선', '문해력교과서_2단원_파일럿_학생용_재단선.pdf'],
  ['교사용 · 재단선', '문해력교과서_2단원_파일럿_교사용_재단선.pdf'],
];

function LessonView({ lesson, teacher }: { lesson: Lesson; teacher: boolean }) {
  const [tab, setTab] = useState(0);
  const fields = useStore((s) => s.fields);
  const p = useMemo(() => progressOf(lesson, fields), [lesson, fields]);
  const ctx = useMemo(
    () => ({
      id: lesson.id,
      teacher,
      goPara: (n: number) => {
        const el = document.getElementById(`para-${n}`);
        if (!el) return;
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        el.classList.remove('flash');
        void el.offsetWidth;
        el.classList.add('flash');
      },
    }),
    [lesson.id, teacher],
  );
  const tabs = [...lesson.activities.map((a) => `활동 ${a.no}`), '씨앗 · 점검'];
  const act = lesson.activities[tab];
  return (
    <LessonCtx.Provider value={ctx}>
      <main className="lesson">
        <div className="lesson-head">
          <div className="lesson-no">{lesson.lesson_no}<small>차시</small></div>
          <div className="lesson-title">
            <div className="crumb">{lesson.domain} · {lesson.layer} · {lesson.standards.map((s) => `[${s}]`).join(' ')}</div>
            <h1>{lesson.title}</h1>
            <p className="goal"><b>학습 목표</b>{lesson.goal}</p>
          </div>
          <div className="lesson-progress">
            <div className="ring" style={{ ['--p' as string]: p.pct }}><span>{p.pct}%</span></div>
            <small>{p.done}/{p.total}</small>
            <button className="link" onClick={() => window.confirm('이 차시에 쓴 답과 표시를 모두 지울까요?') && resetLesson(lesson.id)}>처음부터</button>
          </div>
        </div>

        <div className="panes">
          <section className="pane left" aria-label="읽기">
            {!lesson.left.some((b) => b.type === 'passage') && lesson.marking_legend.length > 0 && (
              <div className="legend">
                <b>표시 약속</b>
                {lesson.marking_legend.map((l) => (
                  <span key={l.mark}><span className={`mk-${l.mark}`}>{l.label}</span> {l.desc}</span>
                ))}
              </div>
            )}
            {lesson.left.map((b, i) => (
              <BlockView key={i} b={b} path={`L${i}`} legend={lesson.marking_legend} />
            ))}
          </section>

          <section className="pane right" aria-label="활동">
            {teacher && <TeacherPanel lesson={lesson} />}
            <div className="tabs" role="tablist">
              {tabs.map((t, i) => (
                <button key={t} role="tab" aria-selected={tab === i} className={tab === i ? 'on' : ''} onClick={() => setTab(i)}>{t}</button>
              ))}
            </div>
            {act ? (
              <div className="activity" key={act.no}>
                {tab > 0 && <div className="bridge">{lesson.bridges[tab - 1]}</div>}
                <div className="act-head">
                  <span className="act-step">{act.step}</span>
                  <h2>{act.title}</h2>
                </div>
                {act.blocks.map((b, i) => (
                  <BlockView key={i} b={b} path={`A${act.no}.${i}`} legend={lesson.marking_legend} />
                ))}
              </div>
            ) : (
              <WrapUp lesson={lesson} />
            )}
            <div className="pager">
              <button className="btn ghost" disabled={tab === 0} onClick={() => setTab(tab - 1)}>이전</button>
              <button className="btn" disabled={tab === tabs.length - 1} onClick={() => setTab(tab + 1)}>다음: {tabs[tab + 1] ?? ''}</button>
            </div>
          </section>
        </div>
      </main>
    </LessonCtx.Provider>
  );
}

function WrapUp({ lesson }: { lesson: Lesson }) {
  const [seed, setSeed] = useField(`${lesson.id}:seed`);
  const teacher = useStore((s) => s.teacher);
  const fields = useStore((s) => s.fields);
  const earlier = Object.values(lessons)
    .filter((l) => l.lesson_no < lesson.lesson_no && (fields[`${l.id}:seed`]?.v ?? '').trim())
    .sort((a, b) => a.lesson_no - b.lesson_no);
  return (
    <div className="activity">
      {earlier.length > 0 && (
        <div className="seed-recall">
          <b>앞 차시에서 모은 내 씨앗</b>
          {earlier.map((l) => (
            <p key={l.id}><span>{l.lesson_no}차시</span>{fields[`${l.id}:seed`]!.v}</p>
          ))}
        </div>
      )}
      <div className="seed">
        <div className="seed-head">
          <b>내 글 씨앗 보관함 · {lesson.lesson_no}차시 씨앗</b>
          <span className="to">{lesson.seed.transfer}</span>
        </div>
        <p>{lesson.seed.prompt}</p>
        <textarea rows={3} value={seed.v ?? ''} placeholder={lesson.seed.placeholder} onChange={(e) => setSeed({ v: e.target.value })} />
        {teacher && <p className="exemplar"><b>예시</b> {lesson.seed.answer}</p>}
        <small>여기 적은 씨앗은 쓰기 차시에서 다시 꺼내 씁니다.</small>
      </div>
      <div className="selfcheck">
        <b>스스로 점검하기</b>
        {lesson.self_check.map((c, i) => (
          <Check key={i} k={`check:${i}`}>{c}</Check>
        ))}
      </div>
    </div>
  );
}

function TeacherPanel({ lesson }: { lesson: Lesson }) {
  const t = lesson.teacher;
  return (
    <details className="teacher-panel">
      <summary>교사용 수업 흐름 · 판서 · 오개념</summary>
      <dl>
        <dt>판서 계획</dt><dd>{t.board_plan}</dd>
        <dt>도입 (5분)</dt><dd>{t.intro}</dd>
        <dt>시범 보이기 · 사고구술 대본</dt><dd>{t.think_aloud_script}</dd>
        <dt>함께 하기 · 발문</dt>
        <dd>
          {t.qa.map((q, i) => (
            <div className="qa" key={i}>
              <b>{q.qar_type}</b> {q.question}
              <div>기대 답: {q.expected_ans}</div>
              <div>되묻기: {q.reprompt}</div>
            </div>
          ))}
        </dd>
        <dt>스스로 하기 · 정리</dt><dd>{t.wrapup}</dd>
        <dt>오개념 처방</dt>
        <dd>
          {t.misconceptions.map((m, i) => (
            <div className="qa" key={i}><b>{m.error_case}</b><div>진단: {m.diagnosis}</div><div>처방: {m.prescription}</div></div>
          ))}
        </dd>
        <dt>수준별 지원</dt><dd>보충: {t.support}<br />심화: {t.extension}</dd>
        <dt>평가 기준</dt><dd>상: {t.rubric.high}<br />중: {t.rubric.mid}<br />하: {t.rubric.low}</dd>
      </dl>
    </details>
  );
}

function SeedDrawer({ onClose }: { onClose: () => void }) {
  const fields = useStore((s) => s.fields);
  const list = Object.values(lessons).sort((a, b) => a.lesson_no - b.lesson_no);
  return (
    <div className="drawer-back" onClick={onClose}>
      <aside className="drawer" role="dialog" aria-label="씨앗 보관함" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-head">
          <h2>내 글 씨앗 보관함</h2>
          <button className="btn ghost" onClick={onClose}>닫기</button>
        </div>
        <p className="drawer-note">읽기 차시에서 모은 글감과 표현입니다. 12~16차시 글쓰기에서 꺼내 씁니다.</p>
        {list.map((l) => {
          const v = (fields[`${l.id}:seed`]?.v ?? '').trim();
          return (
            <a className={`seed-row ${v ? '' : 'empty'}`} key={l.id} href={`#/l/${l.lesson_no}`} onClick={onClose}>
              <span className="no">{l.lesson_no}차시</span>
              <span className="to">{l.seed.transfer}</span>
              <span className="text">{v || '아직 씨앗을 심지 않았어요.'}</span>
            </a>
          );
        })}
      </aside>
    </div>
  );
}
