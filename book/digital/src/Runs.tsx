import type { ReactNode } from 'react';
import type { BlankT, OpenT, Run } from './types';
import { useField, useLesson } from './store';

/* ── 빈칸 자동 채점 ─────────────────────────────────────────────────────
   띄어쓰기·문장부호 차이는 봐주고, 원문자 숫자(➎, ⑤)는 5로 본다.
   허용 답(accept)에 없더라도 두 번 틀리면 예시 답을 보고 스스로 판정한다. */
const CIRCLED = '➊➋➌➍➎➏➐➑➒➓❶❷❸❹❺❻❼❽❾❿①②③④⑤⑥⑦⑧⑨⑩';
export function norm(s: string) {
  let out = '';
  for (const ch of s) {
    const i = CIRCLED.indexOf(ch);
    out += i >= 0 ? String((i % 10) + 1) : ch;
  }
  return out.replace(/[\s\p{P}\p{S}]/gu, '').toLowerCase();
}
export function grade(b: BlankT, value: string) {
  const n = norm(value);
  if (!n) return false;
  if (b.any_of) {
    const allowed = b.any_of.map(norm);
    const tokens = value.split(/[,\s]+/).map(norm).filter(Boolean);
    return tokens.length > 0 && tokens.every((t) => allowed.includes(t));
  }
  return b.accept.some((a) => {
    const na = norm(a);
    if (n === na) return true;
    if (/^\d+$/.test(n) && na.startsWith(n) && /^\d+\D+$/.test(na)) return true; // "5" ↔ "5문단"
    return na.length >= 2 && n.includes(na) && n.length <= na.length + 4; // "한 달쯤 전이다"
  });
}

function Blank({ b }: { b: BlankT }) {
  const { id, teacher } = useLesson();
  const [f, set] = useField(`${id}:${b.id}`);
  const width = `${Math.max(4, Math.min(b.answer.length * 1.05 + 1.5, 20))}em`;
  if (teacher) return <span className="blank is-answer" style={{ minWidth: width }}>{b.answer}</span>;

  const check = () => {
    const v = (f.v ?? '').trim();
    if (!v || f.status === 'ok' || f.status === 'self-ok') return;
    set(grade(b, v) ? { status: 'ok' } : { status: 'no', tries: (f.tries ?? 0) + 1 });
  };
  const state = f.status === 'ok' || f.status === 'self-ok' ? 'ok' : f.status === 'no' || f.status === 'self-no' ? 'no' : '';
  return (
    <span className={`blank ${state}`}>
      <input
        style={{ width }}
        value={f.v ?? ''}
        aria-label="빈칸"
        aria-invalid={state === 'no'}
        onChange={(e) => set({ v: e.target.value, status: undefined, shown: false })}
        onBlur={check}
        onKeyDown={(e) => e.key === 'Enter' && (e.target as HTMLInputElement).blur()}
      />
      {state === 'ok' && <span className="mark-ok" aria-label="맞았어요">✓</span>}
      {f.status === 'no' && !f.shown && (
        (f.tries ?? 0) >= 2
          ? <button className="link" onClick={() => set({ shown: true })}>예시 답 보기</button>
          : <span className="hint-no">다시 읽어 보세요</span>
      )}
      {f.shown && f.status !== 'ok' && (
        <span className="reveal">
          예시 답: <b>{b.answer}</b>
          {f.status === 'no' && (
            <>
              <button className="chip" onClick={() => set({ status: 'self-ok' })}>뜻이 같아요</button>
              <button className="chip" onClick={() => set({ status: 'self-no' })}>달라요</button>
            </>
          )}
        </span>
      )}
    </span>
  );
}

function Open({ o }: { o: OpenT }) {
  const { id, teacher } = useLesson();
  const [f, set] = useField(`${id}:${o.id}`);
  const v = f.v ?? '';
  const rows = Math.max(2, Math.ceil(o.answer.length / 34));
  return (
    <span className="open">
      {o.label && <span className="open-label">{o.label}</span>}
      {!teacher && (
        <textarea
          rows={rows}
          value={v}
          placeholder="내 생각을 문장으로 써 보세요."
          onChange={(e) => set({ v: e.target.value })}
        />
      )}
      {!teacher && !f.shown && (
        <button className="btn ghost" disabled={v.trim().length < 2} onClick={() => set({ shown: true })}>
          예시 답안과 비교하기
        </button>
      )}
      {(teacher || f.shown) && (
        <span className="exemplar">
          <b>예시 답안</b>
          <span>{o.answer}</span>
          {!teacher && (
            <span className="self-rate">
              내 답은
              <button className={`chip ${f.status === 'self-ok' ? 'on' : ''}`} onClick={() => set({ status: 'self-ok' })}>핵심이 들어 있어요</button>
              <button className={`chip ${f.status === 'self-no' ? 'on' : ''}`} onClick={() => set({ status: 'self-no' })}>보완할래요</button>
            </span>
          )}
        </span>
      )}
    </span>
  );
}

function RunView({ r }: { r: Run }) {
  const { goPara } = useLesson();
  if ('br' in r) return <br />;
  if ('ref' in r) {
    return (
      <button className="pref" title={`${r.ref}문단으로 가기`} onClick={() => goPara(r.ref)}>
        {r.ref}
      </button>
    );
  }
  if ('blank' in r) return <Blank b={r.blank} />;
  if ('open' in r) return <Open o={r.open} />;
  let el: ReactNode = r.t;
  if (r.mark) el = <span className={`mk-${r.mark}`}>{el}</span>;
  if (r.u) el = <u>{el}</u>;
  if (r.b) el = <b>{el}</b>;
  if (r.small) el = <span className="small">{el}</span>;
  return <>{el}</>;
}

export function Runs({ runs }: { runs: Run[] }) {
  return (
    <>
      {runs.map((r, i) => (
        <RunView key={i} r={r} />
      ))}
    </>
  );
}

export const plain = (runs: Run[]) => runs.map((r) => ('t' in r ? r.t : 'ref' in r ? `${r.ref}` : '')).join('');
