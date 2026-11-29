# -*- coding: utf-8 -*-
"""
구조화 원고 → 인쇄용 PDF.

    python book/print/build_print.py                 # 학생용 + 교사용
    python book/print/build_print.py --edition student --no-placeholders

산출물 (book/pilot/, 저장소에 올리고 GitHub Pages /print/ 에도 싣는다)
    *_재단선.pdf   재단선·TrimBox·BleedBox 가 들어간 인쇄소 전달용 (쪽 202×277mm)
    *_교정용.pdf   재단 크기(182×257mm)로 잘라 낸 화면 교정용
빌드가 끝나면 쪽수, 폰트 내장 방식, 판면을 넘친 요소를 점검해 알려 준다.
"""
import argparse
import html
import json
import math
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
import pymupdf
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "book"
MM = 72 / 25.4
TRIM_W, TRIM_H, BLEED, SLUG = 182, 257, 3, 7

ICONS = {
    "pencil": '<path d="M4 20l1-4.5L16.5 4a1.8 1.8 0 012.6 0l.9.9a1.8 1.8 0 010 2.6L8.5 19 4 20z"/><path d="M14.5 6l3.5 3.5"/>',
    "think": '<path d="M12 3a6.5 6.5 0 00-3.8 11.8c.6.5.8 1 .8 1.7V17h6v-.5c0-.7.2-1.2.8-1.7A6.5 6.5 0 0012 3z"/><path d="M9.5 20.5h5"/>',
    "together": '<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.5"/><path d="M2.5 19c.4-3.2 2.6-5 5.5-5s5.100 1.800 5.500 5"/><path d="M15 14.2c3 0 5.200 1.400 6.300 4.300"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.500 5.500"/>',
    "book": '<path d="M4 5.500C6.500 4.300 9.500 4.500 12 6c2.500-1.500 5.500-1.700 8-.5V19c-2.500-1.200-5.500-1-8 .5-2.500-1.500-5.500-1.700-8-.5V5.500z"/><path d="M12 6v13.500"/>',
    "seed": '<path d="M12 21v-8"/><path d="M12 13c0-4 2.500-6.500 7-6.500 0 4.500-2.500 7-7 6.500z"/><path d="M12 15.500c0-3-2-5-5.500-5 0 3.500 2 5.500 5.500 5z"/>',
    "check": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 12.500l3 3 5.500-6.500"/>',
    "clock": '<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>',
    "back": '<path d="M11 6l-6 6 6 6"/><path d="M19 6l-6 6 6 6"/>',
}
NOTE_ICON = {"think_aloud": "think", "together": "together", "vocab": "search"}


def icon(name):
    return (f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def esc(s):
    return html.escape(s, quote=False)


# ── 인라인 ──────────────────────────────────────────────────────────────────
def blank_html(b):
    n = max((len(x) for x in b.get("any_of", [])), default=0) * 2 + 4 if b.get("any_of") else len(b["answer"])
    w = max(16, min(n * 4.6 + 4, 62))  # 손글씨 한 글자 ≈ 4.6mm
    return f'<span class="blank" style="--w:{w:.0f}mm"><span class="ans">{esc(b["answer"])}</span></span>'


def open_html(o):
    label = f'<span class="label">{icon("pencil")}{esc(o["label"])}</span>' if o.get("label") else ""
    return (f'<span class="open">{label}<span class="lines" data-len="{len(o["answer"])}">'
            f'<span class="ans">{esc(o["answer"])}</span></span></span>')


def runs_html(runs):
    out = []
    for r in runs:
        if r.get("br"):
            out.append("<br>")
        elif "ref" in r:
            out.append(f'<span class="pref">{r["ref"]}</span>')
        elif "blank" in r:
            out.append(blank_html(r["blank"]))
        elif "open" in r:
            out.append(open_html(r["open"]))
        else:
            t = esc(r["t"])
            if r.get("mark"):
                t = f'<span class="mk-{r["mark"]}">{t}</span>'
            if r.get("u"):
                t = f"<u>{t}</u>"
            if r.get("b"):
                t = f"<b>{t}</b>"
            if r.get("small"):
                t = f'<span class="small">{t}</span>'
            out.append(t)
    return "".join(out)


def has_open(runs):
    return any("open" in r for r in runs)


# ── 블록 ────────────────────────────────────────────────────────────────────
def note_html(note):
    ico = icon(NOTE_ICON.get(note["kind"], "search"))
    grr = f'<span class="grr">{esc(note["grr"])}</span>' if note.get("grr") else ""
    head = f'<div class="note-head"><span class="t">{ico}{esc(note.get("title", ""))}</span>{grr}</div>' \
        if note.get("title") else ""
    body = ""
    for s in note.get("steps", []):
        body += f'<div class="step"><span class="tag">{esc(s["tag"])}</span><span>{runs_html(s["runs"])}</span></div>'
    for it in note.get("items", []):
        t = f'<span class="item-t">{esc(it["title"])}</span>' if it.get("title") else ""
        body += f'<div class="item">{t}{runs_html(it["runs"])}</div>'
    if note.get("runs"):
        body += f'<div>{runs_html(note["runs"])}</div>'
    return f'<div class="note {note["kind"]}">{head}{body}</div>'


def passage_html(b):
    out = ['<div class="passage">']
    out.append(f'<div class="passage-head"><div class="h-text">{icon("book")}{esc(b.get("heading", ""))}</div>'
               f'<div class="h-wing">{icon("think")}{esc(short_wing(b.get("wing_heading", "")))}</div></div>')
    for sec in b["sections"]:
        out.append('<div class="psec">')
        if sec["notes"]:
            out.append('<aside class="wing">' + "".join(note_html(n) for n in sec["notes"]) + "</aside>")
        for p in sec["paragraphs"]:
            pn = f'<span class="pn">{p["n"]}</span>' if "n" in p else ""
            out.append(f'<p class="para">{pn}{runs_html(p["runs"])}</p>')
        out.append("</div>")
    out.append("</div>")
    return "".join(out)


def short_wing(s):
    return "생각하며 읽기" if s else ""


def table_html(b):
    widths = b.get("widths")
    ncol = len(b["head"]) or max(len(r) for r in b["rows"])
    # 쓸 자리가 필요한 좁은 칸은 표 아래 전폭 줄로 내려 손글씨 공간을 확보한다
    lift = [False] * ncol
    for ci in range(ncol):
        narrow = (widths[ci] if widths else 100 / ncol) < 60
        lift[ci] = narrow and any(ci < len(r) and has_open(r[ci]["runs"]) for r in b["rows"])
    keep = [ci for ci in range(ncol) if not lift[ci]]
    out = ['<table class="t">']
    if widths:
        total = sum(widths[ci] for ci in keep)
        out.append("<colgroup>" + "".join(f'<col style="width:{widths[ci] / total * 100:.1f}%">' for ci in keep)
                   + "</colgroup>")
    if b["head"]:
        out.append("<thead><tr>" + "".join(f"<th>{runs_html(b['head'][ci])}</th>" for ci in keep) + "</tr></thead>")
    out.append("<tbody>")
    for row in b["rows"]:
        lifted = [ci for ci in range(len(row)) if lift[ci] and has_open(row[ci]["runs"])]
        cls = ' class="has-write"' if lifted else ""
        out.append(f"<tr{cls}>" + "".join(
            f"<td>{runs_html(row[ci]['runs']) if not (lift[ci] and ci in lifted) else ''}</td>"
            for ci in keep if ci < len(row)) + "</tr>")
        # 내려 쓴 칸 가운데 쓰기 칸이 아닌 내용(예: 이미 채워진 칸)은 원래 줄에 남지 않으므로 함께 옮긴다
        for ci in range(len(row)):
            if lift[ci] and ci not in lifted and row[ci]["runs"]:
                lifted.append(ci)
        for ci in sorted(set(lifted)):
            label = "".join(r.get("t", "") for r in b["head"][ci]) if b["head"] else ""
            out.append(f'<tr class="write"><td colspan="{len(keep)}">'
                       f'<span class="write-label">{esc(label)}</span> {runs_html(row[ci]["runs"])}</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


def cards_html(b):
    cols = " ".join("9mm" if "symbol" in it else "1fr" for it in b["items"])
    out = [f'<div class="cards" style="grid-template-columns:{cols}">']
    for it in b["items"]:
        if "symbol" in it:
            out.append(f'<div class="sym"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                       f'stroke-linecap="round" stroke-linejoin="round">{ICONS["back"]}</svg>{esc(it["symbol"])}</div>')
        else:
            t = f'<span class="card-t">{esc(it["title"])}</span>' if it.get("title") else ""
            out.append(f'<div class="card {it.get("tone", "")}">{t}{runs_html(it["runs"])}</div>')
    out.append("</div>")
    return "".join(out)


def checklist_html(b):
    out = [f'<div class="checklist" style="--cols:{len(b["groups"])}">']
    for g in b["groups"]:
        items = "".join(f"<li><span>{runs_html(it)}</span></li>" for it in g["items"])
        out.append(f'<div class="card {g.get("tone") or ""}"><span class="card-t">{esc(g["title"])}</span>'
                   f"<ul>{items}</ul></div>")
    out.append("</div>")
    return "".join(out)


def sequence_html(b):
    items = "".join(f'<div class="seq-item"><span class="k">{esc(it["key"])}</span><span>{runs_html(it["runs"])}</span></div>'
                    for it in b["items"])
    slots = []
    for i, a in enumerate(b["answer"]):
        if i:
            slots.append('<span class="seq-arrow">→</span>')
        slots.append(f'<span class="seq-slot"><span class="ans">{esc(a["key"])} {esc(a["caption"])}</span></span>')
    return (f'<div class="seq-list"><div class="h">{esc(b["heading"])}</div>{items}</div>'
            f'<div class="seq-answer"><span class="p">{icon("clock")}{esc(b["prompt"])}</span>{"".join(slots)}</div>')


STAGE_TONES = ["#2874a6", "#1e7a45", "#c0392b", "#d35400"]


def mountain_svg(stages):
    """갈등의 높이를 보여 주는 이야기 산. 봉우리 위치는 단계의 level 값에서 나온다."""
    w, h, base = 150.0, 34.0, 30.0
    xs = [w * (i + 0.5) / len(stages) for i in range(len(stages))]
    top = max(s["level"] for s in stages)
    ys = [base - (s["level"] / top) * 22 for s in stages]
    pts = [(0, base)] + list(zip(xs, ys)) + [(w, base)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out = [f'<svg viewBox="0 0 {w:.0f} {h:.0f}" xmlns="http://www.w3.org/2000/svg">',
           f'<polygon points="{line} {w:.0f},{h:.0f} 0,{h:.0f}" fill="#fdf5ee"/>',
           f'<polyline points="{line}" fill="none" stroke="#c85a17" stroke-width="0.7" stroke-linejoin="round"/>']
    for i, (s, x, y) in enumerate(zip(stages, xs, ys)):
        tone = STAGE_TONES[i % 4]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{tone}"/>'
                   f'<text x="{x:.1f}" y="{y + 1.05:.1f}" text-anchor="middle" font-size="3" font-weight="700" '
                   f'fill="#fff" font-family="Noto Sans KR">{i + 1}</text>'
                   f'<text x="{x:.1f}" y="{y - 4.2:.1f}" text-anchor="middle" font-size="3.1" font-weight="700" fill="{tone}" '
                   f'font-family="Noto Sans KR">{esc(s["name"])}</text>')
    out.append("</svg>")
    return "".join(out)


def story_mountain_html(b):
    cards = []
    for i, s in enumerate(b["stages"]):
        when = f'<span class="stage-w">{esc(s["when"])}</span>' if s.get("when") else ""
        cards.append(f'<div class="stage" style="--tone:{STAGE_TONES[i % 4]}">'
                     f'<div><span class="stage-t">{esc(s["no"])} {esc(s["name"])} · {esc(s["note"])}</span>{when}</div>'
                     f'{runs_html(s["runs"])}</div>')
    return f'<div class="mountain">{mountain_svg(b["stages"])}</div><div class="stages">{"".join(cards)}</div>'


def notebook_html(b):
    out = ['<div class="notebook">']
    for p in b["paragraphs"]:
        sub = f'<small>{esc(p["sub"])}</small>' if p.get("sub") else ""
        lines = "".join(
            f'<div class="nb-line"><div class="nb-edit">{"".join(f"<span>{esc(e)}</span>" for e in ln["edits"])}</div>'
            f'<div class="nb-draft">{runs_html(ln["draft"])}</div></div>' for ln in p["lines"])
        out.append(f'<div class="nb-para"><div class="nb-tag">{esc(p["tag"]).replace(" ", "<br>")}{sub}</div><div>{lines}</div></div>')
    if b.get("clinic"):
        items = "".join(f'<div class="ci">{runs_html(it)}</div>' for it in b["clinic"]["items"])
        out.append(f'<div class="clinic"><div class="h">{esc(b["clinic"]["title"])}</div>{items}</div>')
    if b.get("marks_guide"):
        out.append('<div class="signs">' + "".join(
            f'<span class="sign"><b>{esc(g["sign"])}</b>{esc(g["name"])} · {esc(g["desc"])}</span>'
            for g in b["marks_guide"]) + "</div>")
    out.append("</div>")
    return "".join(out)


def block_html(b, depth=0):
    t = b["type"]
    if t == "source_note":
        badge = f'<span class="badge">{esc(b["badge"])}</span>' if b.get("badge") else ""
        return f'<div class="source"><span>{runs_html(b["runs"])}</span>{badge}</div>'
    if t == "passage":
        return passage_html(b)
    if t == "prompt":
        return f'<p class="prompt">{runs_html(b["runs"])}</p>'
    if t == "table":
        return table_html(b)
    if t == "cards":
        return cards_html(b)
    if t == "checklist":
        return checklist_html(b)
    if t == "sequence":
        return sequence_html(b)
    if t == "story_mountain":
        return story_mountain_html(b)
    if t == "revision_notebook":
        return notebook_html(b)
    if t == "group":
        cls = b.get("layout", "stack") + (" frame" if depth == 0 and b.get("layout") == "stack" else "")
        style = f' style="--cols:{b["cols"]}"' if b.get("cols") else ""
        return f'<div class="group {cls}"{style}>' + "".join(block_html(x, depth + 1) for x in b["blocks"]) + "</div>"
    if t == "box":
        return f'<div class="box">{runs_html(b["runs"])}</div>'
    raise ValueError(f"모르는 블록: {t}")


# ── 차시 ────────────────────────────────────────────────────────────────────
ACT_LABEL = {1: "단서 찾기", 2: "관계·구조 도해", 3: "종합 산출"}


def lesson_html(les, placeholders=True):
    u = les["unit"]
    out = [f'<section class="lesson" id="{les["id"]}">']
    out.append(f'<div class="crumb"><span><b>{esc(u["title"])}</b> · {esc(u["subtitle"])}</span>'
               f'<span>{esc(les["domain"])} · {esc(les["layer"])}</span></div>')
    stds = " ".join(f"[{s}]" for s in les["standards"])
    out.append(f'<div class="title-row"><div class="lesson-no">{les["lesson_no"]}<small>차시</small></div>'
               f'<div><h1>{esc(les["title"])}</h1><div class="stds">{esc(stds)}</div></div></div>')
    out.append(f'<div class="goal"><span class="tag">학습 목표</span><span>{esc(les["goal"])}</span></div>')
    if les["lesson_no"] == 1:
        out.append(f'<div class="eq"><div class="tag">단원을 꿰뚫는 큰 물음</div><p>{esc(u["essential_question"])}</p></div>')
    if les["marking_legend"]:
        items = "".join(f'<span class="item"><span class="mk-{m["mark"]}">{esc(m["label"])}</span> {esc(m["desc"])}</span>'
                        for m in les["marking_legend"])
        out.append(f'<div class="legend"><span class="tag">{icon("pencil")}표시하며 읽기 약속</span>{items}</div>')
    for i, b in enumerate(les["left"]):
        out.append(block_html(b))
        if i == 0 and les.get("illustration") and placeholders:
            out.append(f'<div class="illust"><b>삽화 자리 (150 × 40mm)</b><span>{esc(les["illustration"]["brief"])}</span></div>')
    for i, act in enumerate(les["activities"]):
        lead = (f'<div class="bridge">{esc(les["bridges"][i - 1])}</div>' if i else
                '<div class="activities-head"><span>단계별 활동</span>'
                '<span>단서 찾기 → 구조화·연결 → 산출·적용</span></div>')
        head = (f'<div class="act-head"><span class="act-no">활동 {act["no"]} · {ACT_LABEL[act["no"]]}</span>'
                f'<span class="act-title">{esc(act["title"])}</span><span class="act-step">{esc(act["step"])}</span></div>')
        blocks = [block_html(b) for b in act["blocks"]]
        # 머리글이 쪽 끝에 홀로 남지 않도록 첫 블록(긴 표는 제외)과 한 덩어리로 묶는다
        if blocks and act["blocks"][0]["type"] != "table":
            first, rest = blocks[0], blocks[1:]
        else:
            first, rest = "", blocks
        out.append(f'<div class="activity"><div class="keep">{lead}{head}{first}</div>{"".join(rest)}</div>')
    seed = les["seed"]
    out.append(f'<div class="seed"><div class="seed-head"><span class="t">{icon("seed")}내 글 씨앗 보관함 ({les["lesson_no"]}차시 씨앗)</span>'
               f'<span class="to">{esc(seed["transfer"])}</span></div><div>{esc(seed["prompt"])}</div>'
               f'<div class="ph">{esc(seed["placeholder"])}</div>'
               f'<span class="open"><span class="lines" data-len="{len(seed["answer"])}"><span class="ans">{esc(seed["answer"])}</span></span></span></div>')
    checks = "".join(f"<li><span>{esc(c)}</span></li>" for c in les["self_check"])
    out.append(f'<div class="selfcheck"><div class="h">{icon("check")}스스로 점검하기</div><ul>{checks}</ul></div>')
    out.append("</section>")
    return "".join(out)


def cover_html(lessons, edition):
    u = lessons[0]["unit"]
    nums = "·".join(str(les["lesson_no"]) for les in lessons)
    label = "교사용 (정답 별색)" if edition == "teacher" else "학생용"
    return f"""<section class="cover">
  <div class="kicker">초등 6학년 문해력 교과서 · 조판 시안</div>
  <h1>읽고 생각하고<br>표현하고</h1>
  <div class="sub">{esc(u["title"])} — {esc(u["subtitle"])}</div>
  <div class="band"></div>
  <div class="sub">파일럿: {nums}차시</div>
  <div class="edition">{label}</div>
  <dl>
    <dt>판형</dt><dd>B5 · 182 × 257mm (재단 여백 3mm 포함 188 × 263mm)</dd>
    <dt>판면</dt><dd>150mm · 여백 위 16 / 아래 18 / 안쪽 18 / 바깥쪽 14mm</dd>
    <dt>지문</dt><dd>Noto Serif KR 11.5pt · 행간 186% · 어절 단위 줄바꿈</dd>
    <dt>활동</dt><dd>Noto Sans KR 9.4~9.8pt · 쓰는 줄 간격 8.4mm</dd>
    <dt>날개</dt><dd>43mm · Noto Sans KR 8.5pt</dd>
  </dl>
</section>"""


FIT_JS = """() => {
  const mm = 96 / 25.4;
  document.querySelectorAll('.open .lines').forEach(el => {
    const width = el.getBoundingClientRect().width / mm;
    const perLine = Math.max(4, Math.floor(width / 4.6));          // 손글씨 한 글자 ≈ 4.6mm
    const n = Math.max(1, Math.min(9, Math.ceil(+el.dataset.len / perLine)));
    for (let i = 0; i < n; i++) el.appendChild(Object.assign(document.createElement('i'), { className: 'ln' }));
  });
  const limit = document.documentElement.clientWidth + 1;
  const over = [];
  document.querySelectorAll('.lesson *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width && r.right > limit && !el.closest('.wing')) over.push(el.className + ': ' + el.textContent.trim().slice(0, 30));
  });
  return over;
}"""


def build_html(lessons, edition, placeholders):
    u = lessons[0]["unit"]
    named = "".join(
        f'#{les["id"]}{{page:{les["id"].replace("-", "")};}}'
        f'@page {les["id"].replace("-", "")}:right{{@bottom-center{{content:"{les["lesson_no"]}차시 · {css_str(les["title"])}";'
        f"font:500 7.8pt 'Noto Sans KR';color:#7a8590;vertical-align:top;padding-top:7mm;text-align:right;}}}}"
        for les in lessons)
    cls = " ".join(filter(None, [edition, "" if placeholders else "no-placeholders"]))
    fonts = "".join(f'<link rel="stylesheet" href="../../node_modules/@fontsource/{fam}/{w}.css">'
                    for fam, ws in (("noto-sans-kr", (400, 500, 700)), ("noto-serif-kr", (400, 700))) for w in ws)
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<title>읽고 생각하고 표현하고 — {esc(u["title"])} 조판 시안 ({edition})</title>
{fonts}
<link rel="stylesheet" href="../../shared/tokens.css">
<link rel="stylesheet" href="../print.css">
<style>:root{{--unit:{u["color"]["main"]};--unit-sub:{u["color"]["sub"]};--unit-line:{u["color"]["line"]};--unit-bg:{u["color"]["bg"]};}}{named}</style>
</head><body class="{cls}">
{cover_html(lessons, edition)}
{"".join(lesson_html(les, placeholders) for les in lessons)}
</body></html>"""


def css_str(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


# ── PDF 후처리 ─────────────────────────────────────────────────────────────
# 원본 쪽을 통째로(Form XObject) 큰 용지 위에 얹는다. 내용 스트림을 직접 옮기면
# 그러데이션·패턴이 제자리에 남아 어긋나므로 이 방식을 쓴다.
def write_press_pdf(raw_pdf, out_pdf):
    src, dst = pymupdf.open(raw_pdf), pymupdf.open()
    off, t = SLUG * MM, (SLUG + BLEED) * MM
    gap, length, c = (BLEED + 1) * MM, 5 * MM, 2.2 * MM
    black = (0, 0, 0, 1)             # K 100
    for i, sp in enumerate(src):
        pw, ph = sp.rect.width, sp.rect.height
        w, h = pw + 2 * off, ph + 2 * off
        page = dst.new_page(width=w, height=h)
        page.show_pdf_page(pymupdf.Rect(off, off, off + pw, off + ph), src, i)
        for x in (t, w - t):          # 재단선: 세로
            for y0, y1 in ((t - gap - length, t - gap), (h - t + gap, h - t + gap + length)):
                page.draw_line((x, y0), (x, y1), color=black, width=0.25)
        for y in (t, h - t):          # 재단선: 가로
            for x0, x1 in ((t - gap - length, t - gap), (w - t + gap, w - t + gap + length)):
                page.draw_line((x0, y), (x1, y), color=black, width=0.25)
        for cx, cy in ((w / 2, off / 2), (w / 2, h - off / 2), (off / 2, h / 2), (w - off / 2, h / 2)):
            page.draw_line((cx - c, cy), (cx + c, cy), color=black, width=0.25)   # 가운데 맞춤표
            page.draw_line((cx, cy - c), (cx, cy + c), color=black, width=0.25)
        page.set_bleedbox(pymupdf.Rect(off, off, w - off, h - off))
        page.set_trimbox(pymupdf.Rect(t, t, w - t, h - t))
    dst.set_metadata({"title": "읽고 생각하고 표현하고 — 조판 시안", "creator": "book/print/build_print.py"})
    dst.save(out_pdf, garbage=3, deflate=True)


def write_proof_pdf(raw_pdf, out_pdf):
    """재단 크기로 잘라 낸 교정용(화면에서 실제 책 크기로 보인다)."""
    src, dst = pymupdf.open(raw_pdf), pymupdf.open()
    b = BLEED * MM
    for i, sp in enumerate(src):
        pw, ph = sp.rect.width, sp.rect.height
        page = dst.new_page(width=pw - 2 * b, height=ph - 2 * b)
        page.show_pdf_page(page.rect, src, i, clip=pymupdf.Rect(b, b, pw - b, ph - b))
    dst.save(out_pdf, garbage=3, deflate=True)


def font_report(pdf_path):
    reader = PdfReader(pdf_path)
    fonts = {}
    for page in reader.pages:
        res = page.get("/Resources") or {}
        for f in (res.get("/Font") or {}).values():
            f = f.get_object()
            name, sub = str(f.get("/BaseFont", "?")), str(f.get("/Subtype"))
            embedded = False
            if sub == "/Type0":
                d = f["/DescendantFonts"][0].get_object()
                fd = d.get("/FontDescriptor")
                embedded = bool(fd and any(k in fd.get_object() for k in ("/FontFile", "/FontFile2", "/FontFile3")))
            elif sub == "/Type3":
                embedded = True
            else:
                fd = f.get("/FontDescriptor")
                embedded = bool(fd and any(k in fd.get_object() for k in ("/FontFile", "/FontFile2", "/FontFile3")))
            fonts[name.split("+")[-1]] = (sub, embedded)
    return fonts, len(reader.pages)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--unit", default="unit2_narrative")
    ap.add_argument("--edition", choices=["student", "teacher", "both"], default="both")
    ap.add_argument("--no-placeholders", action="store_true", help="삽화 자리 상자를 빼고 조판")
    args = ap.parse_args()

    src_dir = BOOK / "content" / args.unit
    lessons = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(src_dir.glob("l[0-9][0-9].json"))]
    build_dir = BOOK / "print" / "build"
    out_dir = BOOK / "pilot"
    build_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    editions = ["student", "teacher"] if args.edition == "both" else [args.edition]
    ko = {"student": "학생용", "teacher": "교사용"}

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for ed in editions:
            html_path = build_dir / f"{args.unit}_{ed}.html"
            html_path.write_text(build_html(lessons, ed, not args.no_placeholders), encoding="utf-8")
            page = browser.new_page()
            page.emulate_media(media="print")
            page.set_viewport_size({"width": round(150 * 96 / 25.4), "height": 900})  # 판면 150mm
            page.goto(html_path.as_uri())
            page.evaluate("document.fonts.ready")
            over = page.evaluate(FIT_JS)
            page.evaluate("document.fonts.ready")
            raw = build_dir / f"{args.unit}_{ed}.raw.pdf"
            page.pdf(path=str(raw), prefer_css_page_size=True, print_background=True)
            page.close()

            base = f"문해력교과서_2단원_파일럿_{ko[ed]}"
            press, proof = out_dir / f"{base}_재단선.pdf", out_dir / f"{base}_교정용.pdf"
            write_press_pdf(raw, press)
            write_proof_pdf(raw, proof)

            fonts, n = font_report(raw)
            r = PdfReader(press).pages[0]
            print(f"\n[{ko[ed]}] {n}쪽 → {press.relative_to(ROOT)}")
            print(f"  용지 {float(r.mediabox.width) / MM:.0f}×{float(r.mediabox.height) / MM:.0f}mm, "
                  f"재단 {float(r.trimbox.width) / MM:.0f}×{float(r.trimbox.height) / MM:.0f}mm, "
                  f"재단 여백 {(float(r.bleedbox.width) - float(r.trimbox.width)) / MM / 2:.0f}mm")
            bad = [k for k, (sub, emb) in fonts.items() if not emb or sub == "/Type3"]
            print("  폰트: " + ", ".join(f"{k}({sub[1:]})" for k, (sub, _) in sorted(fonts.items())))
            print("  폰트 내장: " + ("모두 내장" if not bad else f"확인 필요 → {bad}"))
            print("  판면 넘침: " + ("없음" if not over else f"{len(over)}건 → {over[:5]}"))
            if n % 4:
                print(f"  참고: {n}쪽은 4의 배수가 아니다(제본 대수 맞출 때 {4 - n % 4}쪽 추가 필요).")
        browser.close()


if __name__ == "__main__":
    main()
