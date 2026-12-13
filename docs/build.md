# 교육 자료 빌드와 검증

[프로젝트 소개](../README.md) · [음원 출처와 이용 조건](credits.md)

## 사이트와 슬라이드

Node.js 20 이상과 npm을 사용합니다. 먼저 저장소 루트에서 의존성을 설치합니다.

```sh
npm ci
npm run build:ci
```

`output/pages/index.html`을 열면 본편과 보충 사례, 해설 문서, HTML 슬라이드, 단계별 보기를 이용할 수 있습니다. 웹 해설에서 영상 시각을 누르면 해당 장의 시작 위치가 열리고, 슬라이드 번호를 누르면 해당 장의 첫 슬라이드가 열립니다. PDF를 제외한 정적 사이트로, 서버를 실행할 필요가 없습니다. 이 명령은 사이트를 게시하지 않습니다. [Pages 워크플로](../.github/workflows/pages.yml)는 수동 실행용이며 `output/pages`만 배포 대상으로 사용합니다.

PDF를 포함한 로컬 배포본이 필요하면 다음 명령을 실행합니다.

```sh
npm run build
```

결과는 `dist/index.html`과 `dist/slides.pdf`에 있습니다. PDF 변환에는 Marp에서 실행할 수 있는 브라우저가 필요합니다. macOS에서는 로컬 보호 실행 파일 `~/.local/bin/codex-chart-edge`를 사용합니다. 이 파일이 없는 환경에서는 `npm run build:ci`로 HTML 자료를 볼 수 있습니다. PDF 변환은 로컬 그림 파일 접근을 허용하므로 신뢰하는 원고에만 사용합니다.

두 빌드 모두 [Mermaid 원본](../diagrams/src)을 [Pele](https://pele.run/)로 렌더링합니다. 해설 문서는 흐름도 여섯 개를 모두 사용하고 강의에서는 수집과 조회 경로 두 개를 크게 보여 줍니다. 단계별 보기는 SVG의 노드와 연결선을 강조합니다. 그림을 수정할 때는 생성된 SVG 대신 Mermaid 파일을 편집하고, 노드 ID가 바뀌면 해당 장면의 강조 대상도 갱신합니다.

[본편의 정지 그림](../diagrams/art)은 저장소에 포함돼 있어 일반 빌드에서는 다시 만들 필요가 없습니다. 본편 그림을 수정하면 Playwright가 설치된 환경에서 `python3 -B scripts/export-guide-art.py`를 실행해 재생 조작부와 자막을 제외한 그림 15개를 갱신합니다. macOS에서는 PDF 변환과 같은 보호 실행 파일이 필요합니다.

## 모션그래픽 본편

[웹 재생본](../motion/knowledge-guide.html)과 [한국어 음성 및 배경음악](../motion/knowledge-guide.m4a)을 같은 폴더에 내려받고 HTML을 열면 6분 33초 분량의 본편을 오프라인으로 볼 수 있습니다. 음성 파일을 열 수 없으면 안내 문구와 함께 자막을 표시하고 기기에서 합성한 대체 음악을 재생합니다. 한 파일로 옮기려면 아래에서 만드는 `dist/knowledge-guide.html`을 사용하세요.

Playwright와 FFmpeg·ffprobe를 준비하고 저장소 루트에서 `python3 -B scripts/render-knowledge-guide.py`를 실행하면 단일 HTML과 강의용 `dist/knowledge-guide.mp4`를 생성합니다. [렌더링 스크립트](../scripts/render-knowledge-guide.py)는 WebCodecs의 H.264 인코딩을 사용합니다. macOS에서는 기존 보호 실행 파일을 사용합니다. MP4에는 16개 장의 시작 위치와 제목이 들어 있습니다. 사이트 빌드에는 장별 이동을 지원하는 `guide.html`이 포함됩니다. MP4는 로컬 강의용으로만 만듭니다.

### 대본과 음성 갱신

[원곡 FLAC](../motion/music/exploration-theme.flac)은 배포 ZIP에 들어 있는 2분 14.4초 음원입니다. 본편에서는 원곡을 반복하고 해설보다 낮은 음량으로 맞춘 뒤 시작과 끝에 페이드를 넣었습니다. 아래 명령의 `--mix` 단계에서 음성 없이 같은 길이로 편집한 `dist/knowledge-guide-music.m4a`도 생성합니다. 이미 `output/guide/speech.wav`가 있고 해설을 바꾸지 않았다면 두 번째 명령만 실행해도 됩니다.

대본은 HTML의 `chapters`에서 편집합니다. 대본이나 발음, 쉼을 바꾼 뒤에는 아래 순서로 다시 만드세요. [음성 합성 스크립트](../scripts/voice-guide.py)가 Supertonic 3의 F5 음성을 로컬에서 합성하고 해설 길이에 맞춰 HTML의 `durations`를 갱신합니다. 두 번째 명령은 음악을 섞어 음성 파일과 두 재생본을 만듭니다. 장별 해설 구간 수를 바꾸면 해당 장면의 애니메이션도 함께 조정해야 합니다.

```sh
uv run --no-project --python 3.11 --with supertonic==1.3.1 python -B scripts/voice-guide.py
python3 -B scripts/render-knowledge-guide.py --mix
```

[발음 사전](../motion/pronunciation-ko.json)과 [쉼 설정](../scripts/guide_voice.py)은 음성 합성에만 적용됩니다. 대본을 바꾸면 자막과 발음, 장면 전환 시점을 함께 확인하세요.

## 보충 사례 영상

「왜 28일이었을까?」는 가상의 월간 보고서를 예로 들어 대화 수집, 프로젝트 분류, 원본 조회와 규칙 승인을 아홉 장면으로 보여 줍니다. 위 빌드를 마친 뒤 `dist/motion.html` 또는 `output/pages/motion.html`을 브라우저에서 열고 재생을 누르세요. 음성과 그림이 한 파일에 들어 있어 오프라인에서도 볼 수 있습니다. 장면 목록 또는 대본의 시간 버튼으로 이동하고, 자막과 음소거를 각각 켜고 끌 수 있습니다. 브라우저가 AAC를 재생할 수 있어야 합니다.

[장면 연출](../motion/film.js)은 GSAP과 Canvas를 사용하고, [웹 플레이어](../motion/player.html)는 음성의 재생 위치에 맞춰 그림과 자막을 표시합니다. 한글 글꼴은 기기에 설치된 Pretendard 또는 시스템 글꼴을 사용합니다. 강의 화면에서 글꼴을 고정하려면 아래 MP4를 사용하세요.

```sh
npm run render:motion
```

로컬 빌드 후 Python 3, Playwright, FFmpeg와 ffprobe가 설치된 환경에서 실행합니다. macOS에서는 앞서 설명한 보호 실행 파일을 사용합니다. 결과는 `dist/knowledge-system.mp4`입니다. 1920×1080, 초당 30프레임의 H.264 영상에 한국어 음성과 화면 자막이 들어갑니다. MP4는 Git과 Pages 배포 대상에서 제외합니다.

[대본](../motion/script.json)을 바꾸면 [음성](../motion/voice.m4a)과 [프레임별 타이밍](../motion/timing.json)을 함께 갱신해야 합니다. 다음 명령은 모델을 내려받고 [Supertonic 3](https://huggingface.co/Supertone/supertonic-3)의 기본 음성 F2로 한국어 내레이션을 로컬에서 합성합니다. 일반 웹 빌드와 MP4 출력에서는 기존 음성을 사용하므로 다시 합성할 필요가 없습니다.

```sh
uv run --no-project --python 3.11 --with supertonic==1.3.1 python scripts/voice.py
npm run build
npm run build:ci
npm run render:motion
npm run verify:render
```

합성 후에는 날짜와 용어의 발음, 문장별 자막과 동작이 맞는지 확인합니다. 장면이나 문장 수를 바꾸면 연출 코드에서 해당 장면이 참조하는 타이밍도 확인합니다.

## 화면 검사

두 빌드를 마친 뒤 Python 3과 Playwright가 설치된 환경에서 실행합니다. macOS에서는 PDF와 같은 보호 실행 파일을 사용합니다. 다른 운영체제에서는 Playwright용 Chromium이 필요합니다.

```sh
npm run verify:render
```

데스크톱에서는 로컬 파일을, 모바일 화면 크기에서는 Pages의 프로젝트 하위 경로를 모의로 열어 확인합니다. 이미지 누락, 깨진 링크, 콘솔 오류, 장면 전환과 키보드 조작, 자동 재생, 동작 줄이기 설정 등을 검사합니다. 모션그래픽은 음성 재생, 장면 이동, 자막, 음소거, 종료와 다시 재생까지 확인합니다. 검토용 화면은 `output/playwright/`에 저장합니다.

## 공개 전 확인

`npm run check:privacy`는 소스와 빌드 결과의 텍스트 파일에서 개인 경로와 비밀값 패턴을 찾습니다. 로컬 전용 `.privacy-deny.local.txt`에 공개하면 안 되는 문구를 한 줄씩 추가할 수 있습니다. 이 파일을 Git에 넣지 않습니다. 검사 결과가 0건이어도 PDF, 그림, 커밋 범위와 공개 권한은 별도로 확인합니다.
