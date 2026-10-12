# -*- coding: utf-8 -*-
"""
전 5단원 · 80차시(160쪽) 통합 학생용 교과서, 통합 교사용 지도서 및 마스터 포털(index.html) 생성 스크립트
"""

import os
import json
from scripts.html_builder import (
    UNIT_META,
    MASTER_CSS,
    JS_CONTROLS,
    load_master_hierarchy,
    render_student_spread,
    render_teacher_guide_spread,
    build_unit_html_files,
)

GENRE_ORDER = ["시", "이야기", "수필", "설명문", "논설문"]


def build_all_master_outputs(out_dir="output"):
    os.makedirs(out_dir, exist_ok=True)
    hier_all = load_master_hierarchy()

    all_student_spreads = []
    all_teacher_spreads = []
    unit_summary_cards = []
    syllabus_rows = []

    total_lessons_loaded = 0

    for g_name in GENRE_ORDER:
        meta = UNIT_META[g_name]
        u_id = meta["unit_id"]
        u_no = meta["unit_no"]
        hier_genre = hier_all["genres"][g_name]

        lessons_json_path = os.path.join("data", "units", u_id, "lessons_all.json")
        if os.path.exists(lessons_json_path):
            with open(lessons_json_path, encoding="utf-8") as f:
                lessons_list = json.load(f)
        else:
            lessons_list = []

        # 단원별 개별 HTML 파일도 최신 상태로 재빌드
        if lessons_list:
            build_unit_html_files(g_name, lessons_list, out_dir=out_dir)
            total_lessons_loaded += len(lessons_list)

        start_p = meta["start_page"]
        end_p = start_p + 31

        # 단원 요약 카드 (index.html 용)
        unit_summary_cards.append(f"""
        <div class="u-card" style="border-top: 5px solid {meta['color_main']};">
          <div class="u-card-head">
            <span class="u-badge" style="background:{meta['color_main']};">{meta['unit_title']}</span>
            <span class="u-pages">교과서 {start_p}~{end_p}쪽 (16차시 · 32쪽)</span>
          </div>
          <h3>{meta['unit_subtitle']}</h3>
          <p class="u-eq">🔑 <strong>핵심 질문:</strong> “{meta['essential_question']}”</p>
          <div class="u-links">
            <a class="u-btn student" style="background:{meta['color_main']};" href="{u_id}_student_textbook.html">📘 학생용 교과서 열기 (32쪽)</a>
            <a class="u-btn teacher" href="{u_id}_teacher_guide.html">👩‍🏫 교사용 지도서 열기 (16차시)</a>
          </div>
        </div>
        """)

        for idx, hier_item in enumerate(hier_genre):
            l_no = idx + 1
            global_l_no = (u_no - 1) * 16 + l_no
            l_data = lessons_list[idx] if idx < len(lessons_list) else {}
            p_even = start_p + idx * 2
            p_odd = p_even + 1

            s_html = render_student_spread(g_name, l_data, hier_item, p_even, p_odd)
            t_html = render_teacher_guide_spread(g_name, l_data, hier_item, p_even, p_odd)
            all_student_spreads.append(s_html)
            all_teacher_spreads.append(t_html)

            sp_id = f"u{u_no}-l{l_no}"
            tg_id = f"tg-u{u_no}-l{l_no}"
            title_str = l_data.get("lesson_title", hier_item["sub_skill_name"])
            syllabus_rows.append(f"""
            <tr>
              <td style="text-align:center; font-weight:800;">{global_l_no}</td>
              <td style="text-align:center;"><span style="background:{meta['color_bg']}; color:{meta['color_main']}; border:1px solid {meta['color_line']}; padding:1px 6px; border-radius:4px; font-weight:800;">{u_no}단원({g_name}) {l_no}차시</span></td>
              <td style="text-align:center; font-family:monospace; font-weight:700;">{hier_item['code']}</td>
              <td><strong>{hier_item['domain']}</strong> · {hier_item['layer_code']}</td>
              <td style="font-weight:700; color:#17202A;">{title_str}</td>
              <td style="text-align:center; font-weight:700;">{p_even}~{p_odd}쪽</td>
              <td style="text-align:center;">
                <a class="mini-link s" href="{u_id}_student_textbook.html#{sp_id}">교과서</a>
                <a class="mini-link t" href="{u_id}_teacher_guide.html#{tg_id}">지도서</a>
              </td>
            </tr>
            """)

    # 1. 전권 통합 학생용 교과서 (80차시 · 160쪽)
    full_student_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>초등 6학년 문해력 교과서 「읽고 생각하고 표현하고」 — 전권 합본 (전 5단원 · 80차시 · 160쪽)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&family=Noto+Serif+KR:wght@400;600;700&display=swap" rel="stylesheet">
  <style>{MASTER_CSS}</style>
</head>
<body>
  <header class="top-nav">
    <div class="top-nav-row1">
      <div class="brand-area">
        <span class="spec-badge">전권 통합본 · 5대 단원 · 80차시 · 160쪽</span>
        <h1>초등 6학년 문해력 교과서 「읽고 생각하고 표현하고」 (학생용 전권 합본)</h1>
      </div>
      <div class="ctrl-btns">
        <a class="ctrl-btn gray" href="index.html">🏠 전체 단원 포털</a>
        <a class="ctrl-btn purple" href="full_teacher_guide_80lessons.html">👩‍🏫 전권 교사용 지도서(80차시) 열기</a>
        <button class="ctrl-btn crimson" onclick="toggleAnswerKey()" id="ansToggleBtn">👩‍🏫 교사용 정답·예시답안 겹쳐 보기 (OFF)</button>
        <button class="ctrl-btn blue" onclick="togglePageMode()" id="modeToggleBtn">📄 1쪽씩 세로보기로 전환</button>
        <button class="ctrl-btn" onclick="window.print()">🖨️ PDF 저장 / 인쇄</button>
      </div>
    </div>
    <nav class="tab-bar">
      <button class="tab-btn active" onclick="filterSpread('all', this)">📚 전권 전체 보기 (1~80차시 · 1~160쪽)</button>
      <button class="tab-btn" onclick="filterSpread('u1', this)">📘 1단원: 시 (1~16차시 · 1~32쪽)</button>
      <button class="tab-btn" onclick="filterSpread('u2', this)">📗 2단원: 이야기 (1~16차시 · 33~64쪽)</button>
      <button class="tab-btn" onclick="filterSpread('u3', this)">📙 3단원: 수필 (1~16차시 · 65~96쪽)</button>
      <button class="tab-btn" onclick="filterSpread('u4', this)">📕 4단원: 설명문 (1~16차시 · 97~128쪽)</button>
      <button class="tab-btn" onclick="filterSpread('u5', this)">📓 5단원: 논설문 (1~16차시 · 129~160쪽)</button>
    </nav>
  </header>
  <main class="workspace">
    {''.join(all_student_spreads)}
  </main>
  {JS_CONTROLS}
</body>
</html>"""

    with open(os.path.join(out_dir, "full_student_textbook_80lessons.html"), "w", encoding="utf-8") as f:
        f.write(full_student_doc)

    # 2. 전권 통합 교사용 지도서 (80차시 · 160쪽)
    full_teacher_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>초등 6학년 문해력 교사용 지도서 — 전권 합본 (전 5단원 · 80차시 · 160쪽)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&family=Noto+Serif+KR:wght@400;600;700&display=swap" rel="stylesheet">
  <style>{MASTER_CSS}</style>
</head>
<body class="show-answers">
  <header class="top-nav">
    <div class="top-nav-row1">
      <div class="brand-area">
        <span class="spec-badge" style="background:#2C3E50;">👩‍🏫 교사용 지도서 전권 합본 · 80차시 · 160쪽</span>
        <h1>초등 6학년 문해력 교사용 지도서 「읽고 생각하고 표현하고」 (전 5단원 · 80차시 완결본)</h1>
      </div>
      <div class="ctrl-btns">
        <a class="ctrl-btn gray" href="index.html">🏠 전체 단원 포털</a>
        <a class="ctrl-btn purple" href="full_student_textbook_80lessons.html">📘 전권 학생용 교과서(160쪽) 열기</a>
        <button class="ctrl-btn blue" onclick="togglePageMode()" id="modeToggleBtn">📄 1쪽씩 세로보기로 전환</button>
        <button class="ctrl-btn" onclick="window.print()">🖨️ PDF 저장 / 인쇄</button>
      </div>
    </div>
    <nav class="tab-bar">
      <button class="tab-btn active" onclick="filterSpread('all', this)">📚 전권 지도안 보기 (1~80차시)</button>
      <button class="tab-btn" onclick="filterSpread('u1', this)">📘 1단원: 시 지도안 (1~16차시)</button>
      <button class="tab-btn" onclick="filterSpread('u2', this)">📗 2단원: 이야기 지도안 (1~16차시)</button>
      <button class="tab-btn" onclick="filterSpread('u3', this)">📙 3단원: 수필 지도안 (1~16차시)</button>
      <button class="tab-btn" onclick="filterSpread('u4', this)">📕 4단원: 설명문 지도안 (1~16차시)</button>
      <button class="tab-btn" onclick="filterSpread('u5', this)">📓 5단원: 논설문 지도안 (1~16차시)</button>
    </nav>
  </header>
  <main class="workspace">
    {''.join(all_teacher_spreads)}
  </main>
  {JS_CONTROLS}
</body>
</html>"""

    with open(os.path.join(out_dir, "full_teacher_guide_80lessons.html"), "w", encoding="utf-8") as f:
        f.write(full_teacher_doc)

    # 3. 마스터 포털 (index.html)
    portal_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>초등 6학년 문해력 교과서 & 교사용 지도서 통합 마스터 포털 (전 5단원 · 80차시 · 160쪽)</title>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Noto Sans KR', sans-serif; background: #F4F6F8; color: #1C2833; line-height: 1.5; padding-bottom: 60px; }}
    .hero {{
      background: linear-gradient(135deg, #161F24 0%, #2C3E50 100%);
      color: #fff; padding: 36px 24px; text-align: center;
      border-bottom: 4px solid #F39C12;
    }}
    .hero-badge {{
      display: inline-block; background: #F39C12; color: #161F24;
      font-weight: 800; font-size: 12px; padding: 4px 12px; border-radius: 16px; margin-bottom: 10px;
    }}
    .hero h1 {{ font-size: 26px; font-weight: 800; margin-bottom: 8px; }}
    .hero p {{ font-size: 14px; color: #CFD8DC; max-width: 880px; margin: 0 auto 20px auto; }}
    .master-btns {{ display: flex; justify-content: center; gap: 14px; flex-wrap: wrap; }}
    .m-btn {{
      padding: 12px 22px; border-radius: 8px; font-weight: 800; font-size: 14px;
      text-decoration: none; color: #fff; box-shadow: 0 4px 12px rgba(0,0,0,0.3);
      transition: transform 0.15s;
    }}
    .m-btn:hover {{ transform: translateY(-2px); }}
    .m-btn.s {{ background: #D35400; }}
    .m-btn.t {{ background: #1A5276; }}
    .m-btn.p {{ background: #1E8449; }}
    .m-btn.a4 {{ background: #6C3483; }}

    .container {{ max-width: 1320px; margin: 28px auto; padding: 0 18px; }}
    .sec-title {{ font-size: 19px; font-weight: 800; margin-bottom: 14px; color: #17202A; display: flex; align-items: center; gap: 8px; }}
    .u-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(380px, 1fr)); gap: 16px; margin-bottom: 36px; }}
    .u-card {{
      background: #fff; border-radius: 8px; padding: 18px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.07); border: 1px solid #E5E8E8;
      display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
    }}
    .u-card-head {{ display: flex; justify-content: space-between; align-items: center; }}
    .u-badge {{ color: #fff; font-weight: 800; font-size: 12px; padding: 3px 10px; border-radius: 12px; }}
    .u-pages {{ font-size: 12px; font-weight: 700; color: #566573; }}
    .u-card h3 {{ font-size: 16px; font-weight: 800; color: #1C2833; }}
    .u-eq {{ font-size: 12.5px; color: #34495E; background: #F8F9F9; padding: 8px 10px; border-radius: 6px; }}
    .u-links {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 4px; }}
    .u-btn {{
      text-align: center; padding: 8px 10px; border-radius: 6px; font-size: 12.5px;
      font-weight: 800; text-decoration: none; color: #fff;
    }}
    .u-btn.teacher {{ background: #2C3E50; }}

    .tbl-wrap {{ background: #fff; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.06); overflow-x: auto; border: 1px solid #D5D8DC; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
    th {{ background: #2C3E50; color: #fff; padding: 9px 10px; text-align: left; font-weight: 700; }}
    td {{ padding: 7px 10px; border-bottom: 1px solid #EAEDED; }}
    tr:hover td {{ background: #FEF9E7; }}
    .mini-link {{
      display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px;
      font-weight: 700; text-decoration: none; color: #fff; margin: 0 2px;
    }}
    .mini-link.s {{ background: #D35400; }}
    .mini-link.t {{ background: #2C3E50; }}
  </style>
</head>
<body>
  <header class="hero">
    <span class="hero-badge">초1_6학년_장르별_문해력_하위기능_및_목표위계_마스터.xlsx 100% 기반</span>
    <h1>📚 초등학교 6학년 문해력 교과서 「읽고 생각하고 표현하고」 & 교사용 지도서</h1>
    <p>5대 장르(시·이야기·수필·설명문·논설문) × Dick & Carey 16대 표준 층위(V1 사실 4 · V2 추론 4 · V3 평가 3 · W 쓰기 5) = 전 80차시(교과서 160쪽 + 지도서 160쪽) 완결 출판 시스템</p>
    <div class="master-btns">
      <a class="m-btn p" href="curriculum_portal.html">🌳 초1~6학년 516개 목표 위계 테크트리 포털 열기</a>
      <a class="m-btn a4" href="printable_master_book_A4.html">🖨️ 초1~6학년 마스터 A4 인쇄·제본 스튜디오</a>
      <a class="m-btn s" href="full_student_textbook_80lessons.html">📘 6학년 전권 학생용 교과서 (80차시 · 160쪽)</a>
      <a class="m-btn t" href="full_teacher_guide_80lessons.html">👩‍🏫 6학년 전권 교사용 지도서 (80차시 · 160쪽)</a>
    </div>
  </header>

  <div class="container">
    <h2 class="sec-title">🗂️ 단원별 분권 바로가기 (학생용 교과서 5권 & 교사용 지도서 5권)</h2>
    <div class="u-grid">
      {''.join(unit_summary_cards)}
    </div>

    <h2 class="sec-title">📋 전 단원 80차시 마스터 진도표 및 차시별 바로가기 (총 {total_lessons_loaded}/80차시 탑재 완료)</h2>
    <div class="tbl-wrap">
      <table>
        <thead>
          <tr>
            <th style="width:6%; text-align:center;">통합차시</th>
            <th style="width:14%; text-align:center;">단원·차시</th>
            <th style="width:12%; text-align:center;">마스터 위계코드</th>
            <th style="width:16%;">영역·인지층위</th>
            <th style="width:32%;">차시 학습 제목</th>
            <th style="width:8%; text-align:center;">교과서 쪽</th>
            <th style="width:12%; text-align:center;">바로가기</th>
          </tr>
        </thead>
        <tbody>
          {''.join(syllabus_rows)}
        </tbody>
      </table>
    </div>
  </div>
</body>
</html>"""

    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(portal_doc)

    print(f"Master build complete! Total lessons loaded: {total_lessons_loaded}/80")


if __name__ == "__main__":
    build_all_master_outputs()
