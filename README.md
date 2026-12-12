# Foodie Knowledge System

여러 AI 도구로 작업할 때 **지금 적용할 기준**은 어디에서 확인하고, **당시 결정의 배경**은 어떻게 찾을까요? 이 저장소는 개인 지식 베이스의 저장·분류·관리·조회 원리를 설명합니다. 설치할 수 있는 수집기나 개인 대화 기록은 포함하지 않습니다.

![도구에서 읽은 기록은 로컬에 저장하고, 사람이 승인한 변경만 허브나 전역 지침에 반영하는 흐름](diagrams/svg/01-system-layers.svg)

## 자료를 읽는 순서

1. [아키텍처 해설](docs/architecture.md)에서 프로젝트 원본, Git으로 관리하는 허브, 로컬 기록을 구분하는 이유를 살펴봅니다.
2. [흐름도 여섯 개](diagrams/svg)에서 수집과 저장, 분류, 일일 운영, 승인 절차와 조회 경로를 확인합니다.
3. [Marp 슬라이드 원고](slides/deck.md)는 강의용 10장으로 구성했습니다. 보고서의 집계 기준을 다른 AI 도구에서 다시 확인하는 예시로 시작합니다.
4. [단계별 보기 원본](site/interactive.html)은 빌드할 때 SVG가 삽입됩니다. 빌드 결과의 `interactive.html`에서 대화 수집 5장면과 큐레이터 검토 6장면을 재생할 수 있습니다.

## 빌드와 검증

Node.js 20 이상과 npm을 사용합니다. 먼저 저장소 루트에서 의존성을 설치합니다.

```sh
npm ci
npm run build:ci
```

`output/pages/index.html`을 열면 문서, HTML 슬라이드, 단계별 보기를 이용할 수 있습니다. PDF를 제외한 정적 사이트로, 서버를 실행할 필요가 없습니다. 이 명령은 사이트를 게시하지 않습니다. [Pages 워크플로](.github/workflows/pages.yml)는 수동 실행용이며 `output/pages`만 배포 대상으로 사용합니다.

PDF를 포함한 로컬 배포본이 필요하면 다음 명령을 실행합니다.

```sh
npm run build
```

결과는 `dist/index.html`과 `dist/slides.pdf`에 있습니다. PDF 변환에는 Marp에서 실행할 수 있는 브라우저가 필요합니다. macOS에서는 로컬 보호 실행 파일 `~/.local/bin/codex-chart-edge`를 사용합니다. 이 파일이 없는 환경에서는 `npm run build:ci`로 HTML 자료를 볼 수 있습니다. PDF 변환은 로컬 그림 파일 접근을 허용하므로 신뢰하는 원고에만 사용합니다.

두 빌드 모두 [Mermaid 원본](diagrams/src)을 [Pele](https://pele.run/)로 렌더링합니다. 문서와 슬라이드는 같은 SVG를 사용하며, 단계별 보기는 SVG의 노드와 연결선을 강조합니다. 그림을 수정할 때는 생성된 SVG 대신 Mermaid 파일을 편집하고, 노드 ID가 바뀌면 해당 장면의 강조 대상도 갱신합니다.

### 화면 검사

두 빌드를 마친 뒤 Python 3과 Playwright가 설치된 환경에서 실행합니다. macOS에서는 PDF와 같은 보호 실행 파일을 사용합니다. 다른 운영체제에서는 Playwright용 Chromium이 필요합니다.

```sh
npm run verify:render
```

데스크톱에서는 로컬 파일을, 모바일 화면 크기에서는 Pages의 프로젝트 하위 경로를 모의로 열어 확인합니다. 이미지 누락, 깨진 링크, 콘솔 오류, 장면 전환과 키보드 조작, 자동 재생, 동작 줄이기 설정 등을 검사합니다. 검토용 화면은 `output/playwright/`에 저장합니다.

### 공개 전 확인

`npm run check:privacy`는 소스와 빌드 결과의 텍스트 파일에서 개인 경로와 비밀값 패턴을 찾습니다. 로컬 전용 `.privacy-deny.local.txt`에 공개하면 안 되는 문구를 한 줄씩 추가할 수 있습니다. 이 파일을 Git에 넣지 않습니다. 검사 결과가 0건이어도 PDF, 그림, 커밋 범위와 공개 권한은 별도로 확인합니다.
