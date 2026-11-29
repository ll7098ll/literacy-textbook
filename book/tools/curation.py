# -*- coding: utf-8 -*-
"""
변환된 원고 다듬기.

normalize()  : 모든 차시에 공통으로 적용하는 규칙(안내 상자, 발문, 점검표 인식).
LESSON_RULES : 자동 인식이 어려운 차시별 전용 구조(순서 배열, 이야기 산, 첨삭 시범).

글자는 새로 쓰지 않는다. 변환기가 뽑아 둔 글자를 의미 단위로 다시 묶기만 한다.
삽화 지시문(illustration.brief)만 편집자가 새로 적는 항목이다.
"""
import re


def plain(runs):
    return "".join(r.get("t", "") for r in runs).strip()


def split_lines(runs):
    lines, cur = [], []
    for r in runs:
        if r.get("br"):
            lines.append(cur)
            cur = []
        else:
            cur.append(r)
    lines.append(cur)
    return [ln for ln in lines if ln]


def lstrip_runs(runs, prefix):
    """첫 글자 run 에서 prefix(예: '□')를 떼어 낸다."""
    runs = [dict(r) for r in runs]
    if runs and "t" in runs[0]:
        runs[0]["t"] = runs[0]["t"].lstrip()[len(prefix):].lstrip()
        if not runs[0]["t"]:
            runs.pop(0)
    return runs


# ── 공통 규칙 ───────────────────────────────────────────────────────────────
def strip_blank_brackets(obj):
    """'[ 빈칸 ]' 처럼 빈칸을 감싼 대괄호는 빈칸 자체가 자리 표시이므로 지운다."""
    if isinstance(obj, dict):
        for v in obj.values():
            strip_blank_brackets(v)
    elif isinstance(obj, list):
        if obj and all(isinstance(r, dict) for r in obj) and any("blank" in r for r in obj):
            for i, r in enumerate(obj):
                if "blank" not in r:
                    continue
                prev = obj[i - 1] if i else None
                nxt = obj[i + 1] if i + 1 < len(obj) else None
                if prev and "t" in prev and nxt and "t" in nxt                         and prev["t"].rstrip().endswith("[") and nxt["t"].lstrip().startswith("]"):
                    prev["t"] = prev["t"].rstrip()[:-1]
                    nxt["t"] = nxt["t"].lstrip()[1:]
            obj[:] = [r for r in obj if r.get("t", "x") != ""]
        for v in obj:
            strip_blank_brackets(v)


def normalize_blocks(blocks):
    out = []
    for b in blocks:
        if b["type"] == "box" and re.match(r"^\d+\.\s", plain(b["runs"])):
            b = {"type": "prompt", "runs": b["runs"]}
        elif b["type"] == "cards":
            cards = [c for c in b["items"] if "runs" in c]
            lines = [split_lines(c["runs"]) for c in cards]
            if cards and len(cards) == len(b["items"]) and all(
                    ls and all(plain(ln).startswith("□") for ln in ls) for ls in lines):
                b = {"type": "checklist", "groups": [
                    {"title": c.get("title", ""), "tone": c.get("tone"),
                     "items": [lstrip_runs(ln, "□") for ln in ls]}
                    for c, ls in zip(cards, lines)]}
        elif b["type"] == "group":
            b["blocks"] = normalize_blocks(b["blocks"])
        out.append(b)
    return out


def normalize(lesson):
    left = lesson["left"]
    if left and left[0]["type"] == "group" and left[0].get("layout") == "row" \
            and all(x["type"] == "box" for x in left[0]["blocks"]):
        boxes = left[0]["blocks"]
        note = {"type": "source_note", "runs": boxes[0]["runs"]}
        if len(boxes) > 1:
            note["badge"] = plain(boxes[1]["runs"])
        left[0] = note
    lesson["left"] = normalize_blocks(left)
    for act in lesson["activities"]:
        act["blocks"] = normalize_blocks(act["blocks"])
    return lesson


# ── 순서 배열 (3차시 활동 1) ───────────────────────────────────────────────
def to_sequence(blocks):
    """[안내 상자(㉮~㉲ 줄), 답 줄(빈칸 → 빈칸 …)] → sequence 블록."""
    out, i = [], 0
    while i < len(blocks):
        b = blocks[i]
        nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if b["type"] == "box" and nxt and nxt["type"] == "group" and nxt.get("layout") == "row":
            lines = split_lines(b["runs"])
            items = []
            for ln in lines[1:]:
                key = ln[0]["t"].strip()
                rest = [dict(r) for r in ln[1:]]
                if rest and "t" in rest[0]:
                    rest[0]["t"] = rest[0]["t"].lstrip()
                rest = [r for r in rest if r.get("t", "x") != ""]
                items.append({"key": key, "runs": rest})
            answer = []
            for r in nxt["blocks"][1]["runs"]:
                if "blank" in r:
                    m = re.match(r"^(\S+)\s*(?:\((.+)\))?$", r["blank"]["answer"])
                    answer.append({"key": m.group(1), "caption": m.group(2) or ""})
            out.append({
                "type": "sequence",
                "heading": plain(lines[0]).strip("[]"),
                "items": items,
                "prompt": plain(nxt["blocks"][0]["runs"]),
                "answer": answer,
            })
            i += 2
            continue
        out.append(b)
        i += 1
    return out


# ── 이야기 산 (3차시 활동 2) ───────────────────────────────────────────────
STAGE_LEVEL = {"발단": 1, "전개·위기": 2, "절정": 3, "결말": 1}


def to_story_mountain(blocks):
    out = []
    for b in blocks:
        grid = None
        if b["type"] == "group" and len(b["blocks"]) == 1 and b["blocks"][0].get("layout") == "grid":
            grid = b["blocks"][0]
        if not grid:
            out.append(b)
            continue
        stages = []
        for box in grid["blocks"]:
            lines = split_lines(box["runs"])
            m = re.match(r"^(\S)\s*(.+?)\s*\((.+)\)$", plain(lines[0]))
            stage = {"no": m.group(1), "name": m.group(2), "note": m.group(3),
                     "level": STAGE_LEVEL.get(m.group(2), 1)}
            rest = lines[1:]
            if rest and all(r.get("small") for r in rest[0] if "t" in r):
                stage["when"] = plain(rest[0]).strip("[]")
                rest = rest[1:]
            runs = []
            for ln in rest:
                if runs:
                    runs.append({"br": True})
                runs.extend(ln)
            stage["runs"] = runs
            stages.append(stage)
        out.append({"type": "story_mountain", "stages": stages})
    return out


# ── 2층 첨삭 줄공책 (16차시) ───────────────────────────────────────────────
def derive_fixes(line):
    """윗줄 교정 시범 글자에서 (교정 종류, 고친 말)을 뽑아 아랫줄 표시 구간에 잇는다."""
    marks = [i for i, r in enumerate(line["draft"]) if r.get("mark")]
    fixes = []
    for seg in line["edits"]:
        for part in re.split(r"\s+(?=∨)", seg):
            part = part.strip()
            if part.startswith("¶"):
                fixes.append({"op": "newline", "label": "줄바꿈"})
                continue
            m = re.search(r"\((.+?):\s*(.+)\)", part)
            if m:
                label, fix = m.group(1), m.group(2)
                if label == "삭제":
                    fixes.append({"op": "delete", "label": label, "fix": ""})
                else:
                    fixes.append({"op": "replace", "label": label, "fix": fix})
                continue
            m = re.match(r"^∨\s*(.+)$", part)
            if m:
                fixes.append({"op": "insert", "label": "삽입", "fix": m.group(1)})
    targeted = [f for f in fixes if f["op"] != "newline"]
    # 교정 수보다 표시 구간이 많으면 앞쪽 구간은 '함께 봐야 할 자리'(context)다
    spare = len(marks) - len(targeted)
    for k, f in enumerate(targeted):
        f["target"] = marks[spare + k] if spare + k < len(marks) and spare + k >= 0 else None
    if spare > 0 and targeted:
        targeted[0]["context"] = marks[:spare]
    return fixes


def curate_notebook(lesson):
    for b in lesson["left"]:
        if b["type"] != "revision_notebook":
            continue
        for para in b["paragraphs"]:
            for line in para["lines"]:
                line["fixes"] = derive_fixes(line)
        side = b.pop("side", [])
        boxes = []

        def collect(bs):
            for x in bs:
                if x["type"] == "group":
                    collect(x["blocks"])
                else:
                    boxes.append(x)
        collect(side)
        if boxes:
            b["clinic"] = {"title": plain(boxes[0]["runs"]), "items": [x["runs"] for x in boxes[1:-1]]}
            guide = plain(boxes[-1]["runs"])
            b["marks_guide"] = [
                {"sign": m.group(1), "name": m.group(2), "desc": m.group(3).strip()}
                for m in re.finditer(r"([^\s•:]+) \((.+?)\):\s*([^•]+)", guide.split(":", 1)[1])
            ]
    return lesson


# ── 차시별 규칙 ─────────────────────────────────────────────────────────────
def u2_l01(lesson):
    lesson["illustration"] = {
        "status": "placeholder",
        "brief": "급식 시간 교실 배식대 앞. 아이들이 꼴뚜기조림을 피해 지나가고 담임 선생님이 다가오는 장면.",
    }
    return lesson


def u2_l03(lesson):
    acts = lesson["activities"]
    acts[0]["blocks"] = to_sequence(acts[0]["blocks"])
    acts[1]["blocks"] = to_story_mountain(acts[1]["blocks"])
    lesson["illustration"] = {
        "status": "placeholder",
        "brief": "미술 자습 시간. 빈 옆자리의 바닷속 그림에 새끼 오징어를 그려 넣는 아이의 뒷모습.",
    }
    return lesson


def u2_l16(lesson):
    return curate_notebook(lesson)


LESSON_RULES = {"u2-l01": u2_l01, "u2-l03": u2_l03, "u2-l16": u2_l16}


def walk(obj):
    if isinstance(obj, dict):
        if "blank" in obj or "open" in obj:
            yield obj
        for v in obj.values():
            yield from walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v)


def assign_ids(lesson):
    nb = no = ns = 0
    for r in walk({k: lesson[k] for k in ("left", "activities")}):
        if "blank" in r:
            nb += 1
            r["blank"]["id"] = f"b{nb:02d}"
        else:
            no += 1
            r["open"]["id"] = f"o{no:02d}"
    for act in lesson["activities"]:
        for b in act["blocks"]:
            if b["type"] == "sequence":
                ns += 1
                b["id"] = f"s{ns:02d}"
    lesson["counts"] = {"blanks": nb, "opens": no, "sequences": ns}
    return lesson


def apply(lesson):
    lesson = normalize(lesson)
    strip_blank_brackets({k: lesson[k] for k in ("left", "activities")})
    rule = LESSON_RULES.get(lesson["id"])
    if rule:
        lesson = rule(lesson)
    return assign_ids(lesson)
