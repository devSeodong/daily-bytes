---
title: "오늘의 AI 트렌드 (2026.12.05) - 사흘 만에 별 8천 개, MCP 서버를 기본으로 달고 나오는 저장소들"
date: 2026-12-05
category: "AI 트렌드"
tistory: https://dongseodong.tistory.com/106
tags: ["AI트렌드", "깃허브트렌드", "MCP서버", "forma", "Rust", "ClaudeCode", "screenbench", "오픈소스", "에이전트도구", "디자인시스템"]
cover: assets/2026-12-05-github-trending-mcp-first-repos-forma-screenbench.png
---
# 오늘의 AI 트렌드 (2026.12.05) - 사흘 만에 별 8천 개, MCP 서버를 기본으로 달고 나오는 저장소들

> 📈 **AI 트렌드** · 2026-12-05 · 📝 [티스토리에서 보기](https://dongseodong.tistory.com/106)

![대표 이미지](assets/2026-12-05-github-trending-mcp-first-repos-forma-screenbench.png)

이번 주 깃허브에서 빠르게 오른 AI 저장소들을 보니 공통점이 하나 있었습니다. 소개 문구에 MCP 서버가 함께 적혀 있다는 점입니다. 사람이 쓰는 CLI를 만들고 나중에 연동을 붙이는 순서가 아니라, 처음부터 에이전트가 호출할 도구 목록을 같이 내놓는 형태입니다. 별 수는 2026년 12월 5일 깃허브 API로 확인한 값이고, 설치 방법과 수치는 각 저장소 문서에서 가져왔습니다.

TL;DR · 한눈에 보기

1 **forma** (wrong-nebula/forma)가 12월 2일 생성 후 **별 8,412개** 를 모았습니다. "헤드리스 블렌더를 순수 러스트로 다시 쓴 1.2MB"라고 소개하고 MCP 도구 4개를 제공합니다.

2 **screenbench** (xintu1314/screenbench)는 **별 239개** 이고 MCP 도구 **18개** 로 다화면 UI 작업을 돕습니다. 로컬 4310 포트에 캔버스를 띄우는 구조입니다.

3 **dictator-win** (sarvarbekabdupattoyev/dictator-win)은 **별 754개** 로, 윈도우에서 음성을 받아 어느 앱에나 입력해 주는 에이전트입니다. Whisper를 설치해 씁니다.

4 세 곳 모두 설치 안내에 **MCP 등록 방법** 이 들어 있습니다. 클로드 코드·커서·코덱스용 설정이 각각 다른 형식으로 적혀 있습니다.

5 forma는 메타데이터와 문서의 **라이선스 표기가 다릅니다** . API는 GPL-3.0, README는 MIT로 적고 있습니다.

6 forma가 내세운 성능 수치는 모두 **저장소 자체 벤치마크** 입니다. 커밋은 3개이고, 안정성이나 미구현 범위에 대한 설명은 문서에 없습니다.

목차

[1. 이번 주 공통점: MCP 서버를 기본으로 달고 나옵니다](#s1)

[2. forma · 사흘 만에 별 8천 개](#s2)

[3. screenbench · 다화면 UI를 위한 MCP 도구 18개](#s3)

[4. dictator-win · 윈도우에서 말한 대로 입력하는 에이전트](#s4)

[5. 별 수를 읽을 때 같이 봐야 하는 값](#s5)

[6. 직접 해보기: MCP 등록 방식 세 가지](#s6)

[정리 · 지금 해볼 것](#s-sum)

[자주 묻는 질문](#s-faq)

## 01 이번 주 공통점: MCP 서버를 기본으로 달고 나옵니다

**이번에 고른 세 저장소는 분야가 전혀 다른데, 설치 문서의 구성이 비슷합니다.** CLI 사용법과 MCP 등록 방법이 나란히 적혀 있습니다.

| 저장소 | 분야 | 별 수 | 생성일 | MCP |
|----|----|----|----|----|
| wrong-nebula/forma | 3D 모델링 엔진 | 8,412 | 2026-12-02 | 도구 4개 (eval · inspect · tx · export) |
| xintu1314/screenbench | UI 디자인 작업대 | 239 | 2026-11-30 | 도구 18개 |
| sarvarbekabdupattoyev/dictator-win | 윈도우 음성 입력 | 754 | 2026-12-03 | dictator mcp 명령 제공 |

별 수와 생성일은 2026년 12월 5일 깃허브 API로 확인한 값입니다. forma는 포크 678개, screenbench는 38개, dictator-win은 5개입니다.

💡 왜 중요할까

에이전트가 쓸 도구를 처음부터 함께 내놓으면, 사용자가 명령어를 외우지 않아도 도구 목록과 입력 형식을 모델이 읽어 갑니다. forma 문서가 "MCP 도구 스키마 예산 789토큰"처럼 **토큰 수까지 적어 둔 것** 이 그 연장선입니다. 설명서를 사람이 아니라 모델이 읽는다는 전제가 문서 구성에 드러납니다.

## 02 forma · 사흘 만에 별 8천 개

**헤드리스 블렌더의 모델링 작업 흐름을 순수 러스트로 다시 쓴 프로젝트입니다.** 저장소 소개는 "1.2MB 순수 러스트 재작성"이라고 적고 있습니다.

문서가 교체 대상으로 지목한 것은 "953MB 데스크톱 스택과 다루기 까다로운 bpy 스크립팅"입니다. 대신 Forma-Pipe라는 선언형 파이프 언어로 형상을 적습니다. 내보내기 형식으로는 glb, step, 3mf, stl, obj, svg, png를 적어 두었고, blend는 별도 블렌더 브리지를 통한다고 되어 있습니다.

### 문서가 밝힌 수치

| 항목 | stock headless Blender 5.3 (bpy) | forma |
|----|----|----|
| 콜드 스타트 평가 + GLB 내보내기 | 1,306.8 ms | 16.9 ms |
| 설치 용량 | 953 MB | 1.2 MB |
| 최대 메모리(RSS) | 223 MB | 2.16 MB |
| 통과율 (12개 모델 · 10개 랩) | 79.1% | 95.5% ~ 100% |

📌 수치를 읽을 때

위 수치는 전부 저장소가 직접 측정해 문서에 올린 값입니다. 제3자 검증 결과가 아닙니다. 문서는 trimesh와 scipy로 검증했다고 적고 상세 로그 문서를 링크해 두었습니다. 또한 저장소의 커밋은 3개이고, 알파·베타 같은 성숙도 표기나 미구현 기능 목록, 지원 운영체제, 러스트 최소 버전은 문서에 적혀 있지 않습니다.

📌 라이선스가 엇갈립니다

라이선스 표기가 두 곳에서 다릅니다. 깃허브 API로 조회한 라이선스는 **GPL-3.0** 이고, README의 License 항목은 **MIT** 로 적혀 있습니다. 사내 도입을 검토한다면 이 차이가 먼저 정리되어야 합니다. 저장소의 LICENSE 파일을 직접 확인하시는 편이 좋습니다.

### 설치와 실행

▶ forma 설치 두 가지

```
# 1) 설치 없이 npm으로 바로 실행 (WASM)
npx -y forma-3d eval --strict --out flange.glb --render flange.png --draw flange.svg script.forma

# 2) 네이티브 바이너리 빌드
git clone https://github.com/wrong-nebula/forma.git
cd forma
cargo build --release
./target/release/forma eval --strict --out flange.glb --render flange.png --draw flange.svg script.forma

# 에이전트용 명령들
forma spec                                       # 언어 참조 (문서 기준 약 355토큰)
forma render --out preview.png script.forma      # 4방향 프리뷰 PNG
forma draw --out blueprint.svg script.forma      # 치수 들어간 도면 SVG
```

▶ MCP 서버 등록

```
{
  "mcpServers": {
    "forma": {
      "command": "npx",
      "args": ["-y", "forma-3d-mcp"]
    }
  }
}
```

[출처 · wrong-nebula/forma ↗](https://github.com/wrong-nebula/forma)

## 03 screenbench · 다화면 UI를 위한 MCP 도구 18개

**에이전트에게 화면을 여러 개 만들게 할 때 뒤로 갈수록 디자인이 흐트러지는 문제를 다룹니다.** 문서가 든 예가 구체적입니다.

문서는 첫 화면은 그럴듯하지만 세 번째 화면에 가면 "모서리 둥글기, 색, 타이포그래피 위계, 탭바가 무너진다"고 적고 있습니다. 해결 방식으로는 정리된 디자인 시스템과 여러 화면을 함께 보는 아이폰 캔버스를 MCP 도구 18개로 노출합니다. 로컬 4310 포트에 캔버스를 띄우고, 캔버스에서 C를 눌러 주석을 달면 에이전트가 get_feedback으로 읽어 가는 흐름입니다. 같은 와이파이의 아이폰에서 QR로 미리 보는 기능도 있습니다.

| 도구 묶음 | 도구 |
|----|----|
| 디자인 컨텍스트 | get_design_context, list_styles, set_style, open_studio |
| 다화면 캔버스 | list_screens, read_screen, write_screen, delete_screen, screenshot_screen, open_workbench |
| 프로젝트 | list_projects, create_project, switch_project, sync_cloud_project |
| 주석·시스템 | get_feedback, resolve_feedback, update_project_rules, list_components, save_component |

▶ screenbench 설치와 설정

```
npm i -g screenbench

# 에이전트 자동 감지 후 설정 (클로드 코드 · 커서 · 코덱스 · 윈드서프 · 안티그래비티)
screenbench setup --dir ./design

# 특정 에이전트만 지정
screenbench setup claude --dir ./design
screenbench setup codex  --dir ./design

# 캔버스 띄우기
screenbench serve --dir ./design
# http://localhost:4310/#project
```

📌 무료 범위와 클라우드 동기화

무료 범위와 유료 범위가 나뉘어 있습니다. 문서는 무료 단계를 "Free / Open Source"로 적고 라이선스는 MIT로 밝히고 있으며, Pro는 screenbench.dev에서 1회 구매하고 `screenbench activate <PRO-KEY>`로 활성화한다고 되어 있습니다. 클라우드 프로젝트 동기화 기능과 `sync_cloud_project` 도구가 있는데, 어떤 데이터가 언제 전송되는지는 문서에 적혀 있지 않습니다. 사내 디자인 자료를 올릴 계획이라면 이 부분을 먼저 확인해야 합니다.

[출처 · xintu1314/screenbench ↗](https://github.com/xintu1314/screenbench)

## 04 dictator-win · 윈도우에서 말한 대로 입력하는 에이전트

**맥용 Dictator를 윈도우로 옮긴 프로젝트입니다.** 음성을 받아 어느 앱에나 텍스트로 입력하고, 텔레그램과 윈도우 조작까지 다룹니다.

문서는 PC에서 Hermes Agent를 돌리며, 사용자가 준 권한 범위에서 텔레그램을 읽고 쓰고 윈도우를 조작하고 음성 받아쓰기를 입력한다고 적고 있습니다. 요구 사항은 윈도우 10 1809 이상 또는 윈도우 11, 64비트입니다. 설치 파일은 약 4MB이고 나머지는 직접 내려받아 5~20분이 걸린다고 되어 있습니다.

| 항목 | 문서에 적힌 내용 |
|----|----|
| 음성 인식 | Whisper. NVIDIA GPU가 있으면 large-v3-turbo, 없으면 small을 설치 |
| 모델 제공자 | ChatGPT 플랜(코덱스 로그인), Claude, OpenAI, OpenRouter, Grok, Ollama, LM Studio 등. ChatGPT 외에는 API 키를 입력해야 합니다 |
| API 키 보관 | DPAPI로 암호화해 저장 |
| 모델 요청 경로 | 두 모드 모두 Dictator 프록시를 통과. 시작할 때마다 새 토큰 발급 |
| 도커 모드 | 모델 키가 컨테이너에 들어가지 않음. --network none으로 오프라인 사용 가능 |
| 네이티브 모드 | 터미널·파일·앱과 UI 자동화까지 가능. 에이전트가 사용자와 같은 계정으로 실행 |
| 주입 방어 | 낯선 사람의 메시지를 읽은 세션이 위험한 작업을 하려 하면 먼저 확인을 요청 |

📌 문서에 적힌 주의점과 적히지 않은 부분

문서가 직접 밝힌 주의점이 하나 있습니다. 설치 파일이 아직 코드 서명되지 않아 윈도우가 "Windows protected your PC"를 띄울 수 있고, 서명은 신청을 기다리는 상태라고 적혀 있습니다. 또한 받아쓰기 음성이 로컬에서 처리되는지 외부로 전송되는지는 문서에 명시되어 있지 않습니다. Whisper 모델을 허깅페이스에서 내려받는다는 설명만 있습니다. 텔레그램 쪽은 Telethon으로 사용자 계정에서 동작하고, api_id와 api_hash, 전화번호와 인증 코드는 사용자가 직접 입력합니다.

▶ MCP 등록과 상태 확인

```
# 클로드 코드에 등록
claude mcp add dictator -- dictator mcp

# 설치 점검
dictator doctor

# 에이전트 하네스 상태
agent-harness status
agent-harness ask local-1 "hello"
```

[출처 · sarvarbekabdupattoyev/dictator-win ↗](https://github.com/sarvarbekabdupattoyev/dictator-win)

## 05 별 수를 읽을 때 같이 봐야 하는 값

**별 수만 보면 forma가 압도적이지만, 생성일과 커밋 수를 같이 보면 성격이 다릅니다.** 세 저장소의 다른 지표를 나란히 두었습니다.

wrong-nebula/forma **8,412**

sarvarbekabdupattoyev/dictator-win **754**

xintu1314/screenbench **239**

2026년 12월 5일 깃허브 API 기준 별 수입니다. 막대 길이는 최대값 대비 비율입니다.

| 지표                | forma                  | screenbench | dictator-win |
|---------------------|------------------------|-------------|--------------|
| 생성일              | 2026-12-02             | 2026-11-30  | 2026-12-03   |
| 별 / 포크           | 8,412 / 678            | 239 / 38    | 754 / 5      |
| 주 언어             | Rust                   | HTML        | Python       |
| 라이선스 (API 기준) | GPL-3.0 (README는 MIT) | MIT         | Apache-2.0   |
| 열린 이슈           | 101                    | 0           | 0            |
| 최근 푸시           | 2026-12-04             | 2026-12-05  | 2026-12-04   |

forma는 사흘 만에 포크가 678개 생겼고 열린 이슈가 101개입니다. 많이 받아 간 만큼 보고도 빠르게 쌓이고 있다는 뜻입니다. 반대로 screenbench와 dictator-win은 열린 이슈가 0개입니다. 이 숫자만으로는 문제가 없다는 뜻인지, 아직 사용자가 적다는 뜻인지 구분되지 않습니다. 별 수가 급하게 오른 저장소를 평가할 때 저희가 함께 보는 값은 생성일, 포크 수, 열린 이슈, 그리고 커밋 수입니다.

## 06 직접 해보기: MCP 등록 방식 세 가지

**세 저장소가 각각 다른 방식으로 MCP 등록을 안내합니다.** 쓰는 도구에 맞는 형식을 골라 쓰시면 됩니다.

STEP 1

JSON 설정 파일에 mcpServers 항목 추가 (forma · screenbench 방식)

STEP 2

코덱스는 ~/.codex/config.toml 에 \[mcp_servers.\<이름\>\] 블록 추가

STEP 3

클로드 코드는 claude mcp add \<이름\> -- \<명령\> 한 줄로 등록 (dictator 방식)

▶ 코덱스 설정 예시 (screenbench 문서 기준)

```
[mcp_servers.screenbench]
command = "screenbench"
args = ["mcp", "--dir", "./design"]
```

등록 후에는 에이전트에게 도구를 먼저 읽게 하는 편이 결과가 안정적입니다. screenbench 문서가 제시한 예시 지시가 그런 형태입니다. 먼저 `get_design_context`를 호출해 디자인 토큰과 참조 화면을 읽고, 그다음 화면을 만들고, 끝나면 `open_workbench`를 호출하라는 순서입니다.

📌 붙여 볼 때의 순서

새로 올라온 저장소를 바로 작업 환경에 붙일 때는 범위를 좁히는 편이 안전합니다. forma는 `npx -y` 실행과 네이티브 빌드 두 가지가 있으니 먼저 임시 디렉터리에서 출력 파일만 만들어 보고, dictator-win처럼 터미널과 파일 접근까지 가져가는 도구는 문서가 제공하는 도커 모드부터 확인해 보는 순서가 좋습니다.

## 정리

**forma(wrong-nebula/forma):** 12월 2일 생성, 별 8,412개. 헤드리스 블렌더 작업 흐름을 러스트로 재작성, MCP 도구 4개. 성능 수치는 저장소 자체 벤치마크이고 라이선스 표기가 API와 README에서 다름

**screenbench(xintu1314/screenbench):** 별 239개. 다화면 UI 일관성을 다루는 MCP 도구 18개와 로컬 4310 캔버스. 무료 단계는 MIT, Pro는 1회 구매

**dictator-win:** 별 754개. 윈도우 음성 입력 에이전트, Whisper 설치, 프록시를 통한 모델 요청과 권한 규칙. 설치 파일은 아직 코드 서명 전

세 저장소의 공통점은 MCP 등록 방법이 설치 문서에 함께 들어 있다는 점

✦ 지금 해볼 것

☐ forma는 임시 디렉터리에서 npx로 한 번 실행해 glb와 png 출력만 먼저 확인해 보기

☐ screenbench는 ./design 디렉터리를 따로 만들어 setup과 serve까지만 돌려 보기

☐ 별 수가 급히 오른 저장소는 생성일·포크·열린 이슈·커밋 수를 같이 확인하기

## 자주 묻는 질문

### Q. forma가 블렌더를 대체할 수 있나요?

저장소 문서는 헤드리스 블렌더의 모델링·불리언·스튜디오 프리뷰 작업 흐름을 다시 구현했다고 적고 있고, 비교 대상으로 "Blender 5.3.0 (bpy)"를 들고 있습니다. 그보다 넓은 의미의 대체 여부는 문서에 적혀 있지 않습니다. 커밋이 3개이고 미구현 범위나 성숙도 표기도 없으므로, 2026년 12월 5일 기준으로는 검토 단계로 보는 편이 맞습니다.

### Q. 별 8천 개면 믿고 써도 되나요?

별 수는 관심의 크기이고 검증의 결과가 아닙니다. forma는 2026년 12월 2일에 생성되어 사흘 만에 별 8,412개를 모았는데, 같은 기간에 열린 이슈가 101개입니다. 성능 수치도 제3자 검증이 아니라 저장소가 직접 측정해 올린 값입니다. 라이선스 표기가 API(GPL-3.0)와 README(MIT)에서 다른 점도 확인이 필요합니다.

### Q. MCP 서버를 등록하면 어떤 점을 주의해야 하나요?

등록한 도구가 가진 권한 범위를 먼저 보셔야 합니다. 예를 들어 dictator-win 문서는 네이티브 모드에서 터미널·파일·앱과 UI 자동화까지 가능하고 에이전트가 사용자와 같은 계정으로 실행된다고 적고 있습니다. 같은 문서는 도커 모드에서는 모델 키가 컨테이너에 들어가지 않고 --network none으로 오프라인 사용이 가능하다고 설명합니다. 접근 범위가 좁은 모드부터 시험해 보시는 편이 좋습니다.

------------------------------------------------------------------------

**참고 링크**

[출처 · wrong-nebula/forma ↗](https://github.com/wrong-nebula/forma) [출처 · xintu1314/screenbench ↗](https://github.com/xintu1314/screenbench) [출처 · sarvarbekabdupattoyev/dictator-win ↗](https://github.com/sarvarbekabdupattoyev/dictator-win)

---

`#AI트렌드` `#깃허브트렌드` `#MCP서버` `#forma` `#Rust` `#ClaudeCode` `#screenbench` `#오픈소스` `#에이전트도구` `#디자인시스템`
