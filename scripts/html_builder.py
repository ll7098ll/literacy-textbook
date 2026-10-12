# -*- coding: utf-8 -*-
"""
초등학교 6학년 문해력 교과서 「읽고 생각하고 표현하고」 (전 5단원 · 80차시 · 160쪽)
& 교사용 지도서 (전 5단원 · 80차시) 통합 HTML 렌더러 및 조판 엔진
"""

import os
import json

UNIT_META = {
    "시": {
        "unit_no": 1,
        "unit_id": "unit1_poetry",
        "theme_class": "u2",  # 퍼플 테마 (#6C3483)
        "unit_title": "1단원 · 시 (Poetry)",
        "unit_subtitle": "시어의 결을 따라 마음의 길을 걷다",
        "essential_question": "시인은 왜 평범한 일상과 자연의 모습에 마음을 담아 노래할까요?",
        "color_main": "#6C3483",
        "color_sub": "#8E44AD",
        "color_line": "#C39BD3",
        "color_bg": "#F6F0F9",
        "start_page": 1,
    },
    "이야기": {
        "unit_no": 2,
        "unit_id": "unit2_narrative",
        "theme_class": "u1",  # 오렌지 테마 (#C85A17)
        "unit_title": "2단원 · 이야기 (Narrative)",
        "unit_subtitle": "침묵과 선택 너머, 인물의 진심을 마주하다",
        "essential_question": "이야기 속 인물들은 왜 갈등 앞에서 그런 선택을 했으며, 나였다면 어떻게 행동했을까요?",
        "color_main": "#C85A17",
        "color_sub": "#E67E22",
        "color_line": "#F0B27A",
        "color_bg": "#FDF5EE",
        "start_page": 33,
    },
    "수필": {
        "unit_no": 3,
        "unit_id": "unit3_essay",
        "theme_class": "u3",  # 그린 테마 (#1E8449)
        "unit_title": "3단원 · 수필 (Essay)",
        "unit_subtitle": "스쳐 가는 일상에서 삶의 지혜를 건져 올리다",
        "essential_question": "작은 경험이나 사물 하나가 어떻게 우리의 삶을 바꾸는 깊은 깨달음이 될 수 있을까요?",
        "color_main": "#1E8449",
        "color_sub": "#27AE60",
        "color_line": "#82E0AA",
        "color_bg": "#EEF9F3",
        "start_page": 65,
    },
    "설명문": {
        "unit_no": 4,
        "unit_id": "unit4_expository",
        "theme_class": "u4",  # 블루 테마 (#1A5276)
        "unit_title": "4단원 · 설명문 (Expository)",
        "unit_subtitle": "복합 정보의 뼈대를 꿰뚫고 다중 매체를 검증하다",
        "essential_question": "복잡한 과학·사회 현상을 설명하는 글과 매체 자료에서 핵심 구조를 파악하고 정확성을 검증하려면 어떻게 읽어야 할까요?",
        "color_main": "#1A5276",
        "color_sub": "#2980B9",
        "color_line": "#7FB3D5",
        "color_bg": "#EBF5FB",
        "start_page": 97,
    },
    "논설문": {
        "unit_no": 5,
        "unit_id": "unit5_argumentative",
        "theme_class": "u5",  # 레드 테마 (#922B21)
        "unit_title": "5단원 · 논설문 (Argumentative)",
        "unit_subtitle": "숨은 전제와 통계 왜곡을 간파하고 품격 있게 논증하다",
        "essential_question": "서로 다른 주장이 부딪히는 사회적 쟁점에서 타당한 근거와 왜곡된 정보를 가려내고 설득력 있게 주장하려면 무엇이 필요할까요?",
        "color_main": "#922B21",
        "color_sub": "#C0392B",
        "color_line": "#E6B0AA",
        "color_bg": "#FDEDEC",
        "start_page": 129,
    },
}


MASTER_CSS = """
    :root {
      --page-width: 182mm;
      --page-height: 257mm;
      --page-margin: 13.5mm;

      --u1-main: #C85A17; --u1-sub: #E67E22; --u1-line: #F0B27A; --u1-bg: #FDF5EE;
      --u2-main: #6C3483; --u2-sub: #8E44AD; --u2-line: #C39BD3; --u2-bg: #F6F0F9;
      --u3-main: #1E8449; --u3-sub: #27AE60; --u3-line: #82E0AA; --u3-bg: #EEF9F3;
      --u4-main: #1A5276; --u4-sub: #2980B9; --u4-line: #7FB3D5; --u4-bg: #EBF5FB;
      --u5-main: #922B21; --u5-sub: #C0392B; --u5-line: #E6B0AA; --u5-bg: #FDEDEC;

      --mark-blue: #1F618D; --mark-blue-bg: #EBF5FB;
      --mark-green: #196F3D; --mark-green-bg: #EAFAF1;
      --mark-red: #B03A2E; --mark-red-bg: #FDEDEC;
      --mark-yellow: #FEF5E7;

      --font-sans: 'Noto Sans KR', "Malgun Gothic", "맑은 고딕", sans-serif;
      --font-serif: 'Noto Serif KR', 'Nanum Myeongjo', "Batang", "바탕", serif;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background-color: #1E272E;
      font-family: var(--font-sans);
      color: #212529;
      padding-bottom: 60px;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }

    /* 상단 네비게이션 바 */
    .top-nav {
      position: sticky;
      top: 0;
      z-index: 1000;
      background: #11171A;
      color: #ECEFF1;
      padding: 10px 20px;
      border-bottom: 2px solid #F39C12;
      box-shadow: 0 4px 14px rgba(0,0,0,0.45);
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .top-nav-row1 {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
    }
    .brand-area { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
    .spec-badge {
      background: #D35400;
      color: #fff;
      font-size: 11px;
      font-weight: 800;
      padding: 3px 10px;
      border-radius: 14px;
    }
    .brand-area h1 { font-size: 14.5px; font-weight: 700; color: #FFFFFF; }
    .ctrl-btns { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
    .ctrl-btn {
      background: #2E7D32;
      color: #fff;
      border: none;
      padding: 5px 11px;
      border-radius: 5px;
      font-size: 11.5px;
      font-weight: 700;
      cursor: pointer;
      font-family: var(--font-sans);
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
    .ctrl-btn.blue { background: #1565C0; }
    .ctrl-btn.purple { background: #6A1B9A; }
    .ctrl-btn.crimson { background: #C62828; }
    .ctrl-btn.gray { background: #455A64; }
    .ctrl-btn.active-ans { background: #E65100; box-shadow: 0 0 8px rgba(255,152,0,0.8); }

    .tab-bar { display: flex; gap: 4px; flex-wrap: wrap; max-height: 82px; overflow-y: auto; }
    .tab-btn {
      background: #263238;
      color: #CFD8DC;
      border: 1px solid #455A64;
      padding: 4px 9px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
      font-family: var(--font-sans);
    }
    .tab-btn:hover, .tab-btn.active {
      background: #F39C12;
      color: #11171A;
      border-color: #F8C471;
      font-weight: 800;
    }

    /* 작업 공간 및 펼침면 */
    .workspace {
      max-width: 1480px;
      margin: 22px auto;
      padding: 0 14px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 36px;
    }
    .spread-wrapper {
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
    }
    .spread-wrapper.hidden-spread { display: none !important; }
    .spread-caption {
      background: rgba(255, 255, 255, 0.1);
      color: #ECEFF1;
      padding: 6px 16px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: 600;
      border: 1px solid rgba(255,255,255,0.22);
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .spread-caption .type-badge {
      background: #F5B041;
      color: #161F24;
      font-weight: 800;
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 10px;
    }
    .spread-book {
      display: flex;
      justify-content: center;
      align-items: stretch;
      box-shadow: 0 18px 48px rgba(0,0,0,0.55);
      border-radius: 3px;
    }
    body.single-mode .spread-book {
      flex-direction: column;
      gap: 24px;
      box-shadow: none;
    }

    /* B5 페이지 */
    .page {
      width: var(--page-width);
      min-height: var(--page-height);
      background: #FFFFFF;
      padding: var(--page-margin);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
      overflow: hidden;
    }
    .page.even-page {
      border-right: 1px solid #CFD8DC;
      background-image: linear-gradient(to right, #FFFFFF 96.5%, #F0F3F4 100%);
      padding-right: 15.5mm;
    }
    .page.odd-page {
      border-left: 1px solid #B0BEC5;
      background-image: linear-gradient(to left, #FFFFFF 96.5%, #F0F3F4 100%);
      padding-left: 15.5mm;
    }
    body.single-mode .page {
      border: none !important;
      background-image: none !important;
      padding: var(--page-margin) !important;
      box-shadow: 0 10px 28px rgba(0,0,0,0.45);
    }

    /* 쪽번호 푸터 */
    .page-footer {
      margin-top: 6px;
      padding-top: 4px;
      border-top: 0.75pt solid #D5D8DC;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 7.6pt;
      color: #566573;
    }
    .folio-num {
      font-weight: 800;
      color: #1C2833;
      background: #EAEDED;
      padding: 1px 7px;
      border-radius: 8px;
      font-size: 8pt;
    }

    /* 상단 헤더 & 목표 배너 */
    .top-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: var(--u1-main);
      color: #FFFFFF;
      padding: 5px 11px;
      border-radius: 5px 5px 0 0;
    }
    .top-bar.u1 { background: var(--u1-main); }
    .top-bar.u2 { background: var(--u2-main); }
    .top-bar.u3 { background: var(--u3-main); }
    .top-bar.u4 { background: var(--u4-main); }
    .top-bar.u5 { background: var(--u5-main); }
    .top-bar.dark { background: #2C3E50; }

    .unit-crumb { display: flex; align-items: center; gap: 7px; font-size: 8.8pt; font-weight: 800; }
    .stage-label {
      background: #FFFFFF;
      color: var(--u1-main);
      padding: 1px 7px;
      border-radius: 10px;
      font-size: 7.5pt;
      font-weight: 800;
    }
    .top-bar.u1 .stage-label { color: var(--u1-main); }
    .top-bar.u2 .stage-label { color: var(--u2-main); }
    .top-bar.u3 .stage-label { color: var(--u3-main); }
    .top-bar.u4 .stage-label { color: var(--u4-main); }
    .top-bar.u5 .stage-label { color: var(--u5-main); }
    .top-bar.dark .stage-label { color: #2C3E50; }

    .lesson-meta { font-size: 7.6pt; font-weight: 600; color: #FDFEFE; }

    .goal-banner {
      background: var(--u1-bg);
      border: 1pt solid var(--u1-line);
      border-top: none;
      padding: 5.5px 10px;
      border-radius: 0 0 5px 5px;
      margin-bottom: 6px;
    }
    .goal-banner.u1 { background: var(--u1-bg); border-color: var(--u1-line); }
    .goal-banner.u2 { background: var(--u2-bg); border-color: var(--u2-line); }
    .goal-banner.u3 { background: var(--u3-bg); border-color: var(--u3-line); }
    .goal-banner.u4 { background: var(--u4-bg); border-color: var(--u4-line); }
    .goal-banner.u5 { background: var(--u5-bg); border-color: var(--u5-line); }
    .goal-banner.dark { background: #F2F4F4; border-color: #B0BEC5; }

    .lesson-heading {
      font-size: 10.6pt;
      font-weight: 800;
      color: #17202A;
      margin-bottom: 2px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 6px;
    }
    .goal-text {
      font-size: 8.2pt;
      font-weight: 600;
      color: #2C3E50;
      display: flex;
      align-items: flex-start;
      gap: 6px;
      line-height: 1.35;
    }
    .goal-badge {
      background: var(--u1-main);
      color: #FFFFFF;
      font-size: 7.1pt;
      font-weight: 800;
      padding: 1px 6px;
      border-radius: 4px;
      white-space: nowrap;
      margin-top: 1px;
    }
    .goal-banner.u1 .goal-badge { background: var(--u1-main); }
    .goal-banner.u2 .goal-badge { background: var(--u2-main); }
    .goal-banner.u3 .goal-badge { background: var(--u3-main); }
    .goal-banner.u4 .goal-badge { background: var(--u4-main); }
    .goal-banner.u5 .goal-badge { background: var(--u5-main); }
    .goal-banner.dark .goal-badge { background: #2C3E50; }

    /* 표시하며 읽기 안내 막대 */
    .marking-guide-bar {
      background: #F8F9F9;
      border: 0.8pt solid #BDC3C7;
      border-left: 3.5pt solid var(--u1-main);
      border-radius: 4px;
      padding: 4px 9px;
      margin-bottom: 6px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 7.5pt;
      flex-wrap: wrap;
      gap: 4px;
    }
    .marking-guide-bar.u1 { border-left-color: var(--u1-main); }
    .marking-guide-bar.u2 { border-left-color: var(--u2-main); }
    .marking-guide-bar.u3 { border-left-color: var(--u3-main); }
    .marking-guide-bar.u4 { border-left-color: var(--u4-main); }
    .marking-guide-bar.u5 { border-left-color: var(--u5-main); }

    /* 본문 내 표시 기호 */
    .p-num { font-family: var(--font-sans); font-size: 8pt; font-weight: 800; color: var(--u1-main); margin-right: 2px; }
    .q-num {
      font-family: var(--font-sans); font-size: 7pt; font-weight: 800;
      background: var(--u1-main); color: #fff; padding: 0 4px; border-radius: 7px;
      margin-right: 2px; vertical-align: text-top;
    }
    .mk-person { border: 1.1pt solid var(--mark-blue); background: var(--mark-blue-bg); border-radius: 10px; padding: 0 4px; font-weight: 700; color: var(--mark-blue); }
    .mk-bg { border: 1.1pt solid var(--mark-green); background: var(--mark-green-bg); padding: 0 3px; font-weight: 700; color: var(--mark-green); }
    .mk-line-red { text-decoration: underline; text-decoration-color: var(--mark-red); text-decoration-thickness: 1.6pt; text-underline-offset: 3px; background: rgba(192, 57, 43, 0.07); }
    .mk-line-blue { text-decoration: underline; text-decoration-color: var(--mark-blue); text-decoration-thickness: 1.6pt; text-underline-offset: 3px; background: rgba(41, 128, 185, 0.07); }
    .mk-dotted { border-bottom: 1.4pt dashed #7F8C8D; padding-bottom: 1px; }
    .mk-highlight { background: #FEF9E7; border-bottom: 1.5pt solid #F39C12; font-weight: 700; }
    .mk-double { border-bottom: 2.8pt double var(--mark-red); background: var(--mark-red-bg); font-weight: 700; }

    /* 좌우 2단 날개형 본문 표 */
    .wing-reading-table { width: 100%; border-collapse: collapse; table-layout: fixed; margin-bottom: 5px; }
    .wing-reading-table th {
      font-size: 7.6pt; font-weight: 800; padding: 4px 7px; text-align: left;
      background: #F8F9F9; border-top: 0.8pt solid #BDC3C7; border-bottom: 1.4pt solid #34495E; color: #1C2833;
    }
    .wing-reading-table th.wing-head { width: 32%; border-left: 0.8pt dashed #BDC3C7; color: #2C3E50; }
    .wing-reading-table td { vertical-align: top; padding: 6px 7px; border-bottom: 0.75pt dashed #D5D8DC; }
    .wing-reading-table tr:last-child td { border-bottom: 1pt solid #BDC3C7; }
    .wing-reading-table td.text-col {
      width: 68%; font-family: var(--font-serif); font-size: 9.1pt; line-height: 1.62;
      color: #111111; text-align: justify; padding-right: 8px;
    }
    .wing-reading-table td.text-col p { text-indent: 7pt; margin-bottom: 3.5px; }
    .wing-reading-table td.wing-col { width: 32%; border-left: 0.8pt dashed #BDC3C7; padding-left: 6px; padding-right: 2px; }

    /* 날개 단 상자 */
    .wing-box { border-radius: 5px; padding: 5px 6px; margin-bottom: 4.5px; font-size: 7.4pt; line-height: 1.36; }
    .wing-box:last-child { margin-bottom: 0; }
    .wing-box.guide { background: #FDF5EE; border: 0.6pt solid #F0B27A; border-left: 2.8pt solid #C85A17; }
    .wing-box.guide.u2 { background: var(--u2-bg); border-color: var(--u2-line); border-left-color: var(--u2-main); }
    .wing-box.guide.u3 { background: var(--u3-bg); border-color: var(--u3-line); border-left-color: var(--u3-main); }
    .wing-box.guide.u4 { background: var(--u4-bg); border-color: var(--u4-line); border-left-color: var(--u4-main); }
    .wing-box.guide.u5 { background: var(--u5-bg); border-color: var(--u5-line); border-left-color: var(--u5-main); }
    .wing-box.question { background: #FFFFFF; border: 0.8pt solid #5DADE2; border-left: 2.8pt solid #2874A6; }
    .wing-box.vocab { background: #F8F9F9; border: 0.6pt solid #D5D8DC; font-size: 7.2pt; color: #34495E; }
    .wing-box-title { font-weight: 800; font-size: 7.5pt; color: #1B4F72; margin-bottom: 2.5px; display: flex; justify-content: space-between; align-items: center; }
    .role-chip { font-size: 6.4pt; font-weight: 700; background: rgba(0,0,0,0.08); color: #2C3E50; padding: 0.5px 4px; border-radius: 3px; }
    .think-row { display: flex; align-items: flex-start; gap: 3px; margin-bottom: 2px; }
    .think-tag { font-weight: 800; font-size: 6.7pt; color: #B03A2E; white-space: nowrap; }
    .blank-slot {
      display: inline-block; min-width: 42px; border-bottom: 1pt solid #2874A6;
      background: #EBF5FB; color: #1B4F72; font-weight: 700; text-align: center; padding: 0 3px;
    }
    .pencil-line {
      display: block; width: 100%; border-bottom: 0.75pt solid #95A5A6;
      min-height: 5.6mm; line-height: 5.6mm; font-size: 7.4pt; color: #7F8C8D; padding-left: 2px; margin-top: 1.5px;
    }

    /* 인라인 세그먼트 & 브릿지 박스 */
    .inline-segment-box {
      border: 0.8pt solid #D5D8DC; border-radius: 5px; background: #FFFFFF;
      padding: 6.5px 9px; margin-bottom: 4.5px; font-family: var(--font-serif);
      font-size: 9.1pt; line-height: 1.6; color: #111;
    }
    .inline-segment-box p { text-indent: 7pt; margin-bottom: 3px; }
    .inline-bridge-box {
      border-radius: 5px; padding: 5.5px 9px; margin-bottom: 5px;
      font-size: 7.5pt; line-height: 1.38; display: grid;
      grid-template-columns: 108px 1fr; gap: 8px; align-items: center;
    }
    .inline-bridge-box.model { background: #FDF5EE; border: 0.8pt solid #F0B27A; border-left: 3.5pt solid #C85A17; }
    .inline-bridge-box.practice { background: #FFFFFF; border: 0.9pt solid #5DADE2; border-left: 3.5pt solid #2874A6; }

    /* 본 활동 카드 (활동 1 -> 2 -> 3) */
    .activity-card {
      border: 0.9pt solid #BDC3C7; border-radius: 6px; background: #FFFFFF;
      padding: 6px 8.5px; margin-bottom: 4px;
    }
    .activity-header {
      display: flex; justify-content: space-between; align-items: center;
      margin-bottom: 4px; padding-bottom: 2.5px; border-bottom: 0.75pt solid #EAEDED; gap: 6px;
    }
    .activity-title { font-size: 8.4pt; font-weight: 800; color: #17202A; display: flex; align-items: center; gap: 5px; }
    .act-num {
      background: var(--u1-main); color: #FFFFFF; font-size: 7.3pt; font-weight: 800;
      padding: 1px 6.5px; border-radius: 10px; white-space: nowrap;
    }
    .act-num.u1 { background: var(--u1-main); }
    .act-num.u2 { background: var(--u2-main); }
    .act-num.u3 { background: var(--u3-main); }
    .act-num.u4 { background: var(--u4-main); }
    .act-num.u5 { background: var(--u5-main); }
    .act-num.dark { background: #2C3E50; }

    .flow-arrow { text-align: center; font-size: 7.2pt; font-weight: 800; color: #2C3E50; margin: 1.5px 0; }

    /* 표 & 도해조직자 공통 */
    .std-table { width: 100%; border-collapse: collapse; font-size: 7.5pt; line-height: 1.38; }
    .std-table th {
      background: #F2F4F4; color: #1C2833; border: 0.75pt solid #BDC3C7;
      padding: 3.5px 6px; font-weight: 800; text-align: left;
    }
    .std-table td { border: 0.75pt solid #BDC3C7; padding: 4px 6px; vertical-align: top; background: #FFFFFF; }

    .inference-row {
      display: grid; grid-template-columns: 1fr 18px 1fr 18px 1.1fr;
      gap: 3px; align-items: stretch; margin-bottom: 4px;
    }
    .inf-card { border: 0.8pt solid #BDC3C7; border-radius: 5px; padding: 4.5px 6px; font-size: 7.4pt; background: #FFFFFF; }
    .inf-card.c1 { border-top: 2.5pt solid var(--mark-blue); }
    .inf-card.c2 { border-top: 2.5pt solid var(--mark-green); }
    .inf-card.c3 { border-top: 2.5pt solid #D35400; background: #FFFDFB; }
    .inf-symbol { display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 10.5pt; color: #D35400; }

    /* 씨앗 도크 & 자기점검 */
    .writing-note-dock {
      background: #EEF9F3; border: 0.9pt solid #82E0AA; border-left: 3.5pt solid #1E8449;
      border-radius: 5px; padding: 4.5px 8px; margin-top: 4px; font-size: 7.4pt; line-height: 1.38;
    }
    .writing-note-head { font-weight: 800; color: #145A32; display: flex; justify-content: space-between; margin-bottom: 2px; }
    .reflection-bar {
      background: #F8F9F9; border: 0.75pt solid #BDC3C7; border-radius: 5px;
      padding: 4px 8px; margin-top: 3.5px; font-size: 7.3pt;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 4px;
    }

    /* 2층 줄공책 및 원고지 */
    .draft-revision-grid { display: grid; grid-template-columns: 68% 32%; border: 0.9pt solid #7F8C8D; border-radius: 5px; overflow: hidden; }
    .notebook-pane { background: #FFFFFF; border-right: 0.9pt dashed #95A5A6; }
    .nb-para-block { display: grid; grid-template-columns: 36px 1fr; border-bottom: 0.8pt solid #BDC3C7; }
    .nb-para-block:last-child { border-bottom: none; }
    .nb-para-tag {
      background: #F2F4F4; border-right: 0.8pt solid #BDC3C7;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      font-size: 7.2pt; font-weight: 800; color: #2C3E50; text-align: center; padding: 2px;
    }
    .nb-double-line { height: 10.2mm; display: flex; flex-direction: column; border-bottom: 0.7pt solid #BDC3C7; padding: 0 5px; }
    .nb-double-line:last-child { border-bottom: none; }
    .nb-upper-edit { height: 3.8mm; border-bottom: 0.5pt dotted #E5E7E9; font-size: 6.8pt; color: #C0392B; font-weight: 700; display: flex; align-items: flex-end; }
    .nb-lower-write { height: 6.4mm; font-family: var(--font-serif); font-size: 8.6pt; color: #1C2833; display: flex; align-items: center; }

    /* ★ 교사용 정답·예시답안 토글 오버레이 (.t-ans) ★ */
    .t-ans {
      display: none;
      color: #C0392B !important;
      font-weight: 800 !important;
      background: rgba(253, 237, 236, 0.85);
      padding: 0 3px;
      border-radius: 3px;
      border-bottom: 1pt solid #E74C3C;
    }
    body.show-answers .t-ans {
      display: inline !important;
    }
    body.show-answers .t-ans-block {
      display: block !important;
    }
    .t-ans-block {
      display: none;
      margin-top: 3px;
      padding: 3.5px 6px;
      background: #FDEDEC;
      border: 0.8pt solid #E74C3C;
      border-left: 3pt solid #C0392B;
      border-radius: 4px;
      color: #922B21;
      font-size: 7.3pt;
      font-weight: 700;
      line-height: 1.35;
    }

    /* ================= 교사용 지도서 전용 스타일 ================= */
    .tg-module-box {
      border: 0.85pt solid #BDC3C7;
      border-radius: 5px;
      background: #FFFFFF;
      padding: 5.5px 8px;
      margin-bottom: 5px;
      font-size: 7.4pt;
      line-height: 1.4;
    }
    .tg-module-head {
      font-size: 8.1pt;
      font-weight: 800;
      color: #1A252F;
      padding-bottom: 2.5px;
      margin-bottom: 4px;
      border-bottom: 1pt solid #D5D8DC;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .tg-script-bubble {
      background: #FFFDF9;
      border: 0.8pt solid #F5B041;
      border-left: 3pt solid #D35400;
      border-radius: 4px;
      padding: 4.5px 7px;
      margin: 3px 0;
      font-size: 7.3pt;
      line-height: 1.42;
      color: #1C2833;
    }
    .tg-qa-row {
      display: grid;
      grid-template-columns: 18% 41% 41%;
      gap: 4px;
      border-top: 0.6pt dashed #D5D8DC;
      padding-top: 3px;
      margin-top: 3px;
      font-size: 7.2pt;
    }

    @media print {
      body { background: none; padding: 0; }
      .top-nav, .spread-caption { display: none !important; }
      .workspace { margin: 0; padding: 0; gap: 0; }
      .spread-wrapper { display: block !important; }
      .spread-book { box-shadow: none; display: block; }
      .page {
        page-break-after: always;
        break-after: page;
        border: none !important;
        background-image: none !important;
      }
    }
"""


JS_CONTROLS = """
  <script>
    function filterSpread(targetId, btnObj) {
      const wrappers = document.querySelectorAll('.spread-wrapper');
      wrappers.forEach(w => {
        if (targetId === 'all' || w.id === targetId || w.dataset.unit === targetId) {
          w.classList.remove('hidden-spread');
        } else {
          w.classList.add('hidden-spread');
        }
      });
      if (btnObj) {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btnObj.classList.add('active');
      }
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function togglePageMode() {
      document.body.classList.toggle('single-mode');
      const btn = document.getElementById('modeToggleBtn');
      if (document.body.classList.contains('single-mode')) {
        btn.textContent = '📖 2쪽 펼침면 보기로 전환';
      } else {
        btn.textContent = '📄 1쪽씩 세로보기로 전환';
      }
    }

    function toggleAnswerKey() {
      document.body.classList.toggle('show-answers');
      const btn = document.getElementById('ansToggleBtn');
      if (document.body.classList.contains('show-answers')) {
        btn.classList.add('active-ans');
        btn.textContent = '👩‍🏫 교사용 정답·예시답안 숨기기 (현재 ON)';
      } else {
        btn.classList.remove('active-ans');
        btn.textContent = '👩‍🏫 교사용 정답·예시답안 겹쳐 보기 (OFF)';
      }
    }
  </script>
"""


def load_master_hierarchy():
    with open("data/g6_master_hierarchy.json", encoding="utf-8") as f:
        return json.load(f)


def render_student_spread(genre_name, lesson_data, hier_item, page_even, page_odd):
    """단일 차시(2쪽 펼침면: 좌측 지문·스튜디오 / 우측 3단계 활동 사슬·씨앗·자기점검) HTML 생성."""
    meta = UNIT_META[genre_name]
    tc = meta["theme_class"]
    l_no = hier_item["lesson_no"]
    code = hier_item["code"]
    layer_code = hier_item["layer_code"]
    domain = hier_item["domain"]
    sub_skill = hier_item["sub_skill_name"]

    spread_id = f"u{meta['unit_no']}-l{l_no}"
    unit_tag = f"u{meta['unit_no']}"

    # 표시하며 읽기 바
    marking_html = ""
    if lesson_data.get("marking_items"):
        spans = []
        for badge_cls, badge_txt, desc_txt in lesson_data["marking_items"]:
            spans.append(f'<span><span class="{badge_cls}">{badge_txt}</span> {desc_txt}</span>')
        marking_html = f"""
        <div class="marking-guide-bar {tc}">
          <div style="font-weight:800; color:#1C2833;">✏️ 표시하며 읽기 약속</div>
          <div style="display:flex; gap:9px; font-weight:600; flex-wrap:wrap;">
            {''.join(spans)}
          </div>
        </div>
        """

    # 단원 1차시인 경우 상단에 단원 핵심질문(EQ) 미니 배너 추가
    eq_banner_html = ""
    if l_no == 1:
        eq_banner_html = f"""
        <div style="background:linear-gradient(135deg, {meta['color_bg']} 0%, #FFFFFF 100%); border:1.1pt solid {meta['color_main']}; border-radius:5px; padding:5px 9px; margin-bottom:5px;">
          <div style="font-size:7.3pt; font-weight:800; color:{meta['color_main']};">🔑 {meta['unit_title']}을 관통하는 큰 물음 (Essential Question)</div>
          <div style="font-size:8.8pt; font-weight:800; color:#17202A;">“{meta['essential_question']}”</div>
        </div>
        """

    # 우측 페이지 활동 1, 2, 3
    act1 = lesson_data.get("activity_1", {})
    act2 = lesson_data.get("activity_2", {})
    act3 = lesson_data.get("activity_3", {})
    seed = lesson_data.get("writing_seed", {})
    checks = lesson_data.get("self_check", [
        "글에서 핵심 단서를 정확히 찾았나요?",
        "도해조직자(구조도)를 빈틈없이 완성했나요?",
        "배운 전략을 활용하여 내 생각을 표현했나요?"
    ])
    check_spans = " &nbsp; ".join([f"□ {c}" for c in checks])

    html = f"""
    <section class="spread-wrapper" id="{spread_id}" data-unit="{unit_tag}">
      <div class="spread-caption">
        <span class="type-badge">{meta['unit_title']} · {l_no}/16차시 ({code})</span>
        <strong>[{domain} — {layer_code}] {lesson_data.get('lesson_title', sub_skill)} (교과서 {page_even}~{page_odd}쪽)</strong>
      </div>

      <div class="spread-book">
        <!-- ==================== 좌측 페이지 ({page_even}쪽): 지문 정독 & 사고구술 / 쓰기 스튜디오 ==================== -->
        <article class="page even-page">
          <div>
            <div class="top-bar {tc}">
              <div class="unit-crumb">
                <span>{meta['unit_title']}</span>
                <span class="stage-label">{domain} · {layer_code}</span>
              </div>
              <div class="lesson-meta">{l_no} / 16차시 · {code}</div>
            </div>

            <div class="goal-banner {tc}">
              <div class="lesson-heading">
                <span>{l_no}. {lesson_data.get('lesson_title', sub_skill)}</span>
                <span style="font-size:7pt; color:{meta['color_main']}; font-weight:700; white-space:nowrap;">{lesson_data.get('std_badge', '[6국]')}</span>
              </div>
              <div class="goal-text">
                <span class="goal-badge">학습 목표</span>
                <span>{lesson_data.get('student_goal', hier_item['mager_reading'])}</span>
              </div>
            </div>

            {eq_banner_html}
            {marking_html}

            <!-- 좌측 메인 본문/스튜디오 콘텐츠 -->
            {lesson_data.get('left_page_body_html', '')}
          </div>

          <footer class="page-footer">
            <span>{meta['unit_title']} · {meta['unit_subtitle']}</span>
            <span class="folio-num">{page_even}</span>
          </footer>
        </article>

        <!-- ==================== 우측 페이지 ({page_odd}쪽): 3단계 유기적 활동 사슬 & 씨앗 보관함 ==================== -->
        <article class="page odd-page">
          <div>
            <div style="background:#2C3E50; color:#fff; padding:4.5px 10px; border-radius:5px; font-size:8pt; font-weight:700; display:flex; justify-content:space-between; align-items:center; margin-bottom:5px;">
              <span>📝 단계별 활동 사슬 (Step 1 단서 포착 ➔ Step 2 구조화·연결 ➔ Step 3 산출·적용)</span>
              <span style="background:#F5B041; color:#17202A; font-size:7pt; font-weight:800; padding:1px 7px; border-radius:8px;">{page_even}쪽 지문과 연결</span>
            </div>

            <!-- [활동 1: Dick & Carey Step 1] -->
            <div class="activity-card" style="border-color:{meta['color_line']};">
              <div class="activity-header">
                <div class="activity-title">
                  <span class="act-num {tc}">활동 1 · 단서 찾기</span>
                  <span>{act1.get('title', '글 속 핵심 단서 찾아 정리하기')}</span>
                </div>
                <span style="font-size:6.8pt; color:#7F8C8D; white-space:nowrap;">{act1.get('tag', 'Step 1 단서 포착')}</span>
              </div>
              {act1.get('body_html', '')}
            </div>

            <div class="flow-arrow" style="color:{meta['color_main']};">▼ {lesson_data.get('arrow_1_to_2', '[활동 1]에서 찾은 단서를 연결하여 시각적 구조도로 조직하기')} ▼</div>

            <!-- [활동 2: Dick & Carey Step 2] -->
            <div class="activity-card" style="border-color:{meta['color_line']};">
              <div class="activity-header">
                <div class="activity-title">
                  <span class="act-num {tc}">활동 2 · 관계·구조 도해</span>
                  <span>{act2.get('title', '글의 관계와 짜임 도해조직자 완성하기')}</span>
                </div>
                <span style="font-size:6.8pt; color:#7F8C8D; white-space:nowrap;">{act2.get('tag', 'Step 2 관계·맥락 연결')}</span>
              </div>
              {act2.get('body_html', '')}
            </div>

            <div class="flow-arrow" style="color:{meta['color_main']};">▼ {lesson_data.get('arrow_2_to_3', '[활동 2]의 구조도를 바탕으로 핵심 문장 골격을 세워 표현하기')} ▼</div>

            <!-- [활동 3: Dick & Carey Step 3] -->
            <div class="activity-card" style="border-color:{meta['color_line']};">
              <div class="activity-header">
                <div class="activity-title">
                  <span class="act-num {tc}">활동 3 · 종합 산출</span>
                  <span>{act3.get('title', '핵심 내용 요약·판단 및 내 생각 표현하기')}</span>
                </div>
                <span style="font-size:6.8pt; color:#7F8C8D; white-space:nowrap;">{act3.get('tag', 'Step 3 구조화·산출')}</span>
              </div>
              {act3.get('body_html', '')}
            </div>

            <!-- [내 글 씨앗 보관함 (Writing Seed Dock)] -->
            <div class="writing-note-dock">
              <div class="writing-note-head">
                <span>🌱 [읽기↔쓰기 전이] 내 글 씨앗 보관함 ({l_no}차시 씨앗)</span>
                <span style="font-size:6.7pt; background:#1E8449; color:#fff; padding:1px 6px; border-radius:8px;">{seed.get('transfer_tag', '12~16차시 표현하기 연계')}</span>
              </div>
              <div>{seed.get('prompt', '오늘 배운 표현이나 구조 중 내 글쓰기에 활용하고 싶은 글감·표현을 메모해 두세요.')}</div>
              <span class="pencil-line">✏️ 나의 씨앗 메모: {seed.get('placeholder', '')} <span class="t-ans">{seed.get('example_answer', '')}</span></span>
            </div>

            <!-- [스스로 점검하기] -->
            <div class="reflection-bar">
              <strong>☑️ 스스로 점검하기</strong>
              <span>{check_spans}</span>
            </div>
          </div>

          <footer class="page-footer">
            <span>{l_no}차시 · {lesson_data.get('lesson_title', sub_skill)}</span>
            <span class="folio-num">{page_odd}</span>
          </footer>
        </article>
      </div>
    </section>
    """
    return html


def render_teacher_guide_spread(genre_name, lesson_data, hier_item, page_even, page_odd):
    """단일 차시 교사용 지도서(2쪽 펼침면: 6대 모듈 완비) HTML 생성."""
    meta = UNIT_META[genre_name]
    tc = meta["theme_class"]
    l_no = hier_item["lesson_no"]
    code = hier_item["code"]
    layer_code = hier_item["layer_code"]
    domain = hier_item["domain"]
    sub_skill = hier_item["sub_skill_name"]
    tg = lesson_data.get("teacher_guide", {})

    spread_id = f"tg-u{meta['unit_no']}-l{l_no}"
    unit_tag = f"u{meta['unit_no']}"

    # QAR 발문 리스트 렌더링
    qa_rows_html = ""
    for qa in tg.get("wedo_qa_list", []):
        qa_rows_html += f"""
        <div class="tg-qa-row">
          <div><strong style="color:{meta['color_main']};">[{qa.get('qar_type', 'QAR')}]</strong><br>{qa.get('question', '')}</div>
          <div><strong style="color:#196F3D;">[예상 학생 반응]</strong><br>{qa.get('expected_ans', '')}</div>
          <div><strong style="color:#B03A2E;">[막힘 해소 재발문(Scaffolding)]</strong><br>{qa.get('reprompt', '')}</div>
        </div>
        """

    # 오개념 클리닉 렌더링
    mis_rows_html = ""
    for m in tg.get("misconceptions", []):
        mis_rows_html += f"""
        <tr>
          <td style="font-weight:700; color:#B03A2E; background:#FDEDEC;">{m.get('error_case', '')}</td>
          <td>{m.get('diagnosis', '')}</td>
          <td style="color:#196F3D; font-weight:600;">{m.get('prescription', '')}</td>
        </tr>
        """

    rubric = tg.get("rubric", {})

    html = f"""
    <section class="spread-wrapper" id="{spread_id}" data-unit="{unit_tag}">
      <div class="spread-caption">
        <span class="type-badge" style="background:#FF7043; color:#fff;">교사용 지도서 · {meta['unit_title']} {l_no}/16차시</span>
        <strong>[{code}] {lesson_data.get('lesson_title', sub_skill)} (학생용 교과서 {page_even}~{page_odd}쪽 연동)</strong>
      </div>

      <div class="spread-book">
        <!-- ==================== 지도서 좌측면: Module 1 (목표·위계), Module 2 (과제분석·판서), Module 3 (40분 대본) ==================== -->
        <article class="page even-page">
          <div>
            <div class="top-bar dark">
              <div class="unit-crumb">
                <span>👩‍🏫 교사용 지도서 · {meta['unit_title']}</span>
                <span class="stage-label">{code} ({layer_code})</span>
              </div>
              <div class="lesson-meta">교과서 {page_even}~{page_odd}쪽 대응</div>
            </div>

            <div class="goal-banner dark">
              <div class="lesson-heading">
                <span>[{l_no}차시 지도안] {lesson_data.get('lesson_title', sub_skill)}</span>
                <span style="font-size:7pt; color:{meta['color_main']}; font-weight:800;">{hier_item['curriculum_basis'][:45]}</span>
              </div>
              <div class="goal-text">
                <span class="goal-badge">핵심 하위기능</span>
                <span>{sub_skill}</span>
              </div>
            </div>

            <!-- [Module 1] Mager 수행목표 & 종적·횡적 위계 매트릭스 -->
            <div class="tg-module-box">
              <div class="tg-module-head">
                <span>🎯 [Module 1] Mager 수행목표 3요소([조건]+[준거]+[행동]) 및 종적·횡적 위계 연계</span>
                <span style="font-size:6.8pt; color:{meta['color_main']}; font-weight:700;">마스터 엑셀 100% 직결</span>
              </div>
              <table class="std-table">
                <tr>
                  <th style="width:20%;">이해(독해) Mager 목표</th>
                  <td style="width:80%;">{hier_item['mager_reading']}</td>
                </tr>
                <tr>
                  <th>표현(산출) Mager 목표</th>
                  <td>{hier_item['mager_writing']}</td>
                </tr>
                <tr>
                  <th>종적 위계 (나선형 발달)</th>
                  <td style="font-size:7.1pt;">{hier_item['vertical_link']}</td>
                </tr>
                <tr>
                  <th>횡적 위계 (공통기초 & 전이)</th>
                  <td style="font-size:7.1pt; color:#1B4F72;">{hier_item['horizontal_link']}</td>
                </tr>
              </table>
            </div>

            <!-- [Module 2] Dick & Carey 3단계 과제분석 & 판서 계획 -->
            <div class="tg-module-box">
              <div class="tg-module-head">
                <span>🧠 [Module 2] Dick & Carey 3단계 미시 과제분석 및 판서 구조도</span>
                <span style="font-size:6.8pt; color:#566573;">인지 병목(Bottleneck) 돌파 설계</span>
              </div>
              <div class="inference-row" style="grid-template-columns:1fr 14px 1fr 14px 1fr; margin-bottom:4px;">
                <div class="inf-card c1">
                  <strong style="color:var(--mark-blue);">Step 1. 단서 포착·식별</strong>
                  <div style="margin-top:2px; font-size:7.1pt;">{hier_item['dc_step1']}</div>
                </div>
                <div class="inf-symbol">➔</div>
                <div class="inf-card c2">
                  <strong style="color:var(--mark-green);">Step 2. 관계·맥락 연결</strong>
                  <div style="margin-top:2px; font-size:7.1pt;">{hier_item['dc_step2']}</div>
                </div>
                <div class="inf-symbol">➔</div>
                <div class="inf-card c3">
                  <strong style="color:{meta['color_main']};">Step 3. 구조화·판단·산출</strong>
                  <div style="margin-top:2px; font-size:7.1pt;">{hier_item['dc_step3']}</div>
                </div>
              </div>
              <div style="background:#F8F9F9; border:0.7pt dashed #7F8C8D; border-radius:4px; padding:4px 7px; font-size:7.2pt;">
                <strong style="color:#2C3E50;">📋 칠판/전자칠판 판서 및 시각 구조 요약:</strong> {tg.get('board_plan_summary', '')}
              </div>
            </div>

            <!-- [Module 3] 40분 GRR 수업 운영 시나리오 & 교사 육성 사고구술 대본 -->
            <div class="tg-module-box" style="margin-bottom:0;">
              <div class="tg-module-head">
                <span>⏱️ [Module 3] 40분 수업 운영 시나리오 (GRR: I Do 시범 ➔ We Do 함께하기 ➔ You Do 혼자하기)</span>
                <span style="font-size:6.8pt; background:#D35400; color:#fff; padding:0.5px 5px; border-radius:4px;">교사 육성 대본</span>
              </div>
              <div style="font-size:7.2pt; margin-bottom:3px;">
                <strong>• [도입 5분 | 핵심 질문 & 전시 연결]:</strong> {tg.get('intro_5min', '')}
              </div>
              <div class="tg-script-bubble">
                <strong style="color:#D35400;">🎙️ [전개① I Do (10분) — 교사 육성 3단계 사고구술(Think-Aloud) 실연 대본]:</strong><br>
                {tg.get('ido_think_aloud_script', '')}
              </div>
              <div style="font-size:7.2pt; margin-top:3px;">
                <strong>• [전개② We Do (10분) — QAR 발문 & 학생 예상 반응 & 막힘 해소 스캐폴딩 재발문]:</strong>
                {qa_rows_html}
              </div>
              <div style="font-size:7.2pt; margin-top:4px; padding-top:3px; border-top:0.6pt solid #EAEDED;">
                <strong>• [전개③ You Do (10분) 순회지도 & 정리 (5분) 씨앗 갈무리]:</strong> {tg.get('youdo_and_wrapup', '')}
              </div>
            </div>
          </div>

          <footer class="page-footer">
            <span>교사용 지도서 · {meta['unit_title']} ({code})</span>
            <span class="folio-num">TG-{page_even}</span>
          </footer>
        </article>

        <!-- ==================== 지도서 우측면: Module 4 (모범답안·해설), Module 5 (오개념·수준별), Module 6 (루브릭) ==================== -->
        <article class="page odd-page">
          <div>
            <!-- [Module 4] 학생용 교과서 전 문항 예시 답안 & 도해조직자 해설 -->
            <div class="tg-module-box">
              <div class="tg-module-head">
                <span>✅ [Module 4] 학생용 교과서({page_even}~{page_odd}쪽) 전 문항 모범 답안 및 지도 해설</span>
                <span style="font-size:6.8pt; color:#C0392B; font-weight:700;">인정 답안 기준 포함</span>
              </div>
              {tg.get('answer_key_html', '')}
            </div>

            <!-- [Module 5] 오개념·오류 클리닉 & 수준별 맞춤 지도 (Differentiation) -->
            <div class="tg-module-box">
              <div class="tg-module-head">
                <span>🩺 [Module 5] 빈발 오개념·오류 클리닉 & 수준별 맞춤 스캐폴딩 (Differentiation)</span>
                <span style="font-size:6.8pt; color:#196F3D; font-weight:700;">개별화 피드백 가이드</span>
              </div>
              <table class="std-table" style="margin-bottom:4px;">
                <tr>
                  <th style="width:28%;">학생 빈발 오개념·오류 사례</th>
                  <th style="width:32%;">인지적 원인 진단</th>
                  <th style="width:40%;">교사 즉각 교정 처방 및 피드백</th>
                </tr>
                {mis_rows_html}
              </table>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:5px; font-size:7.2pt;">
                <div style="background:#EBF5FB; border:0.75pt solid #5DADE2; border-radius:4px; padding:4px 6px;">
                  <strong style="color:#1B4F72;">🔽 미도달 학습자 보충 스캐폴딩 (Scaffolding Down)</strong>
                  <div style="margin-top:2px;">{tg.get('scaffolding_down', '')}</div>
                </div>
                <div style="background:#EAFAF1; border:0.75pt solid #58D68D; border-radius:4px; padding:4px 6px;">
                  <strong style="color:#145A32;">🔼 심화 학습자 확장 챌린지 (Scaffolding Up)</strong>
                  <div style="margin-top:2px;">{tg.get('scaffolding_up', '')}</div>
                </div>
              </div>
            </div>

            <!-- [Module 6] Mager 준거 기반 3단계 채점 루브릭 -->
            <div class="tg-module-box" style="margin-bottom:0;">
              <div class="tg-module-head">
                <span>📏 [Module 6] Mager 수행목표 [준거] 직결 3단계 형성평가 채점 루브릭</span>
                <span style="font-size:6.8pt; color:#2C3E50; font-weight:700;">수행평가·관찰평가 겸용</span>
              </div>
              <table class="std-table">
                <tr>
                  <th style="width:16%; text-align:center;">성취 수준</th>
                  <th style="width:84%;">채점 기준 (Mager [조건] + [준거] + [행동] 도달 여부)</th>
                </tr>
                <tr>
                  <td style="text-align:center; font-weight:800; color:#196F3D; background:#EAFAF1;">★ 상 (수행 완수)</td>
                  <td>{rubric.get('high', '')}</td>
                </tr>
                <tr>
                  <td style="text-align:center; font-weight:800; color:#D35400; background:#FEF9E7;">● 중 (부분 완수)</td>
                  <td>{rubric.get('mid', '')}</td>
                </tr>
                <tr>
                  <td style="text-align:center; font-weight:800; color:#C0392B; background:#FDEDEC;">▲ 하 (재지도 요망)</td>
                  <td>{rubric.get('low', '')}</td>
                </tr>
              </table>
            </div>
          </div>

          <footer class="page-footer">
            <span>교사용 지도서 · {l_no}차시 ({lesson_data.get('lesson_title', sub_skill)})</span>
            <span class="folio-num">TG-{page_odd}</span>
          </footer>
        </article>
      </div>
    </section>
    """
    return html


def build_unit_html_files(genre_name, lessons_list, out_dir="output"):
    """단원별 학생용 교과서 HTML 및 교사용 지도서 HTML 생성."""
    os.makedirs(out_dir, exist_ok=True)
    hier_all = load_master_hierarchy()
    hier_genre = hier_all["genres"][genre_name]
    meta = UNIT_META[genre_name]
    unit_id = meta["unit_id"]

    student_spreads = []
    teacher_spreads = []
    student_tabs = [f'<button class="tab-btn active" onclick="filterSpread(\'all\', this)">전 차시 보기 (1~16차시 · 32쪽)</button>']
    teacher_tabs = [f'<button class="tab-btn active" onclick="filterSpread(\'all\', this)">전 차시 지도안 보기 (1~16차시)</button>']

    start_p = meta["start_page"]
    for idx, hier_item in enumerate(hier_genre):
        l_no = idx + 1
        l_data = lessons_list[idx] if idx < len(lessons_list) else {}
        p_even = start_p + idx * 2
        p_odd = p_even + 1

        s_html = render_student_spread(genre_name, l_data, hier_item, p_even, p_odd)
        t_html = render_teacher_guide_spread(genre_name, l_data, hier_item, p_even, p_odd)
        student_spreads.append(s_html)
        teacher_spreads.append(t_html)

        sp_id = f"u{meta['unit_no']}-l{l_no}"
        tg_id = f"tg-u{meta['unit_no']}-l{l_no}"
        layer_c = hier_item["layer_code"]
        student_tabs.append(f'<button class="tab-btn" onclick="filterSpread(\'{sp_id}\', this)">{l_no}차시 ({layer_c})</button>')
        teacher_tabs.append(f'<button class="tab-btn" onclick="filterSpread(\'{tg_id}\', this)">{l_no}차시 ({layer_c})</button>')

    # 1. 학생용 교과서 HTML
    student_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>초등 6학년 문해력 교과서 「읽고 생각하고 표현하고」 — {meta['unit_title']} (전 16차시 · 32쪽)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&family=Noto+Serif+KR:wght@400;600;700&display=swap" rel="stylesheet">
  <style>{MASTER_CSS}</style>
</head>
<body>
  <header class="top-nav">
    <div class="top-nav-row1">
      <div class="brand-area">
        <span class="spec-badge" style="background:{meta['color_main']};">{meta['unit_title']} · 학생용 교과서 (16차시 · 32쪽)</span>
        <h1>초등 6학년 문해력 교과서 「읽고 생각하고 표현하고」 — {meta['unit_subtitle']}</h1>
      </div>
      <div class="ctrl-btns">
        <a class="ctrl-btn gray" href="index.html">🏠 전체 단원 포털</a>
        <a class="ctrl-btn purple" href="{unit_id}_teacher_guide.html">👩‍🏫 이 단원 교사용 지도서 열기</a>
        <button class="ctrl-btn crimson" onclick="toggleAnswerKey()" id="ansToggleBtn">👩‍🏫 교사용 정답·예시답안 겹쳐 보기 (OFF)</button>
        <button class="ctrl-btn blue" onclick="togglePageMode()" id="modeToggleBtn">📄 1쪽씩 세로보기로 전환</button>
        <button class="ctrl-btn" onclick="window.print()">🖨️ PDF 저장 / 인쇄</button>
      </div>
    </div>
    <nav class="tab-bar">
      {''.join(student_tabs)}
    </nav>
  </header>
  <main class="workspace">
    {''.join(student_spreads)}
  </main>
  {JS_CONTROLS}
</body>
</html>"""

    student_path = os.path.join(out_dir, f"{unit_id}_student_textbook.html")
    with open(student_path, "w", encoding="utf-8") as f:
        f.write(student_doc)

    # 2. 교사용 지도서 HTML
    teacher_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>초등 6학년 문해력 교사용 지도서 — {meta['unit_title']} (전 16차시 · 32쪽)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&family=Noto+Serif+KR:wght@400;600;700&display=swap" rel="stylesheet">
  <style>{MASTER_CSS}</style>
</head>
<body class="show-answers">
  <header class="top-nav">
    <div class="top-nav-row1">
      <div class="brand-area">
        <span class="spec-badge" style="background:#2C3E50;">👩‍🏫 교사용 지도서 · {meta['unit_title']} (16차시)</span>
        <h1>초등 6학년 문해력 교사용 지도서 — {meta['unit_title']} ({meta['unit_subtitle']})</h1>
      </div>
      <div class="ctrl-btns">
        <a class="ctrl-btn gray" href="index.html">🏠 전체 단원 포털</a>
        <a class="ctrl-btn purple" href="{unit_id}_student_textbook.html">📘 이 단원 학생용 교과서 열기</a>
        <button class="ctrl-btn blue" onclick="togglePageMode()" id="modeToggleBtn">📄 1쪽씩 세로보기로 전환</button>
        <button class="ctrl-btn" onclick="window.print()">🖨️ PDF 저장 / 인쇄</button>
      </div>
    </div>
    <nav class="tab-bar">
      {''.join(teacher_tabs)}
    </nav>
  </header>
  <main class="workspace">
    {''.join(teacher_spreads)}
  </main>
  {JS_CONTROLS}
</body>
</html>"""

    teacher_path = os.path.join(out_dir, f"{unit_id}_teacher_guide.html")
    with open(teacher_path, "w", encoding="utf-8") as f:
        f.write(teacher_doc)

    return student_path, teacher_path
