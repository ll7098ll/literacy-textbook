# 📚 초등 6학년 문해력 교과서 「읽고 생각하고 표현하고」 & 교사용 지도서
### — 마스터 위계(86단위) · 기출간 원문 지문 · 어댑티브 모듈러 레이아웃 기반 전 80차시 완결 출판 시스템 —

<p align="center">
  <img src="https://img.shields.io/badge/Curriculum-2022%20개정%20국어과%20[6국]-27AE60?style=for-the-badge" alt="Curriculum" />
  <img src="https://img.shields.io/badge/Target-초등%206학년%20(12~13세)-2980B9?style=for-the-badge" alt="Target" />
  <img src="https://img.shields.io/badge/Scale-5대%20장르%20×%2016층위%20=%2080차시-E67E22?style=for-the-badge" alt="Scale" />
  <img src="https://img.shields.io/badge/Pages-교과서%20160쪽%20+%20지도서%20160쪽-8E44AD?style=for-the-badge" alt="Pages" />
  <img src="https://img.shields.io/badge/Teacher%20Overlay-1,266%20Interactive%20Slots-C0392B?style=for-the-badge" alt="Teacher Overlay" />
  <img src="https://img.shields.io/badge/License-MIT%20/%20Educational%20Open-34495E?style=for-the-badge" alt="License" />
</p>

<p align="center">
  <img src="assets/screenshots/00_hero_banner_composite.png" alt="초등 6학년 문해력 교과서 및 교사용 지도서 전권 대표 쇼케이스" width="100%" />
</p>

---

## 🌟 프로젝트 개요 (Overview)

본 프로젝트는 초등 국어 교육 현장의 고질적 문제인 **“토막글 중심의 얕은 독해”**, **“지문 역변환식 단편 문항”**, **“읽기와 쓰기의 단절”**을 극복하기 위해, 국내외 교육과정과 인지심리학적 독해·작문 이론을 집대성하여 개발된 **초등학교 6학년 대상의 정규 문해력 교과서 및 교사용 지도서 전권 출판 시스템**입니다.

기존 상용 교과서나 독해 문제집의 형식을 탈피하여, **[초1_6학년_장르별_문해력_하위기능_및_목표위계_마스터.xlsx](data/초1_6학년_장르별_문해력_하위기능_및_목표위계_마스터.xlsx)**에 수록된 6학년 86개 위계(공통기초 6 + 5대 장르 80)를 뼈대로 삼고, 100% 실제 출간된 문학 원문과 국가공인 통계·판례를 무생략 수록하여 **B5 160쪽(80개 2쪽 펼침면) 분량의 학생용 교과서**와 **동일 분량의 교사용 지도서**를 웹과 인쇄 출판이 모두 가능한 단일 HTML5/CSS3 엔진으로 완결 구현했습니다.

---

## 🏛️ 5대 핵심 교육공학 아키텍처

```mermaid
flowchart LR
    subgraph S1["1. 표준 위계 정합성"]
        A1["국내외 교육과정 516개 위계\n(2022 개정, CCSS, PIRLS)"] --> A2["6학년 86개 마스터 위계\n(공통기초 6 + 장르 80)"]
    end

    subgraph S2["2. 인지 과제분석"]
        B1["Dick & Carey 3단계\nStep 1 단서 포착\nStep 2 관계·맥락 연결\nStep 3 구조화·판단·산출"]
    end

    subgraph S3["3. 사고구술 & GRR"]
        C1["3단계 미시 사고구술 루프\n💭질문 ➔ 🧠단서 ➔ ✅확정\n+ GRR 4단계 스캐폴딩 소거"]
    end

    subgraph S4["4. 전이 및 글쓰기"]
        D1["읽기↔쓰기 1:1 수평 전이\n씨앗 보관함 🌱\n+ 읽기 도해 미러링 개요도\n+ 2층 고행간 첨삭 줄공책"]
    end

    S1 --> S2 --> S3 --> S4
```

1. **지문 역변환 제로 원칙 (Zero Reverse-Engineering)**:
   * 지문에 맞춰 임의로 문항을 만드는 방식을 배제하고, 교육과정 성취기준과 인지 발달 위계에 입각한 16대 표준 층위(`V1 사실 4차시` ➔ `V2 추론 4차시` ➔ `V3 평가·독립읽기 3차시` ➔ `W 과정중심 쓰기 5차시`)를 5대 장르(시·이야기·수필·설명문·논설문)에 일관되게 적용했습니다.
2. **100% 검증된 실제 출간 원문 & 공공 팩트체크 데이터 탑재**:
   * 진형민 단편동화 『꼴뚜기』(원문 7,500자 전 장면 분절 수록), 법정 〈무소유〉(난초 일화 원문), 장영희 〈괜찮아〉, 이준관 〈구부러진 길〉, 정호승 〈봄길〉, 안도현 〈우리가 눈발이라면〉, 윤동주 〈새로운 길〉, 도종환 〈담쟁이〉, 박완서 〈꼴찌에게 보내는 갈채〉 등 실제 문학 작품 전문 수록.
   * 질병관리청(청소년건강행태조사), 극지연구소(KOPRI), 한국항공우주연구원(KARI), 한국소비자원, 농림축산검역본부, 한국언론진흥재단(Y축 절단 그래프 왜곡 사례), 문체부·한국저작권위원회(생성형 AI 저작권 안내서 및 미 저작권청 판례) 등 100% 실재하는 공공 통계와 판례 원문 수록.
3. **Dick & Carey 3단계 미시 인지 과제분석 (유기적 활동 사슬)**:
   * 모든 차시의 학습 활동은 독립된 파편 문항이 아니라, **`Step 1 단서 포착 표` ➔ `Step 2 장르 시그니처 도해조직자` ➔ `Step 3 요약·추론방정식·판결문 산출`**이 굵은 화살표(`▼`)로 이어지는 유기적 인지 파이프라인으로 설계되었습니다.
4. **QAR 발문 + 3단계 미시 사고구술 루프 + GRR 4단계 점진적 책임 이양**:
   * 모든 날개 스캐폴딩과 교사 발문은 **`[1단계 멈춤 질문] ➔ [2단계 단서+배경지식 연결] ➔ [3단계 의미 확정 및 자기점검]`** 공식을 따릅니다.
   * 차시 전개에 따라 스캐폴딩이 점진적으로 옅어지는 **GRR 4단계(Level 1 `I Do` ➔ Level 2 `We Do 1` ➔ Level 3 `We Do 2` ➔ Level 4 `You Do` 독립적 읽기)**를 지면 레이아웃에 직접 구현했습니다.
5. **읽기-쓰기 1:1 수평 전이 (Writing Seed Dock & 2층 첨삭 스튜디오)**:
   * 매 읽기 차시 하단에 **`[🌱 내 글 씨앗 보관함]`**을 배치하여 읽기에서 발견한 소재·표현·근거를 적립하고, 12~14차시 쓰기 기획·조직 시 이를 그대로 소환합니다.
   * 읽을 때 분석한 도해조직자를 그대로 뒤집어 내 글의 개요 설계도로 미러링하며, 15~16차시에는 **아랫단(연필 초고) + 윗단(색펜 교정부호 첨삭)의 2층 고행간(12mm) 줄노트**에서 3단계 초인지 퇴고를 수행합니다.

---

## 💻 주요 인터랙티브 기능 (Interactive Features)

| 기능 | 스크린샷 미리보기 | 설명 및 활용 방법 |
| :--- | :---: | :--- |
| **👩‍🏫 교사용 정답 오버레이<br/>(One-Click Answer Key)** | ![Answer Overlay](assets/screenshots/03_unit1_poetry_answer_on.png) | 상단 빨간색 버튼을 누르면 80차시 전 지면의 모든 빈칸, 표, 도해조직자, 줄공책, 씨앗 메모란(**총 1,266개 슬롯**)에 **빨간펜 모범 답안(`.t-ans`)**이 즉시 겹쳐서 표시됩니다. 전자칠판 수업 시 최고의 편의성을 제공합니다. |
| **📖 2쪽 펼침면 ↔ 1쪽 세로보기<br/>(Layout Mode Toggle)** | ![Portal Overview](assets/screenshots/01_master_portal_overview.png) | 책상 위에서 좌(지문·사고구술) ↔ 우(3단계 활동 사슬)가 한눈에 펼쳐지는 **2쪽 펼침면(Spread) 모드**와, 태블릿·모바일 스크롤에 최적화된 **1쪽 세로보기 모드**를 실시간 전환할 수 있습니다. |
| **🖨️ 인쇄 / PDF 저장 최적화<br/>(Print-Ready CSS Engine)** | ![Print Ready](assets/screenshots/15_layout_catalog_13types.png) | `@media print` B5 규격(`182mm × 257mm`) 페이지 분할 스타일이 내장되어 있어, 브라우저 인쇄(Ctrl+P) 시 웹 상단 바가 자동으로 숨겨지고 정규 교과서 출판물 지면 그대로 PDF 추출이 가능합니다. |

---

## 📸 고해상도 실제 지면 갤러리 (Visual Showcase Gallery)

### 1. 통합 마스터 포털 (Curriculum Navigator)
> 80차시 전체 진도표와 단원별 분권 바로가기를 제공하는 종합 대시보드입니다.

![Master Portal](assets/screenshots/01_master_portal_overview.png)

---

### 2. 1단원: 시 (Poetry) — 이준관 〈구부러진 길〉 & 정호승 〈봄길〉
> 중앙 시 감상 마당, 방사형 주석 콜아웃, 오감 심상 팔레트, 2층 고행간 시어 조탁 노트를 지원합니다.

| 1차시: 사실적 읽기 (이준관 〈구부러진 길〉 펼침면) | 5차시: 교사용 정답 오버레이 ON (정호승 〈봄길〉 추론) | 16차시: 과정중심 쓰기 (2층 시어 조탁 노트 & 교정부호) |
| :---: | :---: | :---: |
| ![Unit 1 Reading](assets/screenshots/02_unit1_poetry_spread.png) | ![Unit 1 Answer Overlay](assets/screenshots/03_unit1_poetry_answer_on.png) | ![Unit 1 Writing Studio](assets/screenshots/04_unit1_poetry_writing.png) |

---

### 3. 2단원: 이야기 (Narrative) — 진형민 『꼴뚜기』
> 7,500자 원문 무생략 분절, 역순행 시간 재배열 4단 이야기 산, 4인 교실 모의 법정 양팔 저울 판결문을 지원합니다.

| 3차시: 역순행 시간 재배열 & 이야기 산 도해조직자 | 10차시: 피고인 오선재·길이찬 4인 교실 모의 법정 판결 |
| :---: | :---: |
| ![Unit 2 Story Mountain](assets/screenshots/05_unit2_narrative_spread.png) | ![Unit 2 Mock Trial](assets/screenshots/06_unit2_narrative_mock_trial.png) |

---

### 4. 3단원: 수필 (Essay) — 법정 〈무소유〉 & 장영희 〈괜찮아〉
> 외적 경험(`🔵`)과 내적 성찰(`🔴`)의 투트랙 타임라인, 일상 오브제 상징 추론, 과거-현재 이중 시선 수필 쓰기를 지원합니다.

<p align="center">
  <img src="assets/screenshots/07_unit3_essay_spread.png" alt="3단원 수필 법정 무소유 & 장영희 괜찮아" width="85%" />
</p>

---

### 5. 4단원: 설명문 (Expository) — 과학·환경·기술 다중 매체
> 6대 설명 구조(분류·분석·비교대조·순서·인과·문제해결) 도해, 산호 백화현상(84%) 추론, 스마트 팜 3종 매체 교차 검증을 지원합니다.

| 3차시: 북극·남극 비교대조 & 이상기후 5단계 연쇄 인과 | 11차시: 스마트 팜 3종 다중매체 교차검증 (코넬식 독립읽기) |
| :---: | :---: |
| ![Unit 4 Expository Comparison](assets/screenshots/08_unit4_expository_spread.png) | ![Unit 4 Multi-Media](assets/screenshots/09_unit4_expository_multimedia.png) |

---

### 6. 5단원: 논설문 (Argumentative) — 시사 쟁점 & 팩트체크
> 파르테논 3단 논증 피라미드, 숨은 전제(Warrant) 복원, Y축 절단 그래프 왜곡 팩트체크, 생성형 AI 저작권 판례 토론을 지원합니다.

| 3차시: 자율선택급식 파르테논 3단 논증 피라미드 도해 | 11차시: Y축 절단 통계 왜곡 팩트체크 & AI 저작권 판례 토론 |
| :---: | :---: |
| ![Unit 5 Argumentative Structure](assets/screenshots/10_unit5_argumentative_spread.png) | ![Unit 5 Fact-Check & AI Debate](assets/screenshots/11_unit5_factcheck_ai_debate.png) |

---

### 7. 교사용 지도서 (Teacher's Guide 6-Module Plans)
> Mager 목표·위계 해설, Dick & Carey 과제분석·판서, 40분 육성 사고구술 대본, 전 문항 모범답안, 오개념 클리닉, 3단계 루브릭을 완비했습니다.

| 1단원 시 지도안 (Mager·사고구술·판서) | 2단원 이야기 지도안 (모의법정·오개념) | 5단원 논설문 지도안 (팩트체크·AI토론 루브릭) |
| :---: | :---: | :---: |
| ![Teacher Guide Poetry](assets/screenshots/12_teacher_guide_poetry.png) | ![Teacher Guide Narrative](assets/screenshots/13_teacher_guide_narrative.png) | ![Teacher Guide Argumentative](assets/screenshots/14_teacher_guide_argumentative.png) |

---

## 📋 80차시 마스터 교육과정 편제표 (Curriculum Master Syllabus)

| 차시 범위 | 대분류 영역 | 16대 표준 인지·표현 층위 (`G6-*-`) | 5대 장르별 적용 화제 및 텍스트 |
| :---: | :--- | :--- | :--- |
| **1차시** | **1. 사실적 이해** | `V1-1` 내용 확인 (명시적 정보·대상·사실 식별) | • 시: 〈구부러진 길〉 화자·감각어·형태소 식별<br/>• 이야기: 『꼴뚜기』 급식실 장면 인물·배경<br/>• 수필: 〈무소유〉 체험 사실(`🔵`) vs 성찰(`🔴`)<br/>• 설명: 생태계 분해자 정의·수치 식별<br/>• 논설: 스쿨존 스마트폰 사실(Fact) vs 주장(Claim) |
| **2차시** | **1. 사실적 이해** | `V1-2` 관계 확인 (지시·인과·문장골격·비유) | 지시어 역추적, 문장 필수 성분(주·목·서 골격) 추출, 인과 사슬·비유 관계망 확인 |
| **3차시** | **1. 사실적 이해** | `V1-3` 구조 확인 (갈래별 미시·거시 구조 도해) | • 시: 1~3연 시상 전개 구조도<br/>• 이야기: 역순행 재배열 4단 이야기 산<br/>• 수필: 시작-중간-끝 투트랙 타임라인<br/>• 설명: 비교대조 매트릭스 & 연쇄 인과 도미노<br/>• 논설: 파르테논 3단 논증 피라미드 |
| **4차시** | **1. 사실적 이해** | `V1-4` 요약 및 주제 확인 (골격 요약·제목 짓기) | 4대 거시 규칙(삭제·선택·일반화·재구성) 적용 주·목·서 1문장 압축 요약 및 새 제목 리브랜딩 |
| **5차시** | **2. 추론적 이해** | `V2-1` 어휘·비유·관용표현·형태소 문맥 추론 | 다의어 사전적 의미 vs 시적/학술적/설득적 함축 의미, 관용구·속담·중심 오브제 상징 추론 |
| **6차시** | **2. 추론적 이해** | `V2-2` 생략된 상황·인과·숨은 전제 추론 | 행간에 생략된 내면 갈등 복원, 복선 추적, 거시 지시어 역추적, 논증의 **숨은 전제(Warrant)** 복원 |
| **7차시** | **2. 추론적 이해** | `V2-3` 인물 심리·화자 정서·시각자료 추론 | 비언어적 침묵·집단 방관 심리 추론, 필자의 시선 온도 추론, 텍스트+통계도표 교차 통합 추론 |
| **8차시** | **2. 추론적 이해** | `V2-4` 작가 의도·관점·시점·맥락 추론 | 서술 시점(1인칭/3인칭) 비교, 작가의 삶·시대적 맥락 결합 창작 의도 및 찬반 사설 관점 추론 |
| **9차시** | **3. 평가적 이해** | `V3-1` 표현·서술 방식 및 근거 적절성 평가 | Tell vs Show 묘사 비교, 문체 효과 비평, 단정적 표현 교정, **근거 자료 3점 신호등 검증** |
| **10차시** | **3. 평가적 이해** | `V3-2` 작품 공감·인물선택·논리 타당성 평가 | **4인 교실 모의 법정 판결문**, 삶의 가치관 비교 비평, 출처 신뢰성 검증, **4대 논리 오류 판별** |
| **11차시** | **3. 평가적 이해** | `V3-3` 내 삶 연결·팩트체크 (**독립적 읽기 `You Do`**) | • 시: 〈우리가 눈발이라면〉 자율 분석 & 패러디<br/>• 이야기: 『꼴뚜기』 결말 국수 실습 & 실천 선언문<br/>• 수필: 〈꼴찌에게 보내는 갈채〉 & 삶의 재해석<br/>• 설명: ‘스마트 팜’ 3종 다중매체 교차검증<br/>• 논설: **Y축 절단 통계 왜곡 팩트체크 & AI 저작권 토론** |
| **12차시** | **4. 표현하기** | `W1` 계획하기 (목적·독자·주제·갈래 설정) | 1~11차시 `[🌱 내 글 씨앗 보관함]` 총소환, 예상 독자 분석 및 1문장 핵심 주제문 확정 |
| **13차시** | **4. 표현하기** | `W2` 내용 생성하기 (글감·감각·근거자료 수집) | 오감 심상 팔레트, 입체적 인물 프로파일, 이중 시선 글감, 3점 검증 통과 근거 자료 뱅크 구축 |
| **14차시** | **4. 표현하기** | `W3` 내용 조직하기 (읽기 구조 미러링 개요 설계) | 3차시(`V1-3`) 읽기 도해조직자를 1:1 미러링한 내 글 건축 설계도(4연/4단플롯/3단수필/개요표) 작성 |
| **15차시** | **4. 표현하기** | `W4` 초고 집필하기 (장르별 핵심 표현 전략) | 장르 표현 뱅크(감각어/Show묘사/대화문/객관적설명/공식인용)를 적용한 완성된 초고 집필 |
| **16차시** | **4. 표현하기** | `W5` 고쳐쓰기 (내용·조직·표현 3단계 퇴고) | **2층 고행간(12mm) 첨삭 줄공책**에서 3단계 루브릭 & 문장 성분 호응(`[6국04-05]`) 교정부호 퇴고 |

---

## 📁 저장소 디렉토리 구조 (Repository Layout)

```
.
├── README.md                                  # 🏆 메인 프로젝트 쇼케이스 문서
├── LICENSE                                    # MIT 및 교육용 오픈 라이선스
├── .gitignore                                 # Git 제외 설정
├── index.html                                 # 🌐 GitHub Pages 루트 엔트리 (마스터 포털)
│
├── assets/
│   └── screenshots/                           # 📸 2x Retina 고해상도 실제 렌더링 캡쳐본 (16종)
│       ├── 00_hero_banner_composite.png
│       ├── 01_master_portal_overview.png
│       ├── 02_unit1_poetry_spread.png ~ 11_unit5_factcheck_ai_debate.png
│       └── 12_teacher_guide_poetry.png ~ 15_layout_catalog_13types.png
│
├── docs/                                      # 📑 체계적 연구·설계·교육공학 백서 세트 (6종)
│   ├── 01_CURRICULUM_ARCHITECTURE.md          # 초1~6학년 위계(516단위) 및 6학년 86개 마스터 위계 해설서
│   ├── 02_TEXT_SELECTION_REPORT.md            # 5대 장르 24개 슬롯 기출간 원문 대조 및 공식 통계 출처 백서
│   ├── 03_EDITORIAL_LAYOUT_SYSTEM.md          # B5 12-Column 어댑티브 모듈러 그리드 & 디자인 시스템 규격서
│   ├── 04_PEDAGOGY_AND_THINK_ALOUD.md         # QAR 발문 + 3단계 사고구술 + GRR 4단계 스캐폴딩 프로토콜
│   ├── 05_TEACHER_GUIDE_MANUAL.md             # 교사용 지도서 6대 모듈 활용 매뉴얼 및 수업 운영 가이드
│   └── 06_MULTI_AGENT_PIPELINE.md             # Antigravity 멀티 서브에이전트 병렬 집필 아키텍처
│
├── textbooks/                                 # 📘 브라우저에서 바로 열리는 완성본 HTML 파일군 (14종)
│   ├── index.html                             # 통합 마스터 포털 & 80차시 네비게이터
│   ├── full_student_textbook_80lessons.html   # 전권 합본 학생용 교과서 (80차시 · 160쪽)
│   ├── full_teacher_guide_80lessons.html      # 전권 합본 교사용 지도서 (80차시 · 160쪽)
│   ├── unit1_poetry_student_textbook.html ~ unit5_argumentative_student_textbook.html (5종)
│   ├── unit1_poetry_teacher_guide.html ~ unit5_argumentative_teacher_guide.html (5종)
│   └── sample_layout_catalog_13types.html     # 13종 레이아웃 종합 카탈로그 (26쪽)
│
├── data/                                      # 🗄️ 원천 데이터베이스
│   ├── 초1_6학년_장르별_문해력_하위기능_및_목표위계_마스터.xlsx # 516개 전체 위계 마스터 엑셀
│   ├── g6_master_hierarchy.json               # 6학년 86개 위계 정밀 JSON DB
│   └── units/                                 # 5대 단원별 4-Batch 소스 코드 및 lessons_all.json
│
└── scripts/                                   # ⚙️ 빌드 및 캡쳐 자동화 엔진
    ├── html_builder.py                        # 단원별 HTML 렌더러
    ├── build_master_portal_and_fullbooks.py   # 전권 합본 & 포털 어셈블러
    └── capture_screenshots.py                 # Playwright 2x Retina 캡쳐 자동화 스크립트
```

---

## 🚀 빠른 시작 및 배포 가이드 (Quick Start & Deployment)

### 1. 로컬 환경에서 바로 보기
별도의 백엔드 서버나 빌드 도구 없이, 최신 웹 브라우저(Chrome, Edge, Safari 등)에서 `index.html`을 더블 클릭하면 모든 교과서와 지도서가 즉시 실행됩니다.

```bash
# 저장소 복제
git clone https://github.com/<your-username>/literacy-textbook-grade6.git
cd literacy-textbook-grade6

# 브라우저로 마스터 포털 열기
start index.html        # Windows
open index.html         # macOS
```

### 2. GitHub Pages 무료 웹 호스팅 활성화
본 저장소는 순수 정적 웹 표준(HTML5/CSS3/Vanilla JS)으로 제작되어 GitHub Pages를 통해 1분 만에 전 세계에 온라인 교과서로 배포할 수 있습니다.

1. 저장소 상단의 **`Settings`** ➔ 좌측 메뉴 **`Pages`**로 이동합니다.
2. **Build and deployment** 항목의 **Source**를 `Deploy from a branch`로 선택합니다.
3. **Branch**를 `main` (또는 `master`), 폴더를 **`/(root)`**로 지정한 뒤 **Save**를 클릭합니다.
4. 약 1분 후 제공되는 URL(`https://<username>.github.io/<repo>/`)로 접속하면 온라인 인터랙티브 교과서가 활성화됩니다.

### 3. 전체 데이터 수정 및 재빌드
특정 차시의 지문이나 활동을 수정한 뒤 전체 80차시 합본을 다시 생성하려면 아래 명령을 실행합니다.

```bash
# 전 단원 배치 병합 + 단원별 교과서 10종 + 전권 합본 2종 + 마스터 포털 일괄 재빌드
python scripts/build_master_portal_and_fullbooks.py

# 고해상도 스크린샷 16종 일괄 다시 캡쳐 (Playwright 필요)
python scripts/capture_screenshots.py
```

---

## 📄 저작권 및 라이선스 안내 (License)

* **소프트웨어 및 조판 엔진 (Code & Layout Engine)**: [MIT License](LICENSE)에 따라 자유롭게 수정·활용·배포할 수 있습니다.
* **교육과정 위계 및 교수학습 설계 (Curriculum & Pedagogy)**: 교육 및 연구 목적의 비상업적 무료 이용을 전면 개방합니다.
* **인용 지문 저작권 고지 (Educational Fair Use Notice)**: 본 교과서 시안에 수록된 문학 작품 및 공공 저작물은 대한민국 저작권법 제25조(학교교육 목적 등에의 이용) 및 연구 시연 목적에 따라 출전을 명시하고 인용하였습니다. 상세 서지 정보 및 국가 공식 통계 출처는 [`docs/02_TEXT_SELECTION_REPORT.md`](docs/02_TEXT_SELECTION_REPORT.md)에 투명하게 공개되어 있습니다.
