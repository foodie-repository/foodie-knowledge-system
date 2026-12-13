---
marp: true
lang: ko
title: AI와 함께 일하는 사람을 위한 개인 지식 베이스
theme: foodie-arch
size: 16:9
paginate: true
footer: Foodie Knowledge System
---

<!-- _class: lead -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div class="meta">FOODIE　·　 KNOWLEDGE SYSTEM</div>

# AI와 함께 일하는 사람을 위한 개인 지식 베이스

지식의 축적부터 검색, 검증, 재사용까지

<div class="diagram-frame"><img src="../diagrams/art/desk.png" alt="여러 도구로 한 프로젝트를 함께 진행하는 모습"></div>

---

<div class="meta">1부　흩어진 기록　　 ·　　 본편 00:00</div>

# 한 프로젝트의 기록이 여러 도구에 흩어집니다

<div class="diagram-frame"><img src="../diagrams/art/scattered.png" alt="분석과 코드, 보고서 작업이 도구마다 따로 남는다."></div>

<div class="point">데이터를 분석하고 코드를 고쳐 보고서를 썼습니다. 한 달 뒤 같은 문제가 생겼습니다.</div>

---

<!-- _class: split -->

<div class="meta">1부　흩어진 기록　　 ·　　 본편 00:00</div>

# 지난달에 찾은 답은 어디에 있을까?

<div class="diagram-frame"><img src="../diagrams/art/find.png" alt="여러 문서에서 근거를 찾는 돋보기"></div>

어느 도구에서 답을 찾았을까?<br><br>**그때 왜 그렇게 결정했을까?**<br><br>**지금도 같은 방법을 써도 될까?**

<div class="point">지난 결정을 다시 쓰려면 그때의 이유와 지금의 조건을 함께 확인해야 합니다.</div>

---

<div class="meta">1부　흩어진 기록　　 ·　　 본편 00:27</div>

# 기록을 다 저장해 두면 충분할까?

<div class="diagram-frame"><img src="../diagrams/art/dates.png" alt="지난달 대화의 월요일과 현재 기준의 금요일"></div>

<div class="point">지난달에만 허용한 예외라면, 월요일까지 기다렸다가 이번 달 마감을 놓칠 수 있습니다.</div>

---

<div class="meta">2부　설계 원칙　　 ·　　 본편 00:42</div>

# 다시 쓰려면 세 가지 질문을 구분합니다

<div class="diagram-frame"><img src="../diagrams/art/roles.png" alt="현재 기준은 원본에서, 과거의 이유는 기록에서 찾고 재사용 여부는 사람이 검토한다."></div>

<div class="point">개인 지식 베이스는 프로젝트 원본과 작업 기록, 검토한 지식을 연결합니다.</div>

---

<div class="meta">3부　전체 구조　　 ·　　 본편 01:09</div>

# 개인 지식 베이스는 어떻게 작동할까?

<div class="diagram-frame"><img src="../diagrams/art/overview.png" alt="원본을 찾아가는 참조 경로와 대화가 저장되는 경로"></div>

<div class="point">파란 점선은 기준 문서를 찾는 경로이고, 청록색 화살표는 대화가 저장되는 경로입니다.</div>

---

<div class="meta">3부　전체 구조　　 ·　　 본편 01:33</div>

# 허브에는 원본을 찾는 방법을 남깁니다

<div class="diagram-frame"><img src="../diagrams/art/original.png" alt="허브의 문서 경로를 로컬 프로젝트 위치에 연결한다."></div>

<div class="point">원본의 지문인 해시가 바뀌면 그 문서를 인용한 설명이 여전히 맞는지 확인합니다.</div>

---

<!-- _class: flow -->

<div class="meta">4부　저장과 검색　　 ·　　 본편 01:54</div>

# 도구마다 다른 대화를 같은 형식으로 모읍니다

<div class="diagram-frame"><img src="../diagrams/svg/02-storage-pipeline.svg" alt="도구별 어댑터가 읽은 기록을 공통 이벤트로 저장하고 색인을 갱신한다."></div>

<div class="paths">
  <p><b>무엇을 저장할까?</b>대화 한 묶음을 세션이라고 합니다. 메시지나 작업 하나는 이벤트로 저장합니다.</p>
  <p><b>어디까지 읽었을까?</b>요약만 남았다면 요약본임을 표시합니다. 읽지 못한 첨부 파일도 따로 표시합니다.</p>
</div>

<div class="point">도구별 어댑터가 원본을 읽고, 각 기록에 출처와 수집 범위를 남깁니다.</div>

---

<div class="meta">4부　저장과 검색　　 ·　　 본편 02:15</div>

# 어떤 프로젝트의 대화인지 어떻게 알까?

<div class="diagram-frame"><img src="../diagrams/art/paths.png" alt="연구와 그 아래 분석이 모두 등록돼 있다면 분석에 배정한다."></div>

<div class="point">작업 경로가 가장 구체적으로 일치하는 프로젝트를 고릅니다. 일치하지 않으면 미분류로 둡니다.</div>

---

<div class="meta">4부　저장과 검색　　 ·　　 본편 02:36</div>

# 같은 기록의 내용이 바뀌면 이전 버전도 남깁니다

<div class="diagram-frame"><img src="../diagrams/art/versions.png" alt="같은 이벤트 E07에 금요일과 월요일 두 버전이 남는다."></div>

<div class="point">출처와 세션 번호, 이벤트 번호로 같은 기록을 찾고 내용의 지문으로 변경 여부를 확인합니다.</div>

---

<div class="meta">4부　저장과 검색　　 ·　　 본편 03:00</div>

# ‘베이스’로 ‘지식베이스’를 찾을 수 있을까?

<div class="diagram-frame"><img src="../diagrams/art/search.png" alt="검색어에서 겹치는 두 글자를 단서로 최신 버전의 색인을 검색하고 본문을 확인한다."></div>

<div class="point">‘베이’와 ‘이스’는 두 글자씩 겹쳐 만든 검색 단서입니다. 본문을 열어 문맥을 확인합니다.</div>

---

<!-- _class: split -->

<div class="meta">4부　저장과 검색　　 ·　　 본편 03:42</div>

# 백업은 언제 만들고 몇 개를 보관할까?

<div class="diagram-frame"><img src="../diagrams/art/week.png" alt="지난 백업에서 7일이 지났는지 확인하는 달력"></div>

**매일**　이미 수집에 성공했다면 건너뜁니다.<br><br>**7일**　지난 백업에서 일주일이 지나고 수집과 점검이 모두 정상이면 백업합니다.<br><br>**4개**　최근 백업 네 개를 보관합니다.

<div class="point">문제가 생기면 대화 내용은 빼고 상태와 수치만 알립니다.</div>

---

<div class="meta">5부　검증과 승인　　 ·　　 본편 04:03</div>

# 어떤 경험을 공통 규칙으로 제안할까?

<div class="diagram-frame"><img src="../diagrams/art/proposal.png" alt="서로 다른 두 세션에서 단위 누락이 발견된다."></div>

<div class="point">큐레이터는 요청을 받으면 반복된 실수를 찾아 근거와 함께 변경을 제안합니다.</div>

---

<div class="meta">5부　검증과 승인　　 ·　　 본편 04:27</div>

# 제안을 바로 적용하면 왜 위험할까?

<div class="diagram-frame"><img src="../diagrams/art/check.png" alt="제안 시점과 현재 문서의 해시가 일치하지 않아 검증을 중단한다."></div>

<div class="point">서로 다른 대화에서 나온 근거인지 확인합니다. 문서가 바뀌었다면 제안을 고쳐 다시 검사합니다.</div>

---

<div class="meta">5부　검증과 승인　　 ·　　 본편 04:51</div>

# 검증을 통과한 제안도 사람이 적용 범위를 정합니다

<div class="diagram-frame"><img src="../diagrams/art/decision.png" alt="승인, 보류, 거절에 따른 반영과 결정 기록"></div>

<div class="point">공통 방법은 출처와 조건을 적어 허브에 남깁니다. 운영 규칙은 승인한 도구에만 반영합니다.</div>

---

<!-- _class: flow -->

<div class="meta">6부　조회와 재사용　　 ·　　 본편 05:15</div>

# 이번 달 마감은 금요일입니다

<div class="diagram-frame"><img src="../diagrams/svg/06-read-paths.svg" alt="현재 기준은 원본에서 확인하고 결정 배경이 빠졌을 때 당시 기록을 조회한다."></div>

<div class="paths">
  <p><b>이번 달 기준은 어디에 있을까?</b>허브가 안내한 프로젝트의 기준 문서를 열어 금요일이 마감일임을 확인했습니다.</p>
  <p><b>지난달에는 왜 월요일이었을까?</b>결정 기록에 이유가 빠져 있어 당시 대화까지 찾아보니 한 번만 허용한 예외였습니다.</p>
</div>

<div class="point">현재 기준은 원본에서 확인합니다. 결정의 배경이 더 필요할 때 당시 대화를 찾아봅니다.</div>

---

<!-- _class: recap -->

<div class="meta">6부　조회와 재사용　　 ·　　 본편 05:39</div>

# 대화가 저장되면 규칙도 바뀔까?

| 질문 | 확인할 근거 | 판단 |
| --- | --- | --- |
| 이번 달 마감은 언제일까? | 프로젝트 기준 문서 | 금요일에 마감합니다. |
| 지난달에는 왜 달랐을까? | 결정 기록과 당시 대화 | 한 번만 연장했습니다. |
| 다음 달에도 연장할 수 있을까? | 적용 조건과 승인 기록 | 사람이 검토하고 승인해야 합니다. |

<div class="point">월요일에 마감했다는 기록이 남아도, 다음 달의 마감 규칙은 그대로입니다.</div>

---

<div class="meta">6부　조회와 재사용　　 ·　　 본편 06:03</div>

# AI 도구는 바뀌어도, 지식은 이어집니다.

<div class="diagram-frame"><img src="../diagrams/art/reuse.png" alt="새 도구에서도 같은 지식 허브에서 프로젝트의 기준을 찾는다."></div>

<div class="point">한 프로젝트에서 시작해 보세요. 기준 문서의 위치와 최근 결정 한 건을 연결하면 됩니다.</div>
