---
title: "오늘의 AI 트렌드 (2026.12.12) - 0.94M 체스 모델부터 8GB 아이폰 35B까지, 추론을 어디서 돌릴지의 분기"
date: 2026-12-12
category: "AI 트렌드"
tistory: https://dongseodong.tistory.com/127
tags: ["AI트렌드", "깃허브트렌드", "온디바이스AI", "searchless체스", "TensorFold", "Qwen4", "GemBridge", "MCP서버", "GameAnything", "HKUDS"]
cover: assets/2026-12-12-github-ai-trends-on-device-inference-december-2026.png
---
# 오늘의 AI 트렌드 (2026.12.12) - 0.94M 체스 모델부터 8GB 아이폰 35B까지, 추론을 어디서 돌릴지의 분기

> 📈 **AI 트렌드** · 2026-12-12 · 📝 [티스토리에서 보기](https://dongseodong.tistory.com/127)

![대표 이미지](assets/2026-12-12-github-ai-trends-on-device-inference-december-2026.png)

12월 둘째 주에 올라온 AI 저장소들을 모아 보니, 기능이 아니라 **"모델을 어디서 돌리는가"** 로 갈라졌습니다. 한쪽은 모델을 극단적으로 작게 깎아 노트북과 휴대폰 안에 넣고, 다른 한쪽은 모델은 클라우드에 두고 내 폴더만 연결합니다. 이 글에서는 2026년 12월 12일 깃허브 API로 스타 수를 직접 확인한 저장소 다섯 개를 그 축에 세워 두고, 각 저장소가 공개한 수치와 설치 방법까지 정리했습니다.

TL;DR · 한눈에 보기

1 **d3xvn/pawn** (364★)은 0.94M 파라미터 트랜스포머로 **탐색 없이** 체스를 둡니다. 저장소는 딥마인드 퍼즐 1만 문제에서 74.6%를 기록했다고 밝혔고, 가중치 파일은 약 2MB입니다.

2 **ThinkOffApp/tensorfold-iphone** (309★)은 46.9GB짜리 Qwen4-35B-A3B를 8GB 램 아이폰에서 오프라인으로 돌립니다. 활성 전문가만 플래시에서 스트리밍해 피크 메모리를 약 4.3GiB로 묶었다고 합니다.

3 **mingzi206-gh/GemBridge** (409★)는 반대 방향입니다. 추론은 클라우드에 맡기고, 내 저장소만 Remote MCP(OAuth 2.1)로 연결합니다.

4 **HKUDS/Game-Anything** (6,336★)은 이번 주 최다 스타 저장소입니다. 배우고 싶은 주제를 말하면 코딩 에이전트가 브라우저 게임을 만들어 주고, 같은 게임을 강화학습 환경으로도 씁니다.

5 숫자는 모두 각 저장소가 스스로 공개한 값입니다. 제3자 재현 결과는 아직 없으므로, 그대로 성능 보증으로 읽을 수는 없습니다.

목차

[01. 이번 주 저장소를 가른 하나의 축](#s1)

[02. 0.94M 파라미터로 탐색 없이 체스를 두는 모델](#s2)

[03. 8GB 아이폰에서 35B 모델을 오프라인으로](#s3)

[04. 반대 방향: 모델은 클라우드, 폴더는 내 컴퓨터](#s4)

[05. 이번 주 최다 스타: 게임으로 배우는 Game-Anything](#s5)

[06. 브라우저 안에서 끝나는 캐릭터 렌더링](#s6)

[정리 · 지금 해볼 것](#s-sum)

[자주 묻는 질문](#s-faq)

## 01 이번 주 저장소를 가른 하나의 축

이번 주 새로 올라온 저장소들의 공통 질문은 **추론을 어디서 수행하느냐** 입니다. 같은 "AI 도구"인데, 모델을 기기 안으로 가져오는 쪽과 모델은 남의 서버에 두고 내 데이터만 연결하는 쪽으로 설계가 완전히 갈립니다.

| 저장소 | 스타(12/12) | 만든 날 | 라이선스 | 추론 위치 |
|----|----|----|----|----|
| [HKUDS/Game-Anything](https://github.com/HKUDS/Game-Anything) | 6,336★ | 12월 6일 | MIT | 클라우드 코딩 에이전트 |
| [Misakago/langcore-live2d-studio](https://github.com/Misakago/langcore-live2d-studio) | 2,776★ | 12월 9일 | MIT(배지 기준) | 브라우저 안 |
| [mingzi206-gh/GemBridge](https://github.com/mingzi206-gh/GemBridge) | 409★ | 12월 6일 | MIT | 클라우드 모델 + 로컬 파일 |
| [d3xvn/pawn](https://github.com/d3xvn/pawn) | 364★ | 12월 6일 | MIT | 노트북(맥 MLX) |
| [ThinkOffApp/tensorfold-iphone](https://github.com/ThinkOffApp/tensorfold-iphone) | 309★ | 12월 8일 | 앱 AGPL-3.0 / 엔진 Apache-2.0 | 아이폰 단독 |

스타 수는 2026년 12월 12일 깃허브 검색 API로 확인한 값이고, 생성일은 각 저장소의 created_at 기준입니다. 라이선스는 저장소가 표기한 값을 그대로 적었습니다.

💡 왜 중요할까

지난 12월 9일 AI 트렌드 글에서는 "코드를 AI에게 어디까지 맡기나"를 다뤘습니다. 그때는 작업의 **범위** 가 쟁점이었는데, 이번 주 저장소들은 그 작업을 **어느 기기에서** 돌릴지로 쟁점이 옮겨갔습니다. 파라미터를 1M 아래로 깎는 시도와, 46.9GB 모델을 휴대폰에 밀어 넣는 시도가 같은 주에 함께 올라온 것이 그 신호입니다.

## 02 0.94M 파라미터로 탐색 없이 체스를 두는 모델

**d3xvn/pawn** 은 0.94M 파라미터 인코더 전용 트랜스포머로, 트리 탐색 없이 한 번의 순전파로 다음 수를 고릅니다. 저장소는 딥마인드 퍼즐 1만 문제에서 74.6%를 기록했다고 밝혔습니다.

구조는 64칸을 각각 토큰 하나로 보는 방식입니다. 8개 프리노름 블록, 폭 96, 헤드 4개, QK-norm, SwiGLU MLP을 쓰고, Chessformer에서 가져온 Geometric Attention Bias(GAB)로 16개 64×64 어텐션 바이어스 템플릿을 층끼리 공유합니다. 출력은 출발칸과 도착칸을 겹쳐 만든 4096개 로짓이며, 불법 수는 추론 시점에 마스킹합니다.

| 항목 | 저장소가 공개한 값 |
|----|----|
| 파라미터 | 0.94M (가중치 파일 약 2MB) |
| 딥마인드 퍼즐 1만 문제 | 74.6% (정답 수순 전체 일치 기준) |
| 스톡피시 최선수 일치율 | 53.9% |
| 학습 데이터 | Lichess 평가 DB 앞쪽 1.8억 포지션(CC0), 퍼즐 세트 포지션은 전부 제외 |
| 학습 환경 | 맥북 프로 M4 Pro 48GB, MLX, 초당 약 5,000 포지션, 약 10시간 |
| 라이선스 | MIT |

난이도별 정답률도 같이 공개했습니다. 레이팅이 올라갈수록 급격히 떨어지는 모양이 그대로 보입니다.

퍼즐 레이팅 400~799 **98.1%**

800~1199 **94.1%**

1200~1599 **84.5%**

1600~1999 **64.6%**

2000~2399 **37.0%**

2400~2799 **12.7%**

저장소 README가 공개한 난이도별 정답률입니다. 같은 모델, 같은 퍼즐 세트 기준입니다.

비교 대상으로는 딥마인드의 탐색 없는 체스 모델(9M 파라미터, 같은 퍼즐 세트 85.5%)을 들었습니다. 2.5M 파라미터 Chessformer GAB은 61.5%인데, 이쪽은 퍼즐 세트가 다르므로 직접 비교는 어렵다고 저장소가 직접 적어 두었습니다.

딥마인드 searchless (9M)

85.5%

pawn (0.94M)

74.6%

📌 알아둘 점

저장소가 스스로 밝힌 한계도 분명합니다. 스톡피시 상대 일로 수치(약 2109)는 **부풀려진 값** 이라고 적혀 있습니다. 모델이 지고 있는 국면에서 3수 반복으로 무승부가 많이 나오기 때문입니다. 또 현재 포지션만 보기 때문에 반복수와 50수 규칙을 스스로 인식하지 못하고, 폰 승격은 항상 퀸으로 고정됩니다. 문서화된 실행 환경도 애플 실리콘 맥(MLX)으로 한정됩니다.

▶ 퍼즐 정답률을 직접 재현해 보는 명령 (README 기준)

```
# 애플 실리콘 맥 + uv 필요
uv run demo.py   # http://localhost:8000 에서 바로 대국

curl -L -o data/puzzles.csv https://storage.googleapis.com/searchless_chess/data/puzzles.csv
uv run python -c "from pawn.engine import Engine, puzzle_accuracy; from pawn.model import load; print(puzzle_accuracy(Engine(load('weights/pawn-1m'))))"
```

[출처 · d3xvn/pawn ↗](https://github.com/d3xvn/pawn) [출처 · Grandmaster-Level Chess Without Search (arXiv 2402.04494) ↗](https://arxiv.org/abs/2402.04494)

## 03 8GB 아이폰에서 35B 모델을 오프라인으로

**ThinkOffApp/tensorfold-iphone** 은 46.9GB(43.7GiB) 크기의 Qwen4-35B-A3B NVFP4 모델을 아이폰 안에서 서버 없이 돌리는 음성·텍스트 대화 앱입니다. 핵심은 모델 전체를 램에 올리지 않고 **그 순간 라우팅된 전문가만 플래시에서 스트리밍** 한다는 점입니다.

모델은 40개 층에 층마다 전문가 256개를 둔 MoE 구조입니다. 앱은 전문가 캐시를 1536MB로 묶고, 공유되는 큰 행렬은 8비트로 두는 방식으로 피크 메모리를 약 4.3GiB로 유지한다고 설명합니다. 음성 인식은 애플의 기기 내 SFSpeechRecognizer를 네트워크 없이 쓰고, 답변은 생성이 끝나기 전부터 AVSpeechSynthesizer로 읽어 줍니다.

| 측정 항목              | 저장소가 공개한 값 (아이폰 16 프로 맥스, 12월 8일) |
|------------------------|----------------------------------------------------|
| 짧은 답변 속도         | 초당 5.9~6.0 토큰 (약 110토큰 답변)                |
| 긴 음성 대화           | 초당 4.2~5.8 토큰                                  |
| 프롬프트 처리(163토큰) | 초당 11.9 토큰 (13.7초)                            |
| 첫 토큰까지            | 3.0~4.1초                                          |
| 모델 로딩              | 13초                                               |
| 피크 메모리            | 약 4.3GiB (전문가 캐시 1536MB)                     |

📌 알아둘 점

이 저장소는 스스로를 **프리뷰 릴리스** 로 못 박아 두었습니다. 측정은 아이폰 16 프로 맥스 한 대에서만 했고 "다른 아이폰은 아직 시도하지 않았다"고 적혀 있습니다. 표의 수치는 공개된 커밋 조합이 아니라 작업 중이던 빌드에서 나온 값이며, 앱 내 모델 다운로드는 아이폰에서 끝까지 돌려 본 적이 없다고도 밝혔습니다. 8비트 저장 방식의 품질 검증도 아직 없습니다.

💡 왜 중요할까

47GB 모델을 8GB 기기에서 돌리는 접근이 왜 의미가 있는지는 요구 조건에서 드러납니다. 필요한 것은 더 큰 램이 아니라 **약 47GB의 빈 저장 공간** 과 전문가 캐시를 키울 수 있는 메모리 상한 권한(com.apple.developer.kernel.increased-memory-limit)입니다. 모델 크기를 램이 아니라 저장 공간 문제로 바꿔 놓은 셈입니다. 다만 이 권한은 유료 애플 개발자 계정이 필요하다고 저장소가 적어 두었습니다.

▶ 빌드 흐름 (README가 제시한 명령, 맥 + Xcode 필요)

```
ZIG=/path/to/zig-0.17.0/zig
LIB=$("$ZIG" env | sed -n 's/.*\.lib_dir = "\(.*\)".*/\1/p')
tools/ios/zig_lib_ios.sh "$LIB" /tmp/zig-lib-ios
"$ZIG" build qwen4-app-lib -Dios-zig-lib=/tmp/zig-lib-ios

brew install xcodegen
QWEN_REPO=/path/to/TensorFold BUNDLE_ID=your.bundle.id scripts/build_ios.sh OUT_DIR [PROFILE]
swift test
```

앱 코드는 AGPL-3.0, 엔진(libtfqwen4.a)은 Apache-2.0으로 나뉘어 있고, 이름과 로고는 라이선스 대상이 아니라고 명시했습니다. 즉 포크해서 배포하려면 이름과 아이콘을 바꿔야 합니다.

[출처 · ThinkOffApp/tensorfold-iphone ↗](https://github.com/ThinkOffApp/tensorfold-iphone)

## 04 반대 방향: 모델은 클라우드, 폴더는 내 컴퓨터

**mingzi206-gh/GemBridge** 는 앞의 두 저장소와 정반대 선택을 합니다. 모델은 클라우드에 그대로 두고, 내 컴퓨터의 저장소만 HTTPS로 연결해 클라우드 AI가 파일을 직접 고치게 합니다. 의존성은 파이썬 3.11 이상에 starlette와 uvicorn 두 개뿐입니다.

연결 방식은 Remote MCP입니다. 엔드포인트는 /mcp 하나이고, 프로토콜 버전 2025-11-25의 Streamable HTTP를 씁니다. 인증은 OAuth 2.1(PKCE S256, 동적 클라이언트 등록)과 Bearer 토큰 두 가지이며, 웹 클라이언트에는 2분간 한 번만 쓰는 페어링 코드를 발급해 마스터 토큰이 브라우저 입력창에 들어가지 않게 합니다. 자체 도메인은 필요하지 않고, Tailscale Funnel이나 cloudflared 터널을 씁니다.

| 권한 프로필  | 도구 수 | 허용 범위                                           |
|--------------|---------|-----------------------------------------------------|
| power (기본) | 22개    | 전체 편집, 셸 실행, 개발 서버 상주, 보호된 git push |
| standard     | 20개    | 허용 목록에 있는 실행기만, 임의 셸 없음             |
| readonly     | 13개    | 읽기와 검색만                                       |

파일을 고치기 전에 스냅샷을 남겨 diff와 롤백을 지원하고, .env ·.ssh ·개인 키·OS 핵심 디렉터리는 접근 차단 목록에 넣었다고 설명합니다. 로컬 stdio MCP 서버들을 같은 엔드포인트 뒤에 모아 주는 허브 기능도 있습니다.

🔐 보안 전제

보안에 관해서는 저장소 자신이 선을 그어 두었습니다. 토큰은 **선택한 프로필 범위의 개발자 셸 접근과 같다** 고 보라고 적혀 있고, 가드레일은 신뢰하는 세션에서의 사고를 막는 장치이며 다중 사용자용 격리 환경이 아니라고 명시합니다. 신뢰할 수 없는 저장소나 토큰 보유자를 상대할 때는 컨테이너나 전용 저권한 계정에서 돌리라고 권합니다. 터널로 내 폴더를 외부에 노출하는 구조이므로, 이 전제를 그대로 받아들일 수 있는지가 도입 판단의 핵심입니다.

▶ 설치와 실행 (README 기준)

```
# 설치 없이 바로 실행
uvx gembridge up --workspace /path/to/your/code

# 계속 쓸 경우
pip install gembridge
gembridge up --workspace /path/to/your/code --standard   # 셸 없는 20개 도구
gembridge up --workspace /path/to/your/code --read-only  # 읽기 전용 13개 도구

gembridge doctor
```

[출처 · mingzi206-gh/GemBridge ↗](https://github.com/mingzi206-gh/GemBridge)

## 05 이번 주 최다 스타: 게임으로 배우는 Game-Anything

이번 주 스타가 가장 많이 붙은 저장소는 홍콩대 데이터과학 연구실(HKUDS)의 **Game-Anything** 입니다. 12월 6일 공개 후 12월 12일 기준 6,336★, 포크 590개입니다. 배우고 싶은 주제를 한 문장으로 말하면, 코딩 에이전트가 그 개념을 규칙으로 담은 브라우저 게임을 만들어 주는 구조입니다.

README는 흐름을 Learn → Build → Play → Reflect → Improve로 설명합니다. 하네스는 스킬 문서, ga CLI, 키트(스타일·장르·엔진 템플릿), 에이전트 API, 공유 카탈로그 GameHub의 다섯 층으로 나뉩니다. 초기 릴리스에는 10개 분야에 걸친 게임 16편이 들어 있고, 그중 12편이 과학·공학·의학 쪽입니다.

눈에 띄는 쪽은 같은 게임이 **강화학습 환경** 으로도 열린다는 점입니다. 각 게임이 관측·행동·난이도·시드 분할을 선언하고, reset 과 step 을 그대로 학습 API로 씁니다. README의 예시에서는 표 기반 Q-러닝 에이전트가 연습 게임 3판 뒤에는 처음 보는 64단계를 0% 통과했는데, 1536판 뒤에는 89%를 통과했다고 합니다. 무작위 플레이는 3%에 머물렀습니다.

무작위 플레이 **3%**

연습 3판 후 **0%**

연습 1536판 후 **89%**

README의 학습 예시 게임 기준이며, 각 지점을 5회 학습한 결과입니다. 16편 정식 게임이 아닌 예시 게임의 수치입니다.

HKUDS는 같은 이름 규칙의 저장소를 이미 여러 개 운영하고 있습니다. CLI-Anything이 72,835★, RAG-Anything이 25,631★입니다(12월 12일 기준). 이번 Game-Anything은 그 계보의 세 번째 저장소에 해당합니다.

📌 알아둘 점

로드맵에 적힌 공백도 큽니다. 컴퓨팅 분야 게임은 Big-O Warehouse 한 편뿐이고, 역사·지리·문학·철학·수학은 "아직 다루지 않았다"고 명시되어 있습니다. 카탈로그에 올리려면 영어와 중국어 간체 두 언어와 검증 주장이 모두 필요합니다. 실행 조건은 Node.js 20.10 이상이며, 에이전트 API에는 파이썬 3.10 이상이 필요합니다.

▶ 직접 돌려 보는 순서 (README 기준)

```
git clone https://github.com/HKUDS/Game-Anything.git game-anything
cd game-anything
npm install
node harness/cli/ga.mjs --help

# 코딩 에이전트 작업 공간에 설치 (--codex, --cursor, --gemini 등으로 바꿔 사용)
workspace=$(mktemp -d)
bash scripts/install.sh "$workspace" --claude
cd "$workspace"
npx --no-install playwright install chromium
npx --no-install ga serve first-game
```

[출처 · HKUDS/Game-Anything ↗](https://github.com/HKUDS/Game-Anything)

## 06 브라우저 안에서 끝나는 캐릭터 렌더링

**Misakago/langcore-live2d-studio** 는 2,776★로 이번 주 두 번째로 많은 스타가 붙은 저장소입니다. 캐릭터 시트 한 장을 47개 레이어로 나눠 2.5D로 움직이는 스튜디오인데, 폐쇄형 Cubism SDK에 의존하지 않고 자체 WebGL2 엔진으로 렌더링한다고 설명합니다.

구성은 4×4 큐빅 베지어 FFD, 1D 베지어 경로 변형, 몸통에서 목과 머리로 내려가는 순운동학, WebGL2 하드웨어 스텐실 마스킹입니다. 물리는 앞머리·측면머리·아호게·고양이 귀·주름 스커트·리본 등을 묶은 10개 연결 스프링 진자 체인으로 처리합니다. 얼굴 추적은 번들된 MediaPipe Face Landmarker와 ARKit 52 블렌드셰이프를 쓰고, 웹캠 화면을 숨기고 랜드마크만 표시하는 프라이버시 모드를 둡니다. 저장소는 추적이 전부 로컬에서 돈다고 밝혔습니다.

UI는 한국어를 포함한 5개 언어를 지원하고, 빌드 결과물은 외부 CDN 의존성이 없는 정적 번들이라고 적혀 있습니다. 즉 모델 추론이 아니라 **표현 계층** 을 브라우저 안에서 끝내는 쪽의 사례입니다.

📌 알아둘 점

라이선스는 README 배지의 MIT 표기가 전부이고, 번들된 캐릭터 아트와 리그 자산의 권리 관계에 대한 설명은 README에 없습니다. 캐릭터는 LangCore Tech의 마스코트에서 영감을 받았다고만 적혀 있어, 자산을 그대로 재사용하려면 라이선스 파일과 원저작자 권리를 직접 확인해야 합니다.

▶ 로컬 실행 (README 기준)

```
npm install
npm run dev

npm run build
```

[출처 · Misakago/langcore-live2d-studio ↗](https://github.com/Misakago/langcore-live2d-studio)

## 정리

**한 축으로 정리하면:** 이번 주 저장소들은 추론을 기기 안으로 당기는 쪽(pawn, tensorfold-iphone)과 모델은 클라우드에 두고 데이터만 연결하는 쪽(GemBridge, Game-Anything)으로 갈렸습니다.

**작게 깎는 쪽의 성과:** 0.94M 파라미터 모델이 탐색 없이 딥마인드 퍼즐 74.6%를 기록했다는 보고가 나왔고, 학습은 맥북 한 대에서 약 10시간이었습니다.

**크게 두고 옮기는 쪽의 성과:** 46.9GB MoE 모델을 전문가 스트리밍으로 8GB 아이폰에서 초당 약 5~6토큰으로 돌렸다는 측정이 공개됐습니다.

**공통 주의점:** 다섯 저장소 모두 생성 후 1주일 이내이고, 모든 수치는 저장소가 스스로 측정한 값입니다. 프리뷰 표기와 한계 문단을 먼저 읽는 편이 안전합니다.

✦ 지금 해볼 것

☐ 작은 모델 실험이 궁금하다면 pawn의 uv run demo.py 로 브라우저 대국부터 띄워 보기

☐ 휴대폰 추론을 보려면 tensorfold-iphone의 프리뷰 한계 문단(측정 기기 1대, 다운로드 미검증)을 먼저 확인하기

☐ GemBridge를 쓸 생각이라면 처음부터 --read-only 프로필로 시작하고, 토큰을 개발자 셸 권한과 동일하게 취급하기

☐ Game-Anything은 Node.js 20.10 이상 환경에서 ga serve 까지만 먼저 돌려 보기

☐ 라이선스가 앱과 엔진으로 갈린 저장소(tensorfold: AGPL-3.0 + Apache-2.0)는 배포 전에 조건을 따로 확인하기

## 자주 묻는 질문

### Q. 0.94M 파라미터 모델이 탐색 없이 74.6%를 기록했다는 것은 사람 기준으로 어느 정도인가요?

저장소는 퍼즐 레이팅으로 환산하면 대략 1880~1960 수준이라고 밝혔습니다. 다만 같은 저장소가 스톡피시 상대 일로 약 2109는 부풀려진 값이라고 명시했습니다. 모델이 지고 있는 국면에서 3수 반복 무승부가 많이 나오기 때문입니다. 난이도별로는 400~799 구간 98.1%, 2400~2799 구간 12.7%로 차이가 큽니다.

### Q. 46.9GB 모델을 8GB 램 아이폰에서 돌린다는 것이 어떻게 가능한가요?

모델 전체를 램에 올리지 않고, 40개 층에 층마다 256개씩 있는 전문가 중 그 순간 선택된 것만 플래시에서 읽어 오는 방식입니다. 전문가 캐시를 1536MB로 제한해 피크 메모리를 약 4.3GiB로 유지했다고 저장소가 밝혔습니다. 대신 약 47GB의 빈 저장 공간과 메모리 상한 권한이 필요하며, 측정은 아이폰 16 프로 맥스 한 대에서만 이뤄졌습니다.

### Q. 클라우드 AI에 내 폴더를 연결하는 방식은 안전한가요?

GemBridge 저장소 자신이 토큰을 선택한 프로필 범위의 개발자 셸 접근과 동일하게 보라고 적어 두었습니다. 가드레일은 신뢰하는 세션에서의 사고를 막는 장치이며 다중 사용자 격리 환경이 아니라고도 명시합니다. 권한은 power 22개, standard 20개, readonly 13개 세 단계이므로, 처음에는 readonly로 시작하고 신뢰할 수 없는 저장소는 컨테이너에서 다루라는 것이 저장소의 권고입니다.

------------------------------------------------------------------------

**참고 링크**

[d3xvn/pawn 저장소](https://github.com/d3xvn/pawn)\
[ThinkOffApp/tensorfold-iphone 저장소](https://github.com/ThinkOffApp/tensorfold-iphone)\
[mingzi206-gh/GemBridge 저장소](https://github.com/mingzi206-gh/GemBridge)\
[HKUDS/Game-Anything 저장소](https://github.com/HKUDS/Game-Anything)\
[Misakago/langcore-live2d-studio 저장소](https://github.com/Misakago/langcore-live2d-studio)\
[Grandmaster-Level Chess Without Search (arXiv 2402.04494)](https://arxiv.org/abs/2402.04494)

---

`#AI트렌드` `#깃허브트렌드` `#온디바이스AI` `#searchless체스` `#TensorFold` `#Qwen4` `#GemBridge` `#MCP서버` `#GameAnything` `#HKUDS`
