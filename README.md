# AI와 함께 일하는 사람을 위한 개인 지식 베이스

**지식의 축적부터 검색, 검증, 재사용까지**

[웹사이트 열기](https://foodie-repository.github.io/foodie-knowledge-system/) · [모션그래픽 본편](https://foodie-repository.github.io/foodie-knowledge-system/guide.html) · [아키텍처 해설](https://foodie-repository.github.io/foodie-knowledge-system/architecture.html) · [강의 슬라이드](https://foodie-repository.github.io/foodie-knowledge-system/slides.html) · [단계별 보기](https://foodie-repository.github.io/foodie-knowledge-system/interactive.html)

지난달 대화에는 보고서 마감이 월요일이라고 적혀 있습니다. 지금 기준 문서에는 금요일이라고 쓰여 있습니다. 이번 달에는 언제 제출해야 할까요?

![여러 도구로 한 프로젝트를 진행할 때 생기는 작업 기록](diagrams/art/scattered.png)

Foodie Knowledge System은 현재 기준을 확인할 프로젝트 원본과 과거의 이유를 설명할 대화 기록을 연결합니다. 반복된 경험을 다른 프로젝트에서도 쓸 수 있는지 검토하고, 사람이 승인한 변경만 규칙에 반영합니다. 이 저장소는 그 설계를 설명하는 교육 자료입니다. 설치용 수집기나 개인 대화 기록은 포함하지 않습니다.

## 자료를 읽는 순서

1. [2.5D 모션그래픽 본편](#25d-모션그래픽-본편)에서 기록이 흩어지는 문제부터 다른 도구로 작업을 이어 가는 과정까지 6분 33초 동안 살펴봅니다.
2. [아키텍처 해설](docs/architecture.md)은 본편을 6부 16장으로 나눠 설명합니다. 각 장에 영상 시각과 슬라이드 번호를 표시했습니다. 기술 부록에서는 저장소를 선택한 이유와 이벤트의 식별·복구 방식을 다룹니다.
3. [강의용 Marp 원고](slides/deck.md)는 표지와 도입 질문을 포함한 18장입니다. 본편의 그림을 보며 설계 원칙을 설명하고 마지막에 이번 달 마감일의 근거를 확인합니다.
4. [흐름도 여섯 개](diagrams/svg)로 세부 절차를 확인합니다. 빌드한 사이트의 단계별 보기에서는 대화 수집 5장면과 큐레이터 검토 6장면을 직접 넘겨 볼 수 있습니다.
5. [보충 사례 영상](#보충-사례-영상)에서는 가상의 보고서에 같은 판단 절차를 적용합니다.

## 2.5D 모션그래픽 본편

**AI와 함께 일하는 사람을 위한 개인 지식 베이스**

지식의 축적부터 검색, 검증, 재사용까지

[웹 재생본](motion/knowledge-guide.html)과 [한국어 음성 및 배경음악](motion/knowledge-guide.m4a)을 같은 폴더에 내려받고 HTML을 열면 6분 33초 분량의 본편을 오프라인으로 볼 수 있습니다. 음성 파일을 열 수 없으면 안내 문구와 함께 자막을 표시하고 기기에서 합성한 대체 음악을 재생합니다. 한 파일로 옮기려면 아래에서 만드는 `dist/knowledge-guide.html`을 사용하세요.

전체 구조도에서 파란 점선은 허브를 거쳐 원본 문서를 찾는 경로를, 청록색 화살표는 대화가 저장되고 검토로 이어지는 흐름을 보여 줍니다. 주황색 화살표는 사람이 승인한 변경을 반영하는 경로입니다.

첫 세 장에서는 여러 AI 도구에 흩어진 기록을 다시 찾을 때 생기는 문제를 보여 줍니다. 지난달 대화와 현재 문서에 적힌 마감일이 서로 다르면 어떤 기준을 따라야 할까요?

4장(1분 9초)부터 전체 구조와 대화 수집, 분류, 검색, 검토 및 승인 과정을 설명합니다. 9장(3분)에서는 ‘지식베이스’에서 두 글자씩 추출한 뒤 ‘베이스’로 기록을 찾습니다. 14장(5분 15초)에서는 지난달의 마감 예외가 이번 달에도 적용되는지 확인합니다. 16장(6분 3초)에서는 도구를 바꾸거나 작업을 재개할 때 기존 지식을 어떻게 활용할 수 있는지 정리합니다. 화면 속 대화와 작업 경로, 해시, ID는 가상의 예시입니다.

장 제목이나 전체 해설의 문장을 누르면 원하는 구간으로 이동합니다. 일시 정지 상태에서 첫 화면을 제외한 장면 시작점을 선택하면 완성된 그림을 미리 보여 주고 재생 시 해당 장면의 처음부터 시작합니다. 장마다 ‘더 알아보기’에서 예외와 적용 범위를 확인할 수 있습니다. 좁은 화면에서는 영상 아래에도 자막을 표시합니다.

Playwright와 FFmpeg·ffprobe를 준비하고 저장소 루트에서 `python3 -B scripts/render-knowledge-guide.py`를 실행하면 단일 HTML과 강의용 `dist/knowledge-guide.mp4`를 생성합니다. [렌더링 스크립트](scripts/render-knowledge-guide.py)는 WebCodecs의 H.264 인코딩을 사용합니다. macOS에서는 기존 보호 실행 파일을 사용합니다. MP4에는 16개 장의 시작 위치와 제목이 들어 있습니다. 사이트 빌드에는 장별 이동을 지원하는 `guide.html`이 포함됩니다. MP4는 로컬 강의용으로만 만듭니다.

본편에는 Cleyton Kauffman의 [Exploration Theme](https://opengameart.org/content/exploration-theme)를 사용했습니다. 작곡가는 이 곡을 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)으로 공개했습니다. 출처 표기는 선택 사항이며 상업용 영상이나 강의에도 음원을 편집해 사용할 수 있습니다. 이 조건은 배경음악에만 해당합니다.

[원곡 FLAC](motion/music/exploration-theme.flac)은 배포 ZIP에 들어 있는 2분 14.4초 음원입니다. 본편에서는 원곡을 반복하고 해설보다 낮은 음량으로 맞춘 뒤 시작과 끝에 페이드를 넣었습니다. 아래 명령의 `--mix` 단계에서 음성 없이 같은 길이로 편집한 `dist/knowledge-guide-music.m4a`도 생성합니다. 이미 `output/guide/speech.wav`가 있고 해설을 바꾸지 않았다면 두 번째 명령만 실행해도 됩니다.

대본은 HTML의 `chapters`에서 편집합니다. 대본이나 발음, 쉼을 바꾼 뒤에는 아래 순서로 다시 만드세요. [음성 합성 스크립트](scripts/voice-guide.py)가 Supertonic 3의 F5 음성을 로컬에서 합성하고 해설 길이에 맞춰 HTML의 `durations`를 갱신합니다. 두 번째 명령은 음악을 섞어 음성 파일과 두 재생본을 만듭니다. 장별 해설 구간 수를 바꾸면 해당 장면의 애니메이션도 함께 조정해야 합니다.

```sh
uv run --no-project --python 3.11 --with supertonic==1.3.1 python -B scripts/voice-guide.py
python3 -B scripts/render-knowledge-guide.py --mix
```

[발음 사전](motion/pronunciation-ko.json)은 음성을 합성할 때만 적용합니다. 자막에는 ‘별도’, ‘세션’, ‘백업’을 그대로 표시하고, 해설에서는 각각 ‘별또’, ‘쎄션’, ‘빽업’으로 읽습니다. [쉼 설정](scripts/guide_voice.py)은 세션의 정의를 설명하는 ‘합니다.’ 뒤에 0.18초, 기록을 식별하는 항목을 나열하는 ‘세션 번호’ 뒤에 0.24초를 더합니다. 해당 문장이나 합성 조건을 바꾸면 원음에서 쉼 위치를 다시 확인하세요.

`uv run --no-project --python 3.11 --with supertonic==1.3.1 python -B scripts/compare-pronunciation.py`를 실행하면 본편과 별도로 세 구간의 발음을 비교할 수 있습니다. `dist/voice-samples/all-ABC.mp3`에서는 각 구간마다 발음 사전 적용 전(A), 발음 보정 후(B), B에 짧은 쉼을 더한 음성(C)이 순서대로 나옵니다. 본편은 ‘별도’ 구간에 B를, ‘세션’이 나오는 두 구간에 C를 사용합니다.

제작 과정에서 사용한 [디자인 시안 비교 파일](design/architecture/index.html)도 빌드 없이 브라우저에서 열 수 있습니다. A·B·C를 선택하거나 ‘모두 보기’로 세 정지 화면을 비교하세요.

## 아키텍처 모션그래픽 파일럿

[개인 지식 베이스의 구조](motion/architecture.html)를 내려받아 브라우저에서 열고 화면 아래의 재생 버튼을 누르세요. 18초 동안 전체 구성과 원본 조회 경로를 보여 준 뒤, AI 도구의 대화가 작업 경로에 따라 분류되어 로컬에 쌓이는 과정을 확대합니다. 재생 막대로 원하는 시점으로 이동할 수 있습니다. 배경음악과 효과음은 기기에서 합성하며 한국어 자막을 포함합니다. 음성 해설은 없습니다.

이 HTML은 인터넷 연결이나 사이트 빌드 없이 단독으로 실행됩니다. 아래의 기존 영상과 같은 렌더링 환경에서 `python3 -B scripts/render-architecture.py`를 실행하면 같은 화면과 사운드트랙을 담은 강의용 `dist/architecture-pilot.mp4`가 생성됩니다. 파일럿은 Pages 배포 대상에서 제외했습니다.

### 2.5D와 3D 비교

완성된 `dist/architecture-compare.html`을 브라우저에서 열면 A(2.5D)와 B(Blender 3D)를 같은 시점에서 비교할 수 있습니다. 상단에서 하나를 선택하면 해당 화면만 크게 보이고, 하단에서 장면을 선택하면 재생 위치가 바뀝니다. 모바일에서는 3D 화면으로 시작합니다. 같은 폴더의 `architecture-compare.mp4`를 읽어 오프라인에서 재생합니다. 다른 기기로 옮길 때는 `dist/architecture-compare.zip`을 복사하고 압축을 푼 뒤 HTML을 여세요.

재생본을 다시 만들려면 먼저 위의 파일럿 MP4를 준비합니다. 이 Mac에서는 Blender 5.2의 EEVEE와 FFmpeg, Python 3의 Pillow·NumPy·OpenCV 및 사용자 글꼴 폴더에 설치된 Pretendard Bold와 Medium TTF를 사용했습니다.

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/architecture-studio.py --
python3 -B scripts/compose-studio.py
```

[Blender 장면](scripts/architecture-studio.py)은 `output/studio`에 1번부터 540번까지의 프레임을 저장합니다. 중단된 구간은 첫 명령의 마지막 `--` 뒤에 `--first 1 --last 111`처럼 양 끝 번호를 지정해 다시 만들 수 있습니다. [합성 스크립트](scripts/compose-studio.py)는 파일럿에서 자막과 오디오를 가져와 `dist/architecture-studio.mp4`(1920×1080), `dist/architecture-compare.mp4`(3840×1080)와 [비교 플레이어 원본](motion/compare-studio.html)을 이용한 HTML 및 ZIP을 생성합니다. 렌더링 결과는 로컬에만 저장됩니다.

## 빌드와 검증

Node.js 20 이상과 npm을 사용합니다. 먼저 저장소 루트에서 의존성을 설치합니다.

```sh
npm ci
npm run build:ci
```

`output/pages/index.html`을 열면 본편과 보충 사례, 해설 문서, HTML 슬라이드, 단계별 보기를 이용할 수 있습니다. 웹 해설에서 영상 시각을 누르면 해당 장의 시작 위치가 열리고, 슬라이드 번호를 누르면 해당 장의 첫 슬라이드가 열립니다. PDF를 제외한 정적 사이트로, 서버를 실행할 필요가 없습니다. 이 명령은 사이트를 게시하지 않습니다. [Pages 워크플로](.github/workflows/pages.yml)는 수동 실행용이며 `output/pages`만 배포 대상으로 사용합니다.

PDF를 포함한 로컬 배포본이 필요하면 다음 명령을 실행합니다.

```sh
npm run build
```

결과는 `dist/index.html`과 `dist/slides.pdf`에 있습니다. PDF 변환에는 Marp에서 실행할 수 있는 브라우저가 필요합니다. macOS에서는 로컬 보호 실행 파일 `~/.local/bin/codex-chart-edge`를 사용합니다. 이 파일이 없는 환경에서는 `npm run build:ci`로 HTML 자료를 볼 수 있습니다. PDF 변환은 로컬 그림 파일 접근을 허용하므로 신뢰하는 원고에만 사용합니다.

두 빌드 모두 [Mermaid 원본](diagrams/src)을 [Pele](https://pele.run/)로 렌더링합니다. 해설 문서는 흐름도 여섯 개를 모두 사용하고 강의에서는 수집과 조회 경로 두 개를 크게 보여 줍니다. 단계별 보기는 SVG의 노드와 연결선을 강조합니다. 그림을 수정할 때는 생성된 SVG 대신 Mermaid 파일을 편집하고, 노드 ID가 바뀌면 해당 장면의 강조 대상도 갱신합니다.

[본편의 정지 그림](diagrams/art)은 저장소에 포함돼 있어 일반 빌드에서는 다시 만들 필요가 없습니다. 본편 그림을 수정하면 Playwright가 설치된 환경에서 `python3 -B scripts/export-guide-art.py`를 실행해 재생 조작부와 자막을 제외한 그림 15개를 갱신합니다. macOS에서는 PDF 변환과 같은 보호 실행 파일이 필요합니다.

### 보충 사례 영상

「왜 28일이었을까?」는 가상의 월간 보고서를 예로 들어 대화 수집, 프로젝트 분류, 원본 조회와 규칙 승인을 아홉 장면으로 보여 줍니다. 위 빌드를 마친 뒤 `dist/motion.html` 또는 `output/pages/motion.html`을 브라우저에서 열고 재생을 누르세요. 음성과 그림이 한 파일에 들어 있어 오프라인에서도 볼 수 있습니다. 장면 목록 또는 대본의 시간 버튼으로 이동하고, 자막과 음소거를 각각 켜고 끌 수 있습니다. 브라우저가 AAC를 재생할 수 있어야 합니다.

[장면 연출](motion/film.js)은 GSAP과 Canvas를 사용하고, [웹 플레이어](motion/player.html)는 음성의 재생 위치에 맞춰 그림과 자막을 표시합니다. 한글 글꼴은 기기에 설치된 Pretendard 또는 시스템 글꼴을 사용합니다. 강의 화면에서 글꼴을 고정하려면 아래 MP4를 사용하세요.

```sh
npm run render:motion
```

로컬 빌드 후 Python 3, Playwright, FFmpeg와 ffprobe가 설치된 환경에서 실행합니다. macOS에서는 앞서 설명한 보호 실행 파일을 사용합니다. 결과는 `dist/knowledge-system.mp4`입니다. 1920×1080, 초당 30프레임의 H.264 영상에 한국어 음성과 화면 자막이 들어갑니다. MP4는 Git과 Pages 배포 대상에서 제외합니다.

[대본](motion/script.json)을 바꾸면 [음성](motion/voice.m4a)과 [프레임별 타이밍](motion/timing.json)을 함께 갱신해야 합니다. 다음 명령은 모델을 내려받고 [Supertonic 3](https://huggingface.co/Supertone/supertonic-3)의 기본 음성 F2로 한국어 내레이션을 로컬에서 합성합니다. 일반 웹 빌드와 MP4 출력에서는 기존 음성을 사용하므로 다시 합성할 필요가 없습니다.

```sh
uv run --no-project --python 3.11 --with supertonic==1.3.1 python scripts/voice.py
npm run build
npm run build:ci
npm run render:motion
npm run verify:render
```

합성 후에는 날짜와 용어의 발음, 문장별 자막과 동작이 맞는지 확인합니다. 장면이나 문장 수를 바꾸면 연출 코드에서 해당 장면이 참조하는 타이밍도 확인합니다.

### 화면 검사

두 빌드를 마친 뒤 Python 3과 Playwright가 설치된 환경에서 실행합니다. macOS에서는 PDF와 같은 보호 실행 파일을 사용합니다. 다른 운영체제에서는 Playwright용 Chromium이 필요합니다.

```sh
npm run verify:render
```

데스크톱에서는 로컬 파일을, 모바일 화면 크기에서는 Pages의 프로젝트 하위 경로를 모의로 열어 확인합니다. 이미지 누락, 깨진 링크, 콘솔 오류, 장면 전환과 키보드 조작, 자동 재생, 동작 줄이기 설정 등을 검사합니다. 모션그래픽은 음성 재생, 장면 이동, 자막, 음소거, 종료와 다시 재생까지 확인합니다. 검토용 화면은 `output/playwright/`에 저장합니다.

### 공개 전 확인

`npm run check:privacy`는 소스와 빌드 결과의 텍스트 파일에서 개인 경로와 비밀값 패턴을 찾습니다. 로컬 전용 `.privacy-deny.local.txt`에 공개하면 안 되는 문구를 한 줄씩 추가할 수 있습니다. 이 파일을 Git에 넣지 않습니다. 검사 결과가 0건이어도 PDF, 그림, 커밋 범위와 공개 권한은 별도로 확인합니다.
