# AI와 함께 일하는 사람을 위한 개인 지식 베이스

**지식의 축적부터 검색, 검증, 재사용까지**

[전체 자료](https://foodie-repository.github.io/foodie-knowledge-system/) · [모션그래픽 본편](https://foodie-repository.github.io/foodie-knowledge-system/guide.html) · [아키텍처 해설](https://foodie-repository.github.io/foodie-knowledge-system/architecture.html) · [단계별 보기](https://foodie-repository.github.io/foodie-knowledge-system/interactive.html) · [강의 슬라이드](https://foodie-repository.github.io/foodie-knowledge-system/slides.html)

## 지난달에 찾은 답은 어디에 있을까요?

한 AI 도구에서 데이터를 분석하고, 다른 도구에서 코드를 고치고, 또 다른 도구에서 보고서를 씁니다. 한 달 뒤 같은 문제가 생겼습니다. 해결 방법을 찾았던 대화가 어느 도구에 남아 있을까요?

대화를 찾아도 두 가지 질문이 남습니다. **그때 왜 그렇게 결정했을까요? 지금도 같은 방법을 써도 될까요?** 당시에는 한 번만 허용한 예외였거나 그사이 프로젝트의 기준이 바뀌었을 수 있습니다.

Foodie Knowledge System은 여러 AI 도구에 흩어진 경험을 다음 작업에 활용하기 위해 직접 설계하고 구축한 개인 지식 베이스입니다. 프로젝트의 기준 문서와 대화 기록을 연결해 현재의 기준과 과거의 판단 근거를 함께 확인합니다.

## 전체 구조와 세 가지 설계 원칙

![지식 허브를 통해 프로젝트 원본을 찾고, AI 대화를 로컬에 저장한 뒤 검토와 승인을 거쳐 지침에 반영하는 전체 구조](diagrams/art/overview.png)

1. **현재 기준은 원본에서 확인합니다.** 지식 허브에는 프로젝트별 기준 문서를 찾는 경로를 남깁니다. AI 도구를 바꿔도 같은 문서를 참조합니다.
2. **결정한 이유는 당시 기록에서 찾습니다.** 대화를 프로젝트별로 분류하고 변경 이력을 로컬에 보관합니다. 검색 결과의 앞뒤 문장을 읽어 그때의 조건을 확인합니다.
3. **경험을 규칙으로 만들기 전에 사람이 검토합니다.** AI가 반복되는 문제와 근거를 모아 변경을 제안합니다. 사람이 적용 범위를 판단하고 승인한 내용만 지침에 반영합니다.

## 모션그래픽으로 이해하기

[![18초 미리보기. 여러 도구에 흩어진 기록을 모아 사람이 규칙 변경을 검토하는 과정입니다. 누르면 한국어 해설 본편이 열립니다.](https://raw.githubusercontent.com/foodie-repository/foodie-repository/5202d921b3cdc826874226bc503fcdc84300c8b4/assets/knowledge-preview.gif)](https://foodie-repository.github.io/foodie-knowledge-system/guide.html)

[한국어 해설 본편 보기 · 6분 33초](https://foodie-repository.github.io/foodie-knowledge-system/guide.html) · [전체 구조부터 보기 · 1분 9초](https://foodie-repository.github.io/foodie-knowledge-system/guide.html#chapter-04) · [검색 원리부터 보기 · 3분](https://foodie-repository.github.io/foodie-knowledge-system/guide.html#chapter-09)

## 더 자세히 살펴보기

| 궁금한 점 | 자료 |
| --- | --- |
| 대화를 어떻게 저장하고 한국어로 검색할까요? | [6부 16장으로 읽는 아키텍처 해설](https://foodie-repository.github.io/foodie-knowledge-system/architecture.html) · [Markdown 원문](docs/architecture.md) |
| 수집한 기록이 어떤 검토를 거쳐 지침에 반영될까요? | [수집과 승인 과정을 한 단계씩 보기](https://foodie-repository.github.io/foodie-knowledge-system/interactive.html) · [흐름도 6개](diagrams/svg) |
| 다른 사람에게 이 구조를 어떻게 설명할까요? | [강의 슬라이드 18장](https://foodie-repository.github.io/foodie-knowledge-system/slides.html) · [Marp 원고](slides/deck.md) |
| 과거의 예외와 현재의 기준을 어떻게 구분할까요? | [월간 보고서 사례 영상 「왜 28일이었을까?」](https://foodie-repository.github.io/foodie-knowledge-system/motion.html) |

## 공개 자료의 범위

이 저장소에는 설계를 설명하는 교육 자료와 제작 코드를 담았습니다. 화면에 등장하는 대화와 작업 경로는 가상의 예시입니다. 개인 대화 기록, 운영 데이터베이스, 실제 수집기는 포함하지 않습니다.

[빌드와 검증 방법](docs/build.md) · [음원 출처와 이용 조건](docs/credits.md)
