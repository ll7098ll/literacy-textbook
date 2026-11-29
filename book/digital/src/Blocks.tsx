import { useState } from 'react';
import type { Block, Legend, PassageBlock, Run } from './types';
import { Runs } from './Runs';
import { Passage } from './Passage';
import { useField, useLesson } from './store';

/** 원고 블록 → 화면. path 는 저장 키를 만들기 위한 블록 위치다. */
export function BlockView({ b, path, legend }: { b: Block; path: string; legend: Legend[] }) {
  switch (b.type) {
    case 'source_note':
      return (
        <div className="source">
          <span><Runs runs={b.runs} /></span>
          {b.badge && <span className="badge">{b.badge}</span>}
        </div>
      );
    case 'passage':
      return <Passage block={b as PassageBlock} legend={legend} />;
    case 'prompt':
      return <div className="prompt"><Runs runs={b.runs} /></div>;
    case 'box':
      return <div className="box"><Runs runs={b.runs} /></div>;
    case 'table':
      return <TableView b={b} />;
    case 'cards':
      return (
        <div className="cards">
          {b.items.map((it: Block, i: number) =>
            'symbol' in it ? (
              <div className="sym" key={i}>«<small>{it.symbol}</small></div>
            ) : (
              <div className={`card ${it.tone ?? ''}`} key={i}>
                {it.title && <b className="card-t">{it.title}</b>}
                <Runs runs={it.runs} />
              </div>
            ),
          )}
        </div>
      );
    case 'checklist':
      return <Checklist b={b} path={path} />;
    case 'sequence':
      return <Sequence b={b} />;
    case 'story_mountain':
      return <StoryMountain b={b} />;
    case 'revision_notebook':
      return <Notebook b={b} path={path} />;
    case 'group':
      return (
        <div className={`group ${b.layout}`} style={b.cols ? { ['--cols' as string]: b.cols } : undefined}>
          {b.blocks.map((x: Block, i: number) => (
            <BlockView key={i} b={x} path={`${path}.${i}`} legend={legend} />
          ))}
        </div>
      );
    default:
      return null;
  }
}

/** 표: 서술형을 쓰는 좁은 칸은 표 아래 전폭 줄로 내려 쓸 자리를 넓힌다(종이책과 같은 규칙). */
function TableView({ b }: { b: Block }) {
  type Cell = { runs: Run[]; colspan?: number; rowspan?: number };
  const rows: Cell[][] = b.rows;
  const ncol = b.head.length || Math.max(...rows.map((r) => r.length));
  const hasOpen = (c?: Cell) => !!c && c.runs.some((r) => 'open' in r);
  const lift = Array.from({ length: ncol }, (_, ci) => (b.widths ? b.widths[ci] : 100 / ncol) < 60 && rows.some((r) => hasOpen(r[ci])));
  const keep = lift.map((l, ci) => (l ? -1 : ci)).filter((ci) => ci >= 0);
  const label = (ci: number) => (b.head[ci] ? (b.head[ci] as Run[]).map((r) => ('t' in r ? r.t : '')).join('') : '');
  return (
    <div className="table-wrap">
      <table className="t">
        {b.head.length > 0 && (
          <thead>
            <tr>
              {keep.map((ci) => (
                <th key={ci}><Runs runs={b.head[ci]} /></th>
              ))}
            </tr>
          </thead>
        )}
        {rows.map((row, ri) => (
          <tbody key={ri}>
            <tr>
              {keep.filter((ci) => ci < row.length).map((ci) => (
                <td key={ci} colSpan={row[ci].colspan} rowSpan={row[ci].rowspan}><Runs runs={row[ci].runs} /></td>
              ))}
            </tr>
            {row.map((c, ci) =>
              lift[ci] && c.runs.length > 0 ? (
                <tr className="write" key={`w${ci}`}>
                  <td colSpan={keep.length}>
                    <span className="write-label">{label(ci)}</span>
                    <Runs runs={c.runs} />
                  </td>
                </tr>
              ) : null,
            )}
          </tbody>
        ))}
      </table>
    </div>
  );
}

function Check({ k, children }: { k: string; children: React.ReactNode }) {
  const { id } = useLesson();
  const [f, set] = useField(`${id}:${k}`);
  return (
    <label className="check">
      <input type="checkbox" checked={f.v === '1'} onChange={(e) => set({ v: e.target.checked ? '1' : '' })} />
      <span>{children}</span>
    </label>
  );
}
export { Check };

function Checklist({ b, path }: { b: Block; path: string }) {
  return (
    <div className="cards">
      {b.groups.map((g: { title: string; tone?: string; items: Run[][] }, gi: number) => (
        <div className={`card ${g.tone ?? ''}`} key={gi}>
          <b className="card-t">{g.title}</b>
          {g.items.map((it, ii) => (
            <Check key={ii} k={`cl:${path}:${gi}:${ii}`}><Runs runs={it} /></Check>
          ))}
        </div>
      ))}
    </div>
  );
}

/** 순서 배열: 사건 카드를 눌러 실제 시간 순서 칸에 차례로 놓는다. */
function Sequence({ b }: { b: Block }) {
  const { id, teacher } = useLesson();
  const [f, set] = useField(`${id}:${b.id}`);
  const answer: { key: string; caption: string }[] = b.answer;
  const placed: (string | null)[] = teacher ? answer.map((a) => a.key) : f.v ? JSON.parse(f.v) : answer.map(() => null);
  const checked = teacher || f.status === 'ok' || f.status === 'no';
  const put = (key: string) => {
    if (placed.includes(key)) return;
    const next = [...placed];
    const at = next.indexOf(null);
    if (at < 0) return;
    next[at] = key;
    set({ v: JSON.stringify(next), status: undefined });
  };
  const take = (i: number) => {
    const next = [...placed];
    next[i] = null;
    set({ v: JSON.stringify(next), status: undefined });
  };
  const full = placed.every(Boolean);
  return (
    <div className="sequence">
      <div className="seq-list">
        <div className="h">{b.heading}</div>
        {b.items.map((it: { key: string; runs: Run[] }) => (
          <button key={it.key} className={`seq-item ${placed.includes(it.key) ? 'used' : ''}`} disabled={teacher || placed.includes(it.key)} onClick={() => put(it.key)}>
            <span className="k">{it.key}</span>
            <span><Runs runs={it.runs} /></span>
          </button>
        ))}
      </div>
      <div className="seq-prompt">{b.prompt} <small>사건을 일어난 순서대로 눌러 보세요. 칸을 누르면 다시 뺄 수 있어요.</small></div>
      <div className="seq-slots">
        {placed.map((k, i) => {
          const right = checked && k === answer[i].key;
          return (
            <button key={i} className={`seq-slot ${k ? 'filled' : ''} ${checked ? (right ? 'ok' : 'no') : ''}`} disabled={teacher || !k} onClick={() => take(i)}>
              <span className="n">{i + 1}</span>
              <b>{k ?? ''}</b>
              {right && <small>{answer[i].caption}</small>}
            </button>
          );
        })}
      </div>
      {!teacher && (
        <div className="row-actions">
          <button className="btn" disabled={!full} onClick={() => set({ status: placed.every((k, i) => k === answer[i].key) ? 'ok' : 'no' })}>
            순서 확인하기
          </button>
          {f.status === 'ok' && <span className="ok-text">실제 시간 순서를 정확히 바로잡았어요.</span>}
          {f.status === 'no' && <span className="no-text">빨간 칸을 눌러 빼고, 시간 표지를 다시 살펴보세요.</span>}
        </div>
      )}
    </div>
  );
}

const TONES = ['#2874a6', '#1e7a45', '#c0392b', '#d35400'];

/** 이야기 산: 봉우리를 누르면 해당 단계 카드로 초점이 옮겨 간다. */
function StoryMountain({ b }: { b: Block }) {
  const stages: { no: string; name: string; note: string; level: number; when?: string; runs: Run[] }[] = b.stages;
  const [active, setActive] = useState(0);
  const w = 600;
  const base = 130;
  const top = Math.max(...stages.map((s) => s.level));
  const xs = stages.map((_, i) => (w * (i + 0.5)) / stages.length);
  const ys = stages.map((s) => base - (s.level / top) * 92);
  const line = [`0,${base}`, ...xs.map((x, i) => `${x},${ys[i]}`), `${w},${base}`].join(' ');
  return (
    <div className="mountain">
      <svg viewBox={`0 0 ${w} 150`} role="img" aria-label="이야기 산: 발단에서 절정으로 올라갔다가 결말로 내려온다">
        <polygon points={`${line} ${w},150 0,150`} className="m-fill" />
        <polyline points={line} className="m-line" />
        {stages.map((s, i) => (
          <g key={i} className="m-node" onClick={() => setActive(i)} style={{ cursor: 'pointer' }}>
            <circle cx={xs[i]} cy={ys[i]} r={active === i ? 15 : 12} fill={TONES[i % 4]} />
            <text x={xs[i]} y={ys[i] + 5} textAnchor="middle" className="m-num">{i + 1}</text>
            <text x={xs[i]} y={ys[i] - 21} textAnchor="middle" fill={TONES[i % 4]} className="m-label">{s.name}</text>
          </g>
        ))}
      </svg>
      <div className="stages">
        {stages.map((s, i) => (
          <div key={i} className={`stage ${active === i ? 'on' : ''}`} style={{ ['--tone' as string]: TONES[i % 4] }} onFocus={() => setActive(i)} onPointerDown={() => setActive(i)}>
            <div className="stage-h">
              <b>{s.no} {s.name} · {s.note}</b>
              {s.when && <small>{s.when}</small>}
            </div>
            <Runs runs={s.runs} />
          </div>
        ))}
      </div>
    </div>
  );
}

/* ── 2층 첨삭 줄공책 ─────────────────────────────────────────────────── */
interface Fix { op: string; label: string; fix?: string; target?: number | null; context?: number[] }
interface NbLine { edits: string[]; draft: Run[]; fixes: Fix[] }
const OPS = [
  { op: 'replace', sign: '───', name: '고치기' },
  { op: 'insert', sign: '∨', name: '넣기' },
  { op: 'delete', sign: '〓', name: '지우기' },
];

function NotebookLine({ line, k }: { line: NbLine; k: string }) {
  const { id, teacher } = useLesson();
  const [f, set] = useField(`${id}:${k}`);
  const mine: Record<string, { op: string; text: string }> = f.v ? JSON.parse(f.v) : {};
  const [open, setOpen] = useState<number | null>(null);
  const [draftOp, setDraftOp] = useState('replace');
  const [draftText, setDraftText] = useState('');
  const fixOf = (ri: number) => line.fixes.find((x) => x.target === ri);
  const save = (ri: number) => {
    set({ v: JSON.stringify({ ...mine, [ri]: { op: draftOp, text: draftOp === 'delete' ? '' : draftText.trim() } }) });
    setOpen(null);
  };
  const start = (ri: number) => {
    setOpen(open === ri ? null : ri);
    setDraftOp(mine[ri]?.op ?? 'replace');
    setDraftText(mine[ri]?.text ?? '');
  };
  const done = Object.keys(mine).map(Number);
  return (
    <div className="nb-line">
      <div className="nb-edit">
        {teacher
          ? line.edits.map((e, i) => <span key={i}>{e}</span>)
          : done.length
            ? done.map((ri) => (
              <span key={ri}>
                {OPS.find((o) => o.op === mine[ri].op)?.sign} {mine[ri].op === 'delete' ? '(지움)' : mine[ri].text}
              </span>
            ))
            : <span className="nb-empty">밑줄 친 곳을 눌러 교정부호로 고쳐 보세요</span>}
      </div>
      <div className="nb-draft">
        {line.draft.map((r, ri) => {
          if (!('t' in r)) return null;
          const fix = fixOf(ri);
          if (!r.mark) return <span key={ri}>{r.t}</span>;
          if (!fix || teacher) return <span key={ri} className={`mk-${r.mark}`}>{r.t}</span>;
          return (
            // 버튼은 줄바꿈되지 않아 긴 구간이 통째로 밀리므로, 글줄 안에서 흐르는 span 을 버튼처럼 쓴다
            <span
              key={ri}
              role="button"
              tabIndex={0}
              aria-pressed={open === ri}
              className={`nb-target mk-${r.mark} ${mine[ri] ? 'done' : ''} ${open === ri ? 'on' : ''}`}
              onClick={() => start(ri)}
              onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), start(ri))}
            >
              {r.t}
            </span>
          );
        })}
      </div>
      {open !== null && !teacher && (
        <div className="nb-editor">
          <div className="ops">
            {OPS.map((o) => (
              <button key={o.op} className={`chip ${draftOp === o.op ? 'on' : ''}`} onClick={() => setDraftOp(o.op)}>
                <b>{o.sign}</b> {o.name}
              </button>
            ))}
          </div>
          {draftOp !== 'delete' && (
            <input autoFocus value={draftText} placeholder={draftOp === 'insert' ? '넣을 말을 써 보세요' : '어떻게 고칠지 써 보세요'} onChange={(e) => setDraftText(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && save(open)} />
          )}
          <button className="btn" disabled={draftOp !== 'delete' && !draftText.trim()} onClick={() => save(open)}>윗줄에 적기</button>
        </div>
      )}
      {!teacher && done.map((ri) => {
        const fix = fixOf(ri)!;
        const sameKind = (mine[ri].op === 'delete') === (fix.op === 'delete');
        return (
          <div className="nb-model" key={ri}>
            <span className={sameKind ? 'ok-text' : 'no-text'}>{sameKind ? '교정 방법이 시범과 같아요.' : '교정 방법을 다시 생각해 보세요.'}</span>
            <span>선생님 시범 — <b>{fix.label}</b>{fix.fix ? `: ${fix.fix}` : ''}</span>
          </div>
        );
      })}
    </div>
  );
}

function Notebook({ b, path }: { b: Block; path: string }) {
  const [showClinic, setShowClinic] = useState(false);
  const { teacher } = useLesson();
  return (
    <div className="notebook">
      {b.paragraphs.map((p: { tag: string; sub?: string; lines: NbLine[] }, pi: number) => (
        <div className="nb-para" key={pi}>
          <div className="nb-tag">{p.tag}{p.sub && <small>{p.sub}</small>}</div>
          <div>
            {p.lines.map((ln, li) => (
              <NotebookLine key={li} line={ln} k={`nb:${path}:${pi}:${li}`} />
            ))}
          </div>
        </div>
      ))}
      {b.marks_guide && (
        <div className="signs">
          {b.marks_guide.map((g: { sign: string; name: string; desc: string }) => (
            <span className="sign" key={g.sign}><b>{g.sign}</b>{g.name} · {g.desc}</span>
          ))}
        </div>
      )}
      {b.clinic && (
        <div className="clinic">
          <button className="btn ghost" onClick={() => setShowClinic(!showClinic)}>
            {b.clinic.title} {showClinic || teacher ? '접기' : '펼쳐 보기'}
          </button>
          {(showClinic || teacher) && b.clinic.items.map((it: Run[], i: number) => (
            <div className="ci" key={i}><Runs runs={it} /></div>
          ))}
        </div>
      )}
    </div>
  );
}
