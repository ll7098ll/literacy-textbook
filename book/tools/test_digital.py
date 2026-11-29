# -*- coding: utf-8 -*-
"""디지털 교과서 상호작용 점검:  python book/tools/test_digital.py [주소] [스크린샷 폴더]
개발 서버(npm --prefix book run dev)가 떠 있어야 한다."""
import sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5183"
SHOTS = sys.argv[2] if len(sys.argv) > 2 else None
sys.stdout.reconfigure(encoding="utf-8")
results = []

WORD_CENTER_JS = """([pid, word]) => {
  for (const el of document.querySelectorAll(`[data-pid='${pid}'] [data-s]`)) {
    const i = el.textContent.indexOf(word);
    if (i < 0) continue;
    const r = document.createRange();
    r.setStart(el.firstChild, i);
    r.setEnd(el.firstChild, i + word.length);
    const b = r.getBoundingClientRect();
    return { x0: b.left + 1, x1: b.right - 1, x: b.left + b.width / 2, y: b.top + b.height / 2 };
  }
  return null;
}"""


def check(name, cond, detail=""):
    results.append(bool(cond))
    print(("  통과  " if cond else "  실패  ") + name + (f"  ({detail})" if detail else ""))


def shot(page, name):
    if SHOTS:
        page.screenshot(path=f"{SHOTS}/{name}.png")


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    ctx = browser.new_context(viewport={"width": 1366, "height": 900})   # 태블릿 가로·전자칠판 가정
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))

    print("[첫 화면]")
    page.goto(URL + "/#/")
    page.wait_for_selector(".lesson-grid")
    check("16개 차시 카드", page.locator(".lesson-grid > li").count() == 16)
    check("열린 차시 3개(1·3·16)", page.locator("a.lesson-card").count() == 3)
    shot(page, "d1_home")

    print("[1차시 · 표시하며 읽기]")
    page.goto(URL + "/#/l/1")
    page.wait_for_selector(".para")
    para = page.locator("[data-pid='0-0']")
    pos = page.evaluate(WORD_CENTER_JS, ["0-0", "길이찬"])
    page.mouse.click(pos["x"], pos["y"])
    page.wait_for_timeout(100)
    got = para.locator(".mk-person").first.text_content() if para.locator(".mk-person").count() else ""
    check("낱말을 누르면 동그라미 표시", para.locator(".mk-person").count() == 1, got)
    page.get_by_role("button", name="네모").click()
    seg = page.evaluate(WORD_CENTER_JS, ["0-0", "급식 반찬"])
    page.mouse.move(seg["x0"], seg["y"])
    page.mouse.down()
    page.mouse.move(seg["x1"], seg["y"], steps=6)
    page.mouse.up()
    page.wait_for_timeout(150)
    got = para.locator(".mk-bg").first.text_content() if para.locator(".mk-bg").count() else ""
    check("끌어서 고르면 네모 표시", para.locator(".mk-bg").count() == 1, got)
    page.get_by_role("button", name="모범 표시와 비교").click()
    score = page.locator(".tool em").all_text_contents()
    check("모범 표시와 비교하면 찾은 수가 나온다",
          len(score) == 4 and score[0].startswith("1/") and score[1].startswith("1/"), " ".join(score))
    check("못 찾은 모범 표시는 점선으로 안내", page.locator(".model-missed").count() > 10)
    shot(page, "d2_marking_compare")
    page.get_by_role("button", name="지우개").click()
    pos = page.evaluate(WORD_CENTER_JS, ["0-0", "길이찬"])
    page.mouse.click(pos["x"], pos["y"])
    page.wait_for_timeout(100)
    check("지우개로 표시 지우기", para.locator(".mk-person").count() == 0)

    print("[1차시 · 날개와 빈칸]")
    note = page.locator(".note.think_aloud").first
    check("사고구술은 한 단계부터", note.locator(".step").count() == 1)
    note.get_by_role("button", name="다음 생각 보기").click()
    check("다음 생각 보기로 한 단계씩 열림", note.locator(".step").count() == 2)
    wing_blank = page.locator(".note.together input").first
    wing_blank.fill("두 달 전")
    wing_blank.blur()
    check("틀린 답은 다시 읽어 보라고 안내", page.locator(".note.together .blank.no").count() == 1)
    wing_blank.fill("한달쯤 전")
    wing_blank.blur()
    check("띄어쓰기가 달라도 정답 처리", page.locator(".note.together .blank.ok").count() == 1)
    page.locator(".note.together .pref").first.click()
    page.wait_for_timeout(700)
    check("문단 번호를 누르면 그 문단이 강조", page.locator(".para.flash").count() == 1)

    print("[1차시 · 서술형과 씨앗]")
    first_open = page.locator(".pane.right .open").first
    first_open.locator("textarea").fill("남을 낮추어 부르는 느낌이 생생하게 난다.")
    first_open.get_by_role("button", name="예시 답안과 비교하기").click()
    check("쓴 뒤에 예시 답안이 열린다", page.locator(".pane.right .exemplar").count() == 1)
    shot(page, "d3_activity_open")
    page.get_by_role("tab", name="씨앗 · 점검").click()
    page.locator(".seed textarea").fill("화들짝, 뒷걸음질, 아랫입술")
    page.locator(".selfcheck input").first.check()
    pct = int(page.locator(".ring span").text_content().rstrip("%"))
    check("진도율이 올라간다", pct > 0, f"{pct}%")

    print("[3차시 · 순서 배열과 이야기 산]")
    page.goto(URL + "/#/l/3")
    page.wait_for_selector(".sequence")
    for key in ["㉮", "㉯", "㉰", "㉱", "㉲"]:            # 글에 나온 순서 그대로 → 오답
        page.locator(".seq-item", has_text=key).first.click()
    page.get_by_role("button", name="순서 확인하기").click()
    ok_n, no_n = page.locator(".seq-slot.ok").count(), page.locator(".seq-slot.no").count()
    check("틀린 순서는 칸별로 표시", no_n >= 3 and ok_n >= 1, f"맞음 {ok_n} / 틀림 {no_n}")
    for i in range(5):
        page.locator(".seq-slot").nth(i).click()
    for key in ["㉯", "㉰", "㉱", "㉮", "㉲"]:
        page.locator(".seq-item", has_text=key).first.click()
    page.get_by_role("button", name="순서 확인하기").click()
    check("바른 순서는 통과",
          page.locator(".seq-slot.ok").count() == 5 and page.locator(".row-actions .ok-text").count() == 1)
    shot(page, "d4_sequence")
    page.get_by_role("tab", name="활동 2").click()
    check("이야기 산 4단계", page.locator(".stage").count() == 4 and page.locator(".mountain svg circle").count() == 4)
    stage_in = page.locator(".stage input").first
    stage_in.fill("김소정")
    stage_in.blur()
    check("이야기 산 빈칸 채점", page.locator(".stage .blank.ok").count() == 1)
    shot(page, "d5_mountain")

    print("[16차시 · 2층 첨삭 줄공책]")
    page.goto(URL + "/#/l/16")
    page.wait_for_selector(".notebook")
    n_targets = page.locator(".nb-target").count()
    check("고칠 곳 8군데가 눌림 단추(교정 시범 수와 같음)", n_targets == 8, str(n_targets))
    page.locator(".nb-target", has_text="숨긴다.").click()
    page.locator(".nb-editor input").fill("숨겼다.")
    page.get_by_role("button", name="윗줄에 적기").click()
    line = page.locator(".nb-line").nth(1)
    check("고친 말이 윗줄에 적힌다", "숨겼다." in line.locator(".nb-edit").text_content())
    check("선생님 시범과 견주어 준다", "시제 교정" in line.locator(".nb-model").text_content())
    shot(page, "d6_notebook")
    page.get_by_role("tab", name="씨앗 · 점검").click()
    check("앞 차시 씨앗이 쓰기 차시에 소환", "화들짝" in page.locator(".seed-recall").text_content())
    page.get_by_role("button", name="씨앗 보관함").click()
    check("씨앗 보관함 서랍", page.locator(".seed-row").count() == 3 and page.locator(".seed-row.empty").count() == 2)
    page.get_by_role("button", name="닫기").click()

    print("[저장 · 교사용 · 좁은 화면]")
    page.goto(URL + "/#/l/1")
    page.reload()
    page.wait_for_selector(".para")
    check("새로 고쳐도 답과 표시가 남는다",
          page.locator(".note.together .blank.ok").count() == 1 and page.locator("[data-pid='0-0'] .mk-bg").count() == 1)
    page.get_by_label("교사용 보기").check()
    n_ans = page.locator(".blank.is-answer").count()
    check("교사용: 날개·활동 1 빈칸 정답 표시", n_ans == 6, str(n_ans))
    check("교사용: 지문에 모범 표시", page.locator("[data-pid='0-0'] .mk-highlight").count() >= 5)
    check("교사용: 수업 흐름 패널", page.locator(".teacher-panel").count() == 1)
    shot(page, "d7_teacher")
    page.get_by_label("교사용 보기").uncheck()
    for w, h, name in ((820, 1180, "태블릿 세로"), (390, 844, "휴대폰")):
        page.set_viewport_size({"width": w, "height": h})
        page.wait_for_timeout(200)
        over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check(f"{name}({w}px)에서 가로 넘침 없음", over <= 1, f"{over}px")
        shot(page, f"d8_{w}")
    check("콘솔 오류 없음", not errors, "; ".join(errors[:3]))
    browser.close()

print(f"\n{sum(results)}/{len(results)} 통과")
sys.exit(0 if all(results) else 1)
