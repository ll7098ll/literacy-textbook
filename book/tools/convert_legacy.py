# -*- coding: utf-8 -*-
"""
기존 차시 원고(data/units/*/lessons_all.json 의 HTML 조각)를
디자인과 분리된 구조화 원고(book/content/<unit>/lNN.json)로 변환한다.

    python book/tools/convert_legacy.py --report           # 80차시 전체 변환 가능성 점검만
    python book/tools/convert_legacy.py --unit unit2_narrative --lessons 1 3 16

원칙
- 글자·정답은 한 글자도 새로 쓰지 않고 원고에서만 가져온다.
- 인라인 스타일·글자 크기·색은 버린다(표현은 종이책/디지털 렌더러가 정한다).
- 이모지는 버리고, 원문자 문단 번호(➊)는 {"ref": n} 으로 바꾼다.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from html_builder import UNIT_META  # noqa: E402  (단원 제목·색·핵심 질문 재사용)

GENRE_BY_UNIT = {m["unit_id"]: g for g, m in UNIT_META.items()}

# ── 글자 정리 ────────────────────────────────────────────────────────────────
REF_DIGITS = {chr(0x278A + i): i + 1 for i in range(10)}        # ➊ … ➓
REF_DIGITS.update({chr(0x2776 + i): i + 1 for i in range(10)})  # ❶ … ❿
ARROWS = {"➔": "→", "➜": "→", "➡": "→", "⬅": "←", "⏝": "⌒", "═": "〓"}
EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF☀-❵➀-➉➕-➿"
    "⬀-⯿⏩-⏺️‍]"
)
REF_SPLIT = re.compile("([" + "".join(REF_DIGITS) + "])")


def clean_text(s: str) -> str:
    for a, b in ARROWS.items():
        s = s.replace(a, b)
    s = EMOJI.sub("", s)
    s = s.replace(" ", " ")
    return re.sub(r"\s+", " ", s)


# ── 인라인(run) 변환 ─────────────────────────────────────────────────────────
def emit_text(raw, st, out):
    for piece in REF_SPLIT.split(raw):
        if piece in REF_DIGITS:
            out.append({"ref": REF_DIGITS[piece]})
            continue
        t = clean_text(piece)
        if not t:
            continue
        run = {"t": t}
        for k in ("b", "u", "small", "mark"):
            if st.get(k):
                run[k] = st[k]
        out.append(run)


def accept_list(answer: str):
    """빈칸 자동 채점용 허용 답. 편집자가 검토해 보완하는 초안이다."""
    core = re.sub(r"\s*\(.*?\)", "", answer).strip()
    acc = [answer]
    if core and core != answer:
        acc.append(core)
    stripped = core.lstrip("-")
    if stripped and stripped != core:
        acc.append(stripped)
    return acc


def make_blank(node):
    ans = clean_text(node.get_text()).strip()
    blank = {"answer": ans, "accept": accept_list(ans)}
    if "," in ans and "(" not in ans:
        blank["any_of"] = [p.strip() for p in ans.split(",") if p.strip()]
    return {"blank": blank}


def make_open(node):
    ans_node = node.find(class_="t-ans")
    ans = clean_text(ans_node.get_text()).strip() if ans_node else ""
    label_parts = []
    for ch in node.children:
        if isinstance(ch, NavigableString) and not isinstance(ch, Comment):
            label_parts.append(str(ch))
        elif isinstance(ch, Tag) and "t-ans" not in (ch.get("class") or []):
            label_parts.append(ch.get_text())
    label = clean_text("".join(label_parts)).strip()
    o = {"answer": ans}
    if label:
        o["label"] = label
    return {"open": o}


def inline(node, st=None, out=None):
    st = st or {}
    out = [] if out is None else out
    for ch in node.children:
        if isinstance(ch, Comment):
            continue
        if isinstance(ch, NavigableString):
            emit_text(str(ch), st, out)
            continue
        cls = ch.get("class") or []
        if ch.name == "br":
            out.append({"br": True})
            continue
        if "p-num" in cls:
            continue
        if "blank-slot" in cls:
            out.append(make_blank(ch))
            continue
        if "pencil-line" in cls:
            out.append(make_open(ch))
            continue
        st2 = dict(st)
        mk = next((c for c in cls if c.startswith("mk-")), None)
        if mk:
            st2["mark"] = mk[3:]
        if ch.name in ("strong", "b"):
            st2["b"] = True
        if ch.name == "u":
            st2["u"] = True
        style = ch.get("style", "")
        if ch.name == "span" and "font-size" in style and "color" in style:
            st2["small"] = True
        if ch.name == "div":
            if out and not out[-1].get("br"):
                out.append({"br": True})
            inline(ch, st2, out)
            out.append({"br": True})
            continue
        inline(ch, st2, out)
    return out


def tidy(runs):
    """인접한 같은 속성 글자 합치기, 앞뒤 공백·줄바꿈 정리."""
    merged = []
    for r in runs:
        if "t" in r and merged and "t" in merged[-1] and \
                {k: v for k, v in r.items() if k != "t"} == {k: v for k, v in merged[-1].items() if k != "t"}:
            merged[-1]["t"] += r["t"]
        else:
            merged.append(dict(r))
    # 줄바꿈 앞뒤 공백 제거
    for i, r in enumerate(merged):
        if "t" not in r:
            continue
        if i == 0 or merged[i - 1].get("br"):
            r["t"] = r["t"].lstrip()
        if i == len(merged) - 1 or merged[i + 1].get("br"):
            r["t"] = r["t"].rstrip()
    merged = [r for r in merged if not ("t" in r and r["t"] == "")]
    while merged and merged[0].get("br"):
        merged.pop(0)
    while merged and merged[-1].get("br"):
        merged.pop()
    out = []
    for r in merged:  # 연속 줄바꿈 하나로
        if r.get("br") and out and out[-1].get("br"):
            continue
        out.append(r)
    return out


def runs_of(node):
    return tidy(inline(node))


def plain(runs):
    return "".join(r.get("t", "") for r in runs).strip()


def split_title(runs):
    """'굵은 제목 + 줄바꿈 + 내용' 꼴이면 (제목, 나머지)로 가른다."""
    title = []
    i = 0
    while i < len(runs) and "t" in runs[i] and runs[i].get("b"):
        title.append(runs[i]["t"])
        i += 1
    if title and i < len(runs) and runs[i].get("br"):
        return "".join(title).strip(), runs[i + 1:]
    return None, runs


# ── 블록 변환 ───────────────────────────────────────────────────────────────
BLOCK_TAGS = ("div", "table")
STATS = {"generic_box": 0, "generic_group": 0}


def convert_passage(table):
    ths = table.find("thead").find_all("th") if table.find("thead") else []
    block = {"type": "passage", "sections": []}
    if ths:
        block["heading"] = clean_text(ths[0].get_text()).strip()
    if len(ths) > 1:
        block["wing_heading"] = clean_text(ths[1].get_text()).strip()
    for tr in table.find("tbody").find_all("tr", recursive=False):
        sec = {"paragraphs": [], "notes": []}
        text_col = tr.find(class_="text-col")
        wing_col = tr.find(class_="wing-col")
        if text_col:
            for p in text_col.find_all("p", recursive=False):
                para = {}
                pn = p.find(class_="p-num")
                if pn:
                    ch = pn.get_text().strip()[:1]
                    if ch in REF_DIGITS:
                        para["n"] = REF_DIGITS[ch]
                para["runs"] = runs_of(p)
                sec["paragraphs"].append(para)
            # <p> 밖에 놓인 요소(삽입 상자 등)도 보존한다
            extra = [c for c in text_col.children if isinstance(c, Tag) and c.name != "p"]
            if extra:
                sec["inserts"] = convert_blocks(extra)
        if wing_col:
            for box in wing_col.find_all(class_="wing-box", recursive=False):
                sec["notes"].append(convert_note(box))
        block["sections"].append(sec)
    return block


def convert_note(box):
    cls = box.get("class") or []
    kind = next((c for c in cls if c != "wing-box"), "note")
    note = {"kind": {"guide": "think_aloud", "question": "together"}.get(kind, kind)}
    title_el = box.find(class_="wing-box-title", recursive=False)
    if title_el:
        chip = title_el.find(class_="role-chip")
        if chip:
            note["grr"] = clean_text(chip.get_text()).strip()
            chip.extract()
        note["title"] = clean_text(title_el.get_text()).strip()
        title_el.extract()
    rows = box.find_all(class_="think-row", recursive=False)
    if rows:
        note["steps"] = []
        for row in rows:
            tag = row.find(class_="think-tag")
            tag_text = clean_text(tag.get_text()).strip(" []") if tag else ""
            if tag:
                tag.extract()
            note["steps"].append({"tag": tag_text, "runs": runs_of(row)})
            row.extract()
    divs = [c for c in box.children if isinstance(c, Tag) and c.name == "div"]
    loose = [c for c in box.children
             if not (isinstance(c, Tag) and c.name == "div")
             and not isinstance(c, Comment) and str(c).strip()]
    if divs and not loose:
        note["items"] = []
        for d in divs:
            title, rest = split_title(runs_of(d))
            item = {"runs": rest}
            if title:
                item["title"] = title
            note["items"].append(item)
    else:
        runs = runs_of(box)
        if runs:
            if "title" not in note:
                title, runs = split_title(runs)
                if title:
                    note["title"] = title
            note["runs"] = runs
    return note


def convert_table(table):
    block = {"type": "table", "head": [], "rows": []}
    thead = table.find("thead")
    if thead:
        widths = []
        for th in thead.find_all("th"):
            block["head"].append(runs_of(th))
            m = re.search(r"width:\s*([\d.]+)%", th.get("style", ""))
            widths.append(float(m.group(1)) if m else None)
        if all(w is not None for w in widths):
            block["widths"] = widths
    body = table.find("tbody") or table
    for tr in body.find_all("tr", recursive=False):
        row = []
        for td in tr.find_all(["td", "th"], recursive=False):
            cell = {"runs": runs_of(td)}
            for attr in ("colspan", "rowspan"):
                if td.get(attr):
                    cell[attr] = int(td[attr])
            row.append(cell)
        block["rows"].append(row)
    return block


def convert_cards(div):
    block = {"type": "cards", "items": []}
    for ch in div.find_all(recursive=False):
        cls = ch.get("class") or []
        if "inf-symbol" in cls:
            block["items"].append({"symbol": clean_text(ch.get_text()).strip()})
        else:
            title, rest = split_title(runs_of(ch))
            card = {"runs": rest}
            if title:
                card["title"] = title
            tone = next((c for c in cls if re.fullmatch(r"c\d", c)), None)
            if tone:
                card["tone"] = tone
            block["items"].append(card)
    return block


def convert_notebook(div):
    """2층 첨삭 줄공책: 아랫줄 초고 + 윗줄 교정 시범."""
    block = {"type": "revision_notebook", "paragraphs": []}
    pane = div.find(class_="notebook-pane")
    for pb in pane.find_all(class_="nb-para-block", recursive=False):
        tag = pb.find(class_="nb-para-tag")
        sub = tag.find("span") if tag else None
        sub_text = clean_text(sub.get_text()).strip() if sub else ""
        if sub:
            sub.extract()
        para = {"tag": clean_text(tag.get_text(" ")).strip() if tag else "", "lines": []}
        if sub_text:
            para["sub"] = sub_text
        for dl in pb.find_all(class_="nb-double-line"):
            upper = dl.find(class_="nb-upper-edit")
            lower = dl.find(class_="nb-lower-write")
            raw = EMOJI.sub("", upper.get_text()) if upper else ""
            for a, b in ARROWS.items():
                raw = raw.replace(a, b)
            segs = [s.strip() for s in re.split(r"(?: \s*){2,}|\s{3,}", raw) if s.strip()]
            para["lines"].append({"edits": segs, "draft": runs_of(lower) if lower else []})
        block["paragraphs"].append(para)
    side = [c for c in div.find_all(recursive=False) if "notebook-pane" not in (c.get("class") or [])]
    if side:
        block["side"] = convert_blocks(side)
    return block


def layout_of(style: str):
    if "grid-template-columns" in style:
        m = re.search(r"grid-template-columns:\s*([^;]+)", style)
        cols = m.group(1).strip()
        rep = re.match(r"repeat\((\d+)", cols)
        n = int(rep.group(1)) if rep else len(cols.split())
        return {"layout": "grid", "cols": n}
    if "display:flex" in style.replace(" ", "") and "flex-direction:column" not in style.replace(" ", ""):
        return {"layout": "row"}
    return {"layout": "stack"}


def convert_blocks(nodes):
    """블록 노드 목록 → 블록 목록. 인라인 조각은 모아서 box 로 만든다."""
    out = []
    pending = []

    def flush():
        if not pending:
            return
        holder = BeautifulSoup("<x></x>", "html.parser").x
        for p in pending:
            holder.append(p.extract() if isinstance(p, Tag) else NavigableString(str(p)))
        pending.clear()
        runs = runs_of(holder)
        if runs:
            out.append({"type": "box", "runs": runs})

    for n in list(nodes):
        if isinstance(n, Comment):
            continue
        if isinstance(n, NavigableString):
            if str(n).strip():
                pending.append(n)
            continue
        cls = n.get("class") or []
        if n.name not in BLOCK_TAGS:
            pending.append(n)
            continue
        flush()
        if n.name == "table" and "wing-reading-table" in cls:
            out.append(convert_passage(n))
        elif n.name == "table":
            out.append(convert_table(n))
        elif "inference-row" in cls:
            out.append(convert_cards(n))
        elif "draft-revision-grid" in cls:
            out.append(convert_notebook(n))
        else:
            style = n.get("style", "")
            lay = layout_of(style)
            has_block_kids = any(isinstance(c, Tag) and c.name in BLOCK_TAGS for c in n.children)
            if has_block_kids or lay["layout"] == "row":
                kids = list(n.children)
                if lay["layout"] == "row" and not has_block_kids:
                    # flex 행의 span 들은 각각 한 칸이다
                    parts = []
                    for c in kids:
                        if isinstance(c, Tag):
                            r = runs_of(c)
                            if r:
                                parts.append({"type": "box", "runs": r})
                    blocks = parts
                else:
                    blocks = convert_blocks(kids)
                STATS["generic_group"] += 1
                out.append({"type": "group", **lay, "blocks": blocks})
            else:
                STATS["generic_box"] += 1
                out.append({"type": "box", "runs": runs_of(n)})
    flush()
    return out


def fragment(html):
    return BeautifulSoup(html or "", "html.parser")


# ── 차시 단위 변환 ──────────────────────────────────────────────────────────
def walk_runs(obj):
    """문서 순서대로 모든 run 을 내놓는다."""
    if isinstance(obj, dict):
        if "blank" in obj or "open" in obj:
            yield obj
        for v in obj.values():
            yield from walk_runs(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk_runs(v)


def convert_lesson(unit_id, lesson_no, raw, hier):
    genre = GENRE_BY_UNIT[unit_id]
    meta = UNIT_META[genre]
    lesson = {
        "schema": "book-lesson/1",
        "id": f"u{meta['unit_no']}-l{lesson_no:02d}",
        "unit": {
            "no": meta["unit_no"], "id": unit_id, "genre": genre,
            "title": clean_text(meta["unit_title"]).strip(),
            "subtitle": meta["unit_subtitle"],
            "essential_question": meta["essential_question"],
            "color": {"main": meta["color_main"], "sub": meta["color_sub"],
                      "line": meta["color_line"], "bg": meta["color_bg"]},
        },
        "lesson_no": lesson_no,
        "of": 16,
        "code": hier["code"],
        "layer": hier["layer_code"],
        "domain": hier["domain"],
        "title": clean_text(raw.get("lesson_title", hier["sub_skill_name"])).strip(),
        "standards": re.findall(r"\[([^\]]+)\]", raw.get("std_badge", "")),
        "goal": clean_text(raw.get("student_goal", "")).strip(),
        "marking_legend": [
            {"mark": cls[3:] if cls.startswith("mk-") else cls, "label": label, "desc": clean_text(desc).strip()}
            for cls, label, desc in raw.get("marking_items", [])
        ],
        "left": convert_blocks(fragment(raw.get("left_page_body_html")).contents),
        "activities": [],
        "bridges": [clean_text(raw.get("arrow_1_to_2", "")).strip(), clean_text(raw.get("arrow_2_to_3", "")).strip()],
    }
    for i in (1, 2, 3):
        act = raw.get(f"activity_{i}", {})
        tag = act.get("tag", "")
        lesson["activities"].append({
            "no": i,
            "step": clean_text(re.sub(r"\(?\[[^\]]+\]\)?", "", tag)).strip(" ()"),
            "standards": re.findall(r"\[([^\]]+)\]", tag),
            "title": clean_text(act.get("title", "")).strip(),
            "blocks": convert_blocks(fragment(act.get("body_html")).contents),
        })
    seed = raw.get("writing_seed", {})
    lesson["seed"] = {
        "transfer": clean_text(seed.get("transfer_tag", "")).strip(),
        "prompt": clean_text(seed.get("prompt", "")).strip(),
        "placeholder": clean_text(seed.get("placeholder", "")).strip(),
        "answer": clean_text(seed.get("example_answer", "")).strip(),
    }
    lesson["self_check"] = [clean_text(c).strip() for c in raw.get("self_check", [])]
    lesson["teacher"] = convert_teacher(raw.get("teacher_guide", {}))

    # 빈칸·서술형에 안정적인 식별자 부여 (디지털 저장 키, 종이책 정답 대조용)
    nb = no = 0
    for r in walk_runs({k: lesson[k] for k in ("left", "activities")}):
        if "blank" in r:
            nb += 1
            r["blank"]["id"] = f"b{nb:02d}"
        else:
            no += 1
            r["open"]["id"] = f"o{no:02d}"
    lesson["counts"] = {"blanks": nb, "opens": no}
    return lesson


def convert_teacher(tg):
    def txt(k):
        return clean_text(tg.get(k, "")).strip()
    out = {
        "board_plan": txt("board_plan_summary"),
        "intro": txt("intro_5min"),
        "think_aloud_script": txt("ido_think_aloud_script"),
        "qa": [{k: clean_text(v).strip() for k, v in q.items()} for q in tg.get("wedo_qa_list", [])],
        "wrapup": txt("youdo_and_wrapup"),
        "misconceptions": [{k: clean_text(v).strip() for k, v in m.items()} for m in tg.get("misconceptions", [])],
        "support": txt("scaffolding_down"),
        "extension": txt("scaffolding_up"),
        "rubric": {k: clean_text(v).strip() for k, v in tg.get("rubric", {}).items()},
    }
    return out


def source_answer_count(raw):
    html = raw.get("left_page_body_html", "") + "".join(raw.get(f"activity_{i}", {}).get("body_html", "") for i in (1, 2, 3))
    return html.count('class="t-ans"')


def load_unit(unit_id):
    lessons = json.loads((ROOT / "data" / "units" / unit_id / "lessons_all.json").read_text(encoding="utf-8"))
    hier = json.loads((ROOT / "data" / "g6_master_hierarchy.json").read_text(encoding="utf-8"))
    return lessons, hier["genres"][GENRE_BY_UNIT[unit_id]]


def report():
    total = ok = 0
    print(f"{'단원':22} {'차시':>4} {'정답 슬롯(원고)':>14} {'변환됨':>8} {'일치':>4}")
    for unit_id in sorted(GENRE_BY_UNIT):
        lessons, hier = load_unit(unit_id)
        u_ok = u_src = u_out = 0
        for i, raw in enumerate(lessons):
            les = convert_lesson(unit_id, i + 1, raw, hier[i])
            src = source_answer_count(raw)
            got = les["counts"]["blanks"] + les["counts"]["opens"]
            total += 1
            u_src += src
            u_out += got
            if src == got:
                ok += 1
                u_ok += 1
            else:
                print(f"  ! {unit_id} {i + 1}차시: 원고 {src} / 변환 {got}")
        print(f"{unit_id:22} {len(lessons):>4} {u_src:>14} {u_out:>8} {u_ok:>3}/{len(lessons)}")
    print(f"\n정답 슬롯 수가 원고와 일치하는 차시: {ok}/{total}")
    print(f"전용 규칙 없이 일반 상자로 옮긴 요소: box {STATS['generic_box']}개, group {STATS['generic_group']}개 "
          f"(차시별 다듬기 대상)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--unit", default="unit2_narrative")
    ap.add_argument("--lessons", nargs="*", type=int, default=[1, 3, 16])
    args = ap.parse_args()
    if args.report:
        report()
        return

    import curation  # 차시별 다듬기 규칙
    lessons, hier = load_unit(args.unit)
    out_dir = ROOT / "book" / "content" / args.unit
    out_dir.mkdir(parents=True, exist_ok=True)
    for n in args.lessons:
        raw = lessons[n - 1]
        les = convert_lesson(args.unit, n, raw, hier[n - 1])
        les = curation.apply(les)
        src = source_answer_count(raw)
        got = sum(1 for _ in walk_runs({k: les[k] for k in ("left", "activities")}))
        seq = sum(len(b.get("answer", [])) for a in les["activities"] for b in a["blocks"] if b["type"] == "sequence")
        assert src == got + seq, f"{n}차시 정답 슬롯 불일치: 원고 {src}, 변환 {got}+{seq}"
        path = out_dir / f"l{n:02d}.json"
        path.write_text(json.dumps(les, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{path.relative_to(ROOT)}  빈칸 {les['counts']['blanks']}  서술형 {les['counts']['opens']}")

    genre = GENRE_BY_UNIT[args.unit]
    index = {
        "unit": {"no": UNIT_META[genre]["unit_no"], "id": args.unit, "genre": genre,
                 "title": clean_text(UNIT_META[genre]["unit_title"]).strip(),
                 "subtitle": UNIT_META[genre]["unit_subtitle"],
                 "essential_question": UNIT_META[genre]["essential_question"]},
        "lessons": [{"no": i + 1, "layer": hier[i]["layer_code"], "domain": hier[i]["domain"],
                     "title": clean_text(lessons[i].get("lesson_title", "")).strip(),
                     "available": (out_dir / f"l{i + 1:02d}.json").exists()} for i in range(len(lessons))],
    }
    (out_dir / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
