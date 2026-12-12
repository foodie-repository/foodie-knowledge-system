---
marp: true
lang: ko
theme: foodie-arch
size: 16:9
paginate: true
footer: Foodie Knowledge System
---

<!-- _class: lead -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div class="meta">Foodie Knowledge System</div>

# 여러 AI 도구와 함께 쓰는 개인 지식 베이스

대화는 어디에 저장하고, 어떤 근거로 운영 규칙을 바꿀까?

<div class="chapters">01　저장　　　 02　분류　　　 03　관리　　　 04　조회</div>

---

# 다른 AI 도구로 작업을 이어 간다면

<p class="subtitle">한 도구에서 보고서의 집계 기준을 정한 뒤, 다른 도구에서 지난달 보고서를 수정한다고 가정해 봅시다.</p>

| 확인할 질문 | 가장 먼저 볼 곳 | 판단 기준 |
| --- | --- | --- |
| 이번 달에도 같은 집계 기준을 쓸까? | 프로젝트의 기준 문서 | 지금 유효한 범위와 예외를 확인합니다. |
| 지난번에는 왜 이 기준을 택했을까? | 결정 기록과 당시 대화 | 결정의 근거가 빠졌을 때 대화에서 보충합니다. |
| 다른 보고서에도 이 방법을 쓸까? | 허브의 공통 방법 초안 | 출처와 적용 조건을 확인한 뒤 검토합니다. |

<p class="takeaway">현재 기준과 당시 판단의 배경을 구분하면, 서로 다른 도구에서도 같은 근거를 확인할 수 있습니다.</p>

---

# 무엇을 어디에 보관할까?

<p class="subtitle">원본은 각 프로젝트에 보관하고, 허브에는 원본의 위치와 결정 근거를 기록합니다.</p>

<div class="diagram-frame">
  <img src="../diagrams/svg/01-system-layers.svg" alt="대화 기록은 로컬에 저장하고, 사람이 승인한 제안만 지식 허브나 전역 지침에 반영한다." />
</div>

<p class="takeaway">대화 DB와 열람 파일은 Git과 클라우드 동기화 대상에서 제외합니다.</p>

---

# 대화가 검색 가능한 기록이 되기까지

<p class="subtitle">도구의 로그를 읽기 전용으로 열고, 형식이 다른 메시지와 작업 기록을 공통 이벤트로 바꿉니다.</p>

<div class="diagram-frame">
  <img src="../diagrams/svg/02-storage-pipeline.svg" alt="도구별 어댑터가 읽은 기록은 공통 이벤트로 변환돼 SQLite에 저장되고 FTS5로 검색된다." />
</div>

<p class="takeaway">예전 내용은 변경 이력에 남깁니다. 검색 색인은 최신 내용을 따라갑니다.</p>

---

# SQLite와 FTS5를 함께 쓰는 이유

<p class="subtitle">한 기기에서 수집 작업을 한 번에 하나씩 실행하는 환경을 기준으로 선택했습니다.</p>

| 역할 | 선택 | 이 방식으로 할 수 있는 일 |
| --- | --- | --- |
| 이력 보관 | SQLite | 한 세션의 기록과 색인을 함께 갱신합니다. 실패하면 해당 세션의 변경을 되돌립니다. |
| 키워드 검색 | FTS5 | 오류 코드와 경로를 찾습니다. 한글은 두 글자씩 나눠 단어 일부로도 찾을 수 있게 합니다. |
| 관계 확인 | 명시된 ID | 도구 호출과 결과를 연결하고, 같은 세션에서 앞뒤 대화를 확인합니다. |

<p class="takeaway">표현이 다른 질문에서 근거를 자주 놓친다면, 같은 질문으로 벡터 검색의 효과를 비교합니다.</p>

---

# 문서는 쓰임에 따라, 세션은 경로에 따라 분류합니다

<p class="subtitle">사람이 문서의 성격을 정합니다. 수집기는 작업 폴더와 등록한 프로젝트 경로를 대조합니다.</p>

<div class="diagram-frame">
  <img src="../diagrams/svg/03-classification.svg" alt="허브의 안내·방법·결정 분류와 세션의 프로젝트 배정 기준" />
</div>

<p class="takeaway">경로가 겹치면 가장 긴 경로를 고릅니다. 일치하는 경로가 없으면 미분류로 남깁니다.</p>

---

# 매일 자동으로 실행하는 일

<p class="subtitle">스케줄러는 검증해서 따로 배포한 실행 사본을 사용합니다. 개발 중인 코드가 바로 실행되지는 않습니다.</p>

<div class="diagram-frame">
  <img src="../diagrams/svg/04-daily-operations.svg" alt="수집과 점검 후 정상일 때만 백업하고, 열람 파일 갱신과 예외 알림을 처리하는 순서" />
</div>

<p class="takeaway">같은 날 이미 수집에 성공했다면 수집을 건너뛰고 상태 점검은 계속합니다.</p>

---

# 과거의 경험은 언제 운영 규칙이 될까?

<p class="subtitle">큐레이터를 호출하면 근거를 모아 변경을 제안합니다. 검증에 통과한 항목은 사람이 검토합니다.</p>

<div class="diagram-frame">
  <img src="../diagrams/svg/05-curator-loop.svg" alt="수정과 검증을 거쳐 사람이 승인한 제안만 반영하고 판정을 장부에 기록한다." />
</div>

<p class="takeaway">예를 들어 규칙을 삭제하려면, 서로 다른 두 세션 이상에서 실제 피해를 뒷받침해야 합니다.</p>

---

# 결정의 배경이 빠졌다면 대화를 찾아봅니다

<p class="subtitle">허브의 안내를 따라 원본을 먼저 읽고, 당시 판단의 이유가 빠져 있을 때 세션을 검색합니다.</p>

<div class="diagram-frame">
  <img src="../diagrams/svg/06-read-paths.svg" alt="프로젝트 원본을 먼저 확인하고 배경이 부족하면 세션을 찾아 현재 원본과 대조한다." />
</div>

<p class="takeaway">지난달 대화에서 승인한 예외를 이번 달 보고서에 그대로 적용할 수는 없습니다.</p>

---

# 다음 작업을 시작할 때 확인할 네 가지

<p class="subtitle">도구가 바뀌어도 아래 질문에 답할 수 있도록 기록합니다.</p>

1. **저장**　원본은 어디에 있고, 수집 과정에서 빠진 내용은 무엇인가?
2. **분류**　어느 프로젝트의 기록이며, 다시 쓸 수 있는 방법인가?
3. **관리**　어떤 검사를 거쳤고, 누가 어디까지 승인했는가?
4. **조회**　과거 결정을 현재 기준과 다시 대조했는가?

<p class="takeaway">한 프로젝트에서 먼저 시작해 보세요. 기준 문서의 위치와 최근 결정 한 건을 연결하면 됩니다.</p>
