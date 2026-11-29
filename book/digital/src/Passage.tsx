import { useEffect, useMemo, useRef, useState } from 'react';
import type { Legend, Note, PassageBlock } from './types';
import { Runs, plain } from './Runs';
import { speak, update, useLesson, useStore, type MarkRange } from './store';

const NO_MARKS: MarkRange[] = [];
const overlap = (a: { s: number; e: number }, b: { s: number; e: number }) => Math.max(0, Math.min(a.e, b.e) - Math.max(a.s, b.s));

function caretAt(x: number, y: number): { node: Node; offset: number } | null {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const d = document as any;
  if (d.caretPositionFromPoint) {
    const p = d.caretPositionFromPoint(x, y);
    return p ? { node: p.offsetNode, offset: p.offset } : null;
  }
  if (d.caretRangeFromPoint) {
    const r = d.caretRangeFromPoint(x, y);
    return r ? { node: r.startContainer, offset: r.startOffset } : null;
  }
  return null;
}

/** 지문: 학생이 '표시하며 읽기 약속'대로 직접 표시하고, 모범 표시와 견주어 본다. */
export function Passage({ block, legend }: { block: PassageBlock; legend: Legend[] }) {
  const { id, teacher } = useLesson();
  const marks = useStore((s) => s.marks[id] ?? NO_MARKS);
  const [tool, setTool] = useState<string | null>(legend[0]?.mark ?? null);
  const [compare, setCompare] = useState(false);
  const [notice, setNotice] = useState('');
  const box = useRef<HTMLDivElement>(null);
  const pointerDown = useRef(false);

  // 문단마다 글자열과 모범 표시 구간을 뽑아 둔다
  const paras = useMemo(() => {
    const out: Record<string, { text: string; model: MarkRange[] }> = {};
    block.sections.forEach((sec, si) =>
      sec.paragraphs.forEach((p, pi) => {
        const pid = `${si}-${pi}`;
        let text = '';
        const model: MarkRange[] = [];
        for (const r of p.runs) {
          if ('t' in r) {
            if (r.mark) model.push({ pid, s: text.length, e: text.length + r.t.length, mark: r.mark });
            text += r.t;
          } else if ('ref' in r) text += `(${r.ref})`;
        }
        out[pid] = { text, model };
      }),
    );
    return out;
  }, [block]);

  const score = useMemo(() => {
    const res: Record<string, { found: number; total: number }> = {};
    const hit = new Set<MarkRange>();
    for (const l of legend) res[l.mark] = { found: 0, total: 0 };
    for (const p of Object.values(paras)) {
      for (const m of p.model) {
        if (!res[m.mark]) continue;
        res[m.mark].total++;
        const ok = marks.some((r) => r.pid === m.pid && r.mark === m.mark && overlap(r, m) >= (m.e - m.s) / 2);
        if (ok) {
          res[m.mark].found++;
          hit.add(m);
        }
      }
    }
    return { res, hit };
  }, [paras, marks, legend]);

  const setMarks = (fn: (m: MarkRange[]) => MarkRange[]) =>
    update((s) => ({ ...s, marks: { ...s.marks, [id]: fn(s.marks[id] ?? []) } }));

  const apply = (pid: string, s: number, e: number, toggle: boolean) => {
    if (!tool) return;
    const text = paras[pid].text;
    while (s < e && /[\s“”‘’"'.,!?…]/.test(text[s])) s++;
    while (e > s && /[\s“”‘’"'.,!?…]/.test(text[e - 1])) e--;
    if (e <= s) return;
    const range = { pid, s, e };
    setMarks((m) => {
      if (tool === 'erase') return m.filter((r) => !(r.pid === pid && overlap(r, range) > 0));
      const same = m.filter((r) => r.pid === pid && r.mark === tool && overlap(r, range) > 0);
      if (toggle && same.length) return m.filter((r) => !same.includes(r));
      return [...m.filter((r) => !same.includes(r)), { pid, s: Math.min(s, ...same.map((r) => r.s)), e: Math.max(e, ...same.map((r) => r.e)), mark: tool }];
    });
  };

  const locate = (node: Node | null, offset: number) => {
    if (!node) return null;
    const el = (node.nodeType === Node.TEXT_NODE ? node.parentElement : (node as Element))?.closest<HTMLElement>('[data-s]');
    const para = el?.closest<HTMLElement>('[data-pid]');
    if (!el || !para) return null;
    return { pid: para.dataset.pid!, o: Number(el.dataset.s) + (node.nodeType === Node.TEXT_NODE ? offset : 0) };
  };

  const applySelection = () => {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !box.current?.contains(sel.anchorNode)) return false;
    const a = locate(sel.anchorNode, sel.anchorOffset);
    const f = locate(sel.focusNode, sel.focusOffset);
    sel.removeAllRanges();
    if (!a || !f || a.pid !== f.pid) {
      setNotice('한 문단 안에서 끌어서 표시해 주세요.');
      return true;
    }
    setNotice('');
    apply(a.pid, Math.min(a.o, f.o), Math.max(a.o, f.o), false);
    return true;
  };

  const onPointerUp = (ev: React.PointerEvent) => {
    pointerDown.current = false;
    if (!tool || teacher) return;
    const { clientX: x, clientY: y } = ev;
    window.setTimeout(() => {
      if (applySelection()) return;
      const pos = caretAt(x, y); // 끌지 않고 누르면 그 낱말(어절)에 표시
      const loc = pos && locate(pos.node, pos.offset);
      if (!loc) return;
      const text = paras[loc.pid].text;
      let o = Math.min(loc.o, text.length - 1);
      if (/\s/.test(text[o]) && o > 0) o--;
      if (/\s/.test(text[o])) return;
      let s = o;
      let e = o;
      while (s > 0 && !/\s/.test(text[s - 1])) s--;
      while (e < text.length && !/\s/.test(text[e])) e++;
      setNotice('');
      apply(loc.pid, s, e, true);
    }, 0);
  };

  // 터치 기기에서는 길게 눌러 고른 뒤 손을 떼는 순간을 알 수 없어, 선택이 멈추면 표시한다
  useEffect(() => {
    if (!tool || teacher) return;
    let timer = 0;
    const onChange = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(() => {
        if (!pointerDown.current) applySelection();
      }, 700);
    };
    document.addEventListener('selectionchange', onChange);
    return () => {
      document.removeEventListener('selectionchange', onChange);
      window.clearTimeout(timer);
    };
  });

  const showModel = teacher || compare;
  const renderPara = (pid: string) => {
    const { text, model } = paras[pid];
    const mine = teacher ? [] : marks.filter((r) => r.pid === pid);
    // 학생 비교 화면에서는 아직 못 찾은 모범 표시만 겹친다(찾은 것은 내 표시 그대로 둔다)
    const shownModel = !showModel ? [] : teacher ? model : model.filter((r) => !score.hit.has(r));
    const cuts = new Set([0, text.length]);
    [...mine, ...shownModel].forEach((r) => {
      cuts.add(r.s);
      cuts.add(r.e);
    });
    const pts = [...cuts].sort((a, b) => a - b);
    return pts.slice(0, -1).map((s, i) => {
      const e = pts[i + 1];
      const cls: string[] = [];
      mine.filter((r) => r.s <= s && r.e >= e).forEach((r) => cls.push(`mk-${r.mark}`));
      shownModel.filter((r) => r.s <= s && r.e >= e).forEach((r) => {
        if (teacher) cls.push(`mk-${r.mark}`);
        else if (!score.hit.has(r)) cls.push('model-missed', `model-${r.mark}`);
      });
      return (
        <span key={s} data-s={s} className={cls.join(' ') || undefined}>
          {text.slice(s, e)}
        </span>
      );
    });
  };

  return (
    <div className="passage">
      <div className="passage-bar">
        <div className="bar-title">{block.heading}</div>
        {!teacher && (
          <>
            <div className="tools" role="toolbar" aria-label="표시하며 읽기 도구">
              {legend.map((l) => (
                <button key={l.mark} className={`tool ${tool === l.mark ? 'on' : ''}`} aria-pressed={tool === l.mark} onClick={() => setTool(l.mark)}>
                  <span className={`mk-${l.mark}`}>{l.label}</span>
                  <small>{l.desc}</small>
                  {compare && <em>{score.res[l.mark].found}/{score.res[l.mark].total}</em>}
                </button>
              ))}
              <button className={`tool ${tool === 'erase' ? 'on' : ''}`} aria-pressed={tool === 'erase'} onClick={() => setTool('erase')}>
                <span>지우개</span>
              </button>
            </div>
            <div className="bar-actions">
              <span className="bar-hint">{notice || '도구를 고른 뒤 낱말을 누르거나 끌어서 표시하세요.'}</span>
              <button className={`btn ${compare ? 'on' : ''}`} disabled={!marks.length && !compare} onClick={() => setCompare(!compare)}>
                {compare ? '비교 끄기' : '모범 표시와 비교'}
              </button>
            </div>
          </>
        )}
      </div>

      <div ref={box} className={`passage-text ${tool && !teacher ? 'marking' : ''}`} onPointerDown={() => (pointerDown.current = true)} onPointerUp={onPointerUp} onPointerCancel={() => (pointerDown.current = false)}>
        {block.sections.map((sec, si) => (
          <div className="psec" key={si}>
            <div className="paras">
              {sec.paragraphs.map((p, pi) => {
                const pid = `${si}-${pi}`;
                return (
                  <p className="para" key={pid} id={p.n ? `para-${p.n}` : undefined}>
                    {p.n && (
                      <button className="pn" title="이 문단 소리로 듣기" onClick={() => speak(paras[pid].text)}>
                        {p.n}
                      </button>
                    )}
                    <span data-pid={pid}>{renderPara(pid)}</span>
                  </p>
                );
              })}
            </div>
            {sec.notes.length > 0 && (
              <aside className="wing" onPointerDown={(e) => e.stopPropagation()} onPointerUp={(e) => e.stopPropagation()}>
                {sec.notes.map((n, ni) => (
                  <NoteCard key={ni} note={n} />
                ))}
              </aside>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

/** 날개: 선생님 사고구술은 한 단계씩 열어 보고, 함께 찾기는 빈칸에 직접 답한다. */
function NoteCard({ note }: { note: Note }) {
  const { teacher } = useLesson();
  const steps = note.steps ?? [];
  const [shown, setShown] = useState(1);
  const visible = teacher ? steps.length : shown;
  return (
    <div className={`note ${note.kind}`}>
      {note.title && (
        <div className="note-head">
          <span>{note.title}</span>
          {note.grr && <span className="grr">{note.grr}</span>}
        </div>
      )}
      {steps.slice(0, visible).map((s, i) => (
        <div className="step" key={i}>
          <span className="tag">{s.tag}</span>
          <span>
            <Runs runs={s.runs} />
          </span>
        </div>
      ))}
      {steps.length > 0 && (
        <div className="note-actions">
          {visible < steps.length && (
            <button className="btn small" onClick={() => setShown(shown + 1)}>
              다음 생각 보기 ({visible}/{steps.length})
            </button>
          )}
          <button className="btn small ghost" onClick={() => speak(steps.slice(0, visible).map((s) => plain(s.runs)).join(' '))}>
            소리로 듣기
          </button>
        </div>
      )}
      {note.items?.map((it, i) => (
        <div className="item" key={i}>
          {it.title && <b className="item-t">{it.title}</b>}
          <Runs runs={it.runs} />
        </div>
      ))}
      {note.runs && (
        <div>
          <Runs runs={note.runs} />
        </div>
      )}
    </div>
  );
}
