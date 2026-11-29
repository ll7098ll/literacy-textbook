# book — 종이책 조판 + 디지털 교과서 (파일럿)

원고 하나로 **인쇄용 PDF**와 **상호작용 디지털 교과서**를 함께 만든다. 지금은 2단원(이야기 『꼴뚜기』)의 1·3·16차시만 들어 있는 파일럿이다.

- 디지털 교과서: <https://ll7098ll.github.io/literacy-textbook/>
- 조판 PDF: [`pilot/`](pilot/) (교정용 = 재단 크기, 재단선 = 인쇄소 전달용)
- 설계 문서: [`docs/06_종이책_디지털_교과서_제작/`](../docs/06_종이책_디지털_교과서_제작/)

```
기존 원고  data/units/<단원>/lessons_all.json   (HTML 조각 + 인라인 스타일)
   │  tools/convert_legacy.py  → 디자인을 걷어 내고 의미 단위로 옮김
   │  tools/curation.py        → 순서 배열·이야기 산·첨삭 줄공책 등 차시별 구조
   ▼
구조화 원고  content/<단원>/lNN.json   (schema: book-lesson/1)
   ├─ print/build_print.py  → pilot/*.pdf          (B5, 재단 여백 3mm, 재단선)
   └─ digital/ (React+Vite) → GitHub Pages 사이트
공용 색·표시 약속  shared/tokens.css
```

## 준비

- Python 3.12, `pip install beautifulsoup4 playwright pypdf pymupdf`
- Node 22, `npm ci` (이 폴더에서)
- PDF와 점검에는 설치된 Chrome을 쓴다(Playwright `channel="chrome"`).

## 명령 (저장소 맨 위 폴더에서)

| 할 일 | 명령 |
| :-- | :-- |
| 80차시 전체 변환 가능성 점검 | `python book/tools/convert_legacy.py --report` |
| 파일럿 차시 원고 다시 만들기 | `python book/tools/convert_legacy.py --unit unit2_narrative --lessons 1 3 16` |
| 인쇄용 PDF 만들기 | `python book/print/build_print.py` |
| PDF를 펼침면 PNG로 보기 | `python book/tools/preview_pdf.py book/pilot/<교정용.pdf> <폴더>` |
| 디지털 교과서 개발 서버 | `npm --prefix book run dev -- --port 5183` |
| 디지털 교과서 빌드 | `npm --prefix book run build` → `book/out/digital/` |
| 디지털 상호작용 점검(30항목) | `python book/tools/test_digital.py http://localhost:5183` |
| GitHub Pages에 배포 | `python book/tools/publish_pages.py` (`--dry-run`으로 조립만) |

`build_print.py`는 끝날 때 쪽수, 폰트 내장 여부, 판면 넘침, 4의 배수 여부를 알려 준다.
배포는 `gh-pages` 브랜치에 빌드 결과를 올리는 방식이다. 자동 배포가 필요하면 `deploy/pages.yml`을 `.github/workflows/`로 옮긴다(푸시 토큰에 `workflow` 권한 필요).

## 차시를 늘리는 순서

1. `convert_legacy.py --lessons …`로 원고를 만든다. 원고와 정답 슬롯 수가 다르면 변환이 멈춘다.
2. 화면과 PDF를 보고, 일반 상자(`box`/`group`)로 옮겨진 곳 가운데 의미 있는 구조(순서·도해·첨삭)는 `tools/curation.py`의 `LESSON_RULES`에 차시 규칙으로 추가한다.
3. 빈칸 `accept`(허용 답) 초안을 편집자가 검토한다.
4. `build_print.py`, `test_digital.py`를 다시 돌린다.
