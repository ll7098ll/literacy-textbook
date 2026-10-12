# 🤖 06. 멀티 서브에이전트(Subagent) 병렬 집필·조판 엔지니어링 아키텍처

본 문서는 총 80차시(학생용 교과서 160쪽 + 교사용 지도서 160쪽 = 총 320쪽 B5 지면, 약 3.3MB HTML 코드) 규모의 방대한 교과서 프로젝트를 **단 한 줄의 지문 생략(`"..."`)이나 필드 누락 없이** 완성하기 위해 설계한 **멀티 서브에이전트 오케스트레이션 파이프라인**을 설명합니다.

---

## 1. 문제 정의: 단일 LLM 컨텍스트의 한계와 해결 전략

* **토큰 병목 문제**: 5대 단원 × 16차시(총 80차시)에 걸쳐 실제 출간 원문 지문, 인라인 텍스트 코딩, 3단계 사고구술, 장르별 도해조직자, 1,266개의 교사용 정답 오버레이(`.t-ans`), 그리고 교사용 지도서 6대 모듈을 단일 에이전트가 순차 생성하면 컨텍스트 포화로 인해 지문 축약이나 후반부 품질 저하가 발생합니다.
* **핵심 엔지니어링 해법 — 「스키마 중앙화 + 5대 단원 에이전트 동시 병렬화 + 단원 내 4-Batch 분할」**:
  1. **마스터 위계 자동 주입(`scripts/html_builder.py`)**: 마스터 엑셀의 86개 위계 데이터를 `data/g6_master_hierarchy.json`으로 정규화하여 렌더러가 자동 주입함으로써, 집필 에이전트는 오직 **지문·사고구술·도해조직자·지도안 본문**에만 100% 토큰을 집중하도록 설계했습니다.
  2. **5대 장르 전담 서브에이전트 병렬 가동**: `define_subagent`로 정의한 `unit-textbook-author`를 5개 단원(`시`, `이야기`, `수필`, `설명문`, `논설문`)에 동시에 호출하여 작업 시간을 1/5로 단축했습니다.
  3. **인지 층위별 4-Batch 분할 생성**: 각 단원 에이전트가 16차시를 한 번에 쓰지 않고 4개 배치 파일(`batch1_v1.py` [사실 1~4차시], `batch2_v2.py` [추론 5~8차시], `batch3_v3.py` [평가·독립읽기 9~11차시], `batch4_w.py` [쓰기 12~16차시])로 분할 저장하여 차시당 평균 2만 바이트 이상의 초고밀도 품질을 유지했습니다.

---

## 2. 파이프라인 아키텍처 다이어그램

```mermaid
flowchart TB
    Excel["📊 초1_6학년_장르별_문해력_하위기능_및_목표위계_마스터.xlsx\n(6학년 86개 위계: 공통기초 6 + 5대 장르 80)"]
    Texts["📖 기출간 원문 & 국가공식 통계 DB\n(research/8~12_*.md & backup/꼴뚜기.txt)"]

    Excel --> HierJSON["🗄️ data/g6_master_hierarchy.json"]
    HierJSON --> Slices["단원별 슬라이스 배포\ndata/units/unit1~5/hierarchy.json"]
    Texts --> Slices

    subgraph ParallelAgents["🚀 5대 단원 전담 서브에이전트 동시 병렬 집필 (4-Batch System)"]
        U1["📘 Unit 1 Agent (시 16차시)\nbatch1_v1 ~ batch4_w"]
        U2["📗 Unit 2 Agent (이야기 16차시)\nbatch1_v1 ~ batch4_w"]
        U3["📙 Unit 3 Agent (수필 16차시)\nbatch1_v1 ~ batch4_w"]
        U4["📕 Unit 4 Agent (설명문 16차시)\nbatch1_v1 ~ batch4_w"]
        U5["📓 Unit 5 Agent (논설문 16차시)\nbatch1_v1 ~ batch4_w"]
    end

    Slices --> ParallelAgents
    ParallelAgents --> Builder["⚙️ scripts/html_builder.py &\nscripts/build_master_portal_and_fullbooks.py"]

    Builder --> Out1["📘 학생용 교과서 HTML 6종\n(단원별 5권 + 전권 합본 160쪽)"]
    Builder --> Out2["👩‍🏫 교사용 지도서 HTML 6종\n(단원별 5권 + 전권 합본 160쪽)"]
    Builder --> Out3["🏠 통합 마스터 포털 (index.html)\n& Playwright 2x Retina 캡쳐본 16종"]
```

---

## 3. 재빌드 및 커스터마이징 방법 (How to Rebuild)

로컬 환경에서 특정 차시의 지문이나 활동을 수정한 뒤 전체 HTML 교과서와 지도서를 다시 빌드하려면 아래 명령 한 줄만 실행하면 됩니다.

```bash
# 5대 단원 배치 병합 + 단원별 교과서/지도서 10종 + 전권 합본 2종 + 마스터 포털 일괄 빌드
python scripts/build_master_portal_and_fullbooks.py
```
