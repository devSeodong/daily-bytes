---
title: "전자정부 표준프레임워크 5.1 업그레이드 가이드 (2026.11.30) - 4.3에서 5.1.0 전환 방법과 유의사항, 3.x 지원 종료"
date: 2026-11-30
category: "개발 이슈"
tistory: https://dongseodong.tistory.com/107
tags: ["전자정부표준프레임워크", "eGovFrame", "표준프레임워크5.1", "업그레이드가이드", "SpringBoot3", "Jakarta", "javax jakarta", "지원종료EOS", "공공SI", "MCP"]
cover: assets/2026-11-30-egovframe-5-1-upgrade.png
---
# 전자정부 표준프레임워크 5.1 업그레이드 가이드 (2026.11.30) - 4.3에서 5.1.0 전환 방법과 유의사항, 3.x 지원 종료

> 🛠️ **개발 이슈** · 2026-11-30 · 📝 [티스토리에서 보기](https://dongseodong.tistory.com/107)

![대표 이미지](assets/2026-11-30-egovframe-5-1-upgrade.png)

2026년 11월 30일 행정안전부와 한국지능정보사회진흥원(NIA)이 **2026 전자정부 표준프레임워크 신규 버전 발표회** 를 열고 **표준프레임워크 v5.1** 을 소개했습니다. 공공 SI 현장에서 가장 많이 쓰이는 Java 기반 프레임워크인 만큼, 이번 글에서는 v5.1에서 무엇이 바뀌었는지와 **4.3.x → 5.1.0 업그레이드 방법, 유의사항** 을 발표 자료, 공식 공지, 업그레이드 가이드를 기준으로 최대한 자세히 정리합니다.

TL;DR · 한눈에 보기

1 전자정부 표준프레임워크 **v5.1** 은 Java 17 · Spring Boot 3.5.16 · Spring Framework 6.2.19-egov.2 기반이며, 현재 베타 2(2026.11.17)가 공개돼 있습니다.

2 새 기능은 **MCP 3종** (적용점검·코드생성·지식검색), Spring AI MCP 기반 RAG 예제, **Spring Modulith** 기반 모듈형 공통컴포넌트입니다.

3 4.3.x → 5.1.0 전환의 핵심은 **javax → jakarta** , 실행환경 **artifactId 변경** , 보안 간소화 설정 **XML → properties** , **@Mapper → @EgovMapper** 입니다.

4 **3.x 이하(3.10.0 포함)는 2026년 12월 31일 지원 종료** 입니다. 4.x는 2029년 6월, 5.x는 2032년 6월까지 지원하며, Spring 7 기반 실행환경은 2027년 6월 출시가 목표입니다.

목차

[1. 전자정부 표준프레임워크 v5.1, 무엇이 바뀌었나](#s1)

[2. 실행환경 오픈소스 버전과 보안 백포팅](#s2)

[3. AI 기능: MCP 3종과 Spring AI RAG 예제](#s3)

[4. 버전별 지원 종료(EOS)와 내 전환 경로](#s4)

[5. 4.3.x → 5.1.0 업그레이드 방법 (단계별)](#s5)

[6. 업그레이드 유의사항과 자주 나는 오류](#s6)

[정리](#s-sum)

[자주 묻는 질문](#s-faq)

[참고 링크](#s-ref)

## 01 전자정부 표준프레임워크 v5.1, 무엇이 바뀌었나

v5.1은 2025년 12월 공개된 5.0의 후속 버전으로, 실행환경 오픈소스 업그레이드·보안 백포팅·AI(MCP) 도구·모듈형 공통컴포넌트가 핵심입니다.

### 발표회와 공개 일정

표준프레임워크센터 공지에 따르면 발표회는 2026년 11월 30일(월) 14:00~16:00 유튜브로 생중계됐고, 주최는 행정안전부, 주관은 한국지능정보사회진흥원입니다. 발표 자료는 12월 2일 포털 자료실에 공개됐습니다. 실행환경 v5.1은 이미 2026년 10월 29일 베타, 11월 17일 베타 2가 배포됐고, 11월 26일에 v5.1 베타 전체 구성 안내가 올라왔습니다.

| 날짜           | 내용                                                                  |
|----------------|-----------------------------------------------------------------------|
| 2025.12        | 표준프레임워크 5.0 공개 (AI·클라우드 기능 강화)                       |
| 2026.10.29     | 실행환경 v5.1.0 베타 · v4.3.1 보안 패치 배포 (Critical·High 중심)     |
| 2026.11.09     | 버전별 서비스 지원 종료(EOS) 및 보안패치 적용 안내                    |
| 2026.11.17     | 실행환경 v5.1.0 베타 2 · v4.3.2 배포, 5.1.0 업그레이드 가이드 공개    |
| 2026.11.26     | 표준프레임워크 v5.1 베타 버전 안내 (개발환경·MCP·공통컴포넌트·모바일) |
| 2026.11.30     | 2026 전자정부 표준프레임워크 신규 버전 발표회                         |
| 2026.12.02     | 발표회 자료 포털 자료실 공개                                          |
| 2027.06 (목표) | Spring 7.x 기반 실행환경 출시 목표 (발표 자료 기준)                   |

### 발표회 프로그램

| 시간        | 세션                                                | 발표자                                       |
|-------------|-----------------------------------------------------|----------------------------------------------|
| 14:00~14:05 | 개회사                                              | 김형철 원장 (한국지능정보사회진흥원)         |
| 14:05~14:15 | 표준프레임워크 컨트리뷰션 시상식                    | 컨트리뷰션 수상자                            |
| 14:15~14:30 | 표준프레임워크 컨트리뷰션 도전기                    | 최완택 (소스코드 우수), 정찬영 (가이드 학생) |
| 14:30~14:55 | **표준프레임워크 신규 버전(v5.1) 소개**             | 윤창원 이사 (표준프레임워크센터)             |
| 15:00~15:15 | 2026년 AI 화두 리뷰 및 표준프레임워크 추진방향 제언 | 양수열 리더 (오픈커뮤니티)                   |
| 15:15~15:30 | AI·Cloud 시대, 표준프레임워크의 확장과 발전방향     | 박준희 리더 (클라우드브로)                   |
| 15:30~15:55 | **표준프레임워크 구 버전 EOS 및 보안패치 안내**     | 신용호 이사 (표준프레임워크센터)             |

### 세션별로 나온 내용

발표 자료는 12월 2일 포털 자료실에 올라왔습니다. 아래는 각 발표 자료에 실린 내용을 세션 순서대로 정리한 것입니다. 수치와 계획은 모두 발표자가 자료에서 밝힌 내용입니다.

#### ① 표준프레임워크 컨트리뷰션 도전기 (최완택 · 정찬영)

소스코드 우수 부문 최완택 참가자는 AI로 코드를 분석하되, 검증되지 않은 AI 결과를 그대로 올리지 않도록 '영향 범위 분석 → 검증 방법 설계 → 실패하는 테스트 작성 → 수정 후 테스트 통과 → 애플리케이션 실행 확인 후 PR'의 5단계 절차를 지켰다고 소개했습니다. 기여 사례로는 이전 버전(4.1.0)에서는 작동하던 업로드 확장자 검증이 5.0.0에서 설정 누락으로 빠져 있던 것을 설정 4줄로 복구한 PR, 터키어 로케일 서버에서 `"PLAINTEXT"`가 `"plaıntext"`로 바뀌는 문제를 고친 실행환경 PR 등을 들었습니다.

가이드 학생 부문 정찬영 참가자는 위키 문서를 개발가이드로 옮기고 v5.0 소스와 대조해 설정 경로를 바로잡는 문서 기여를 했고, egovframe-docs 저장소에서 병합 PR 48건, 커밋 57건을 기록했다고 밝혔습니다.

#### ② 표준프레임워크 신규 버전(v5.1) 소개 (윤창원 이사)

먼저 성과 수치가 나왔습니다. 2026년 10월 말 기준 표준프레임워크는 **공공사업 8,701건** 에 적용됐고, 2026년 공공사업 적용률은 **66.3%** , 누적 다운로드는 159만 건 이상, 교육 이수자는 19,078명, 개발자 컨트리뷰션 반영은 3,176건입니다. 2026년 컨트리뷰션은 79명이 참여해 1,873건이 반영됐습니다.

공공사업 적용

8,701건

2026.10 말 누적

2026 적용률

66.3%

공공사업 기준

누적 다운로드

159만+

2026.10 기준

v5.1의 핵심은 **보안 백포팅** 입니다. Spring Framework 6.2, Boot 3.5, Security 6.5의 오픈소스 무료 지원이 2026년 6월 30일 끝나면서, 센터가 공식 수정 커밋을 직접 이식해 `-egov.N` 버전으로 Maven 저장소에 배포하는 방식입니다. 발표 자료 기준 v5.1.0(beta 2)은 CVE 40건(1차 8건 + 2차 32건), v4.3.2는 CVE 56건(1차 15건 + 2차 41건)을 해소했습니다.

그 밖에 개발환경 Eclipse 4.40(2026-06) 기반 전환, VS Code Extension의 적용점검·버전별 프로젝트 생성 기능, 표준프레임워크 MCP 서버 3종(코드 생성 `egovframe-mcp-codegen`, 지식 검색 `egovframe-mcp-search`, 적용점검 `egovframe-mcp-check`), Spring AI 기반 MCP Client–Server RAG 예제가 시연과 함께 소개됐습니다. 모바일은 Cordova에서 Flutter로 전환해 2025년 9종에 이어 2026년 AI·IoT 확장 10종을 더해 Flutter Device API가 총 19종이 됐고, 클라우드 네이티브 쪽으로는 공통컴포넌트 26종의 모듈러 모놀리스(Spring Modulith) 전환, SonarQube CI/CD 품질 게이트, OpenTelemetry 제로 코드 관측성 통합이 포함됐습니다.

| 향후 추진 과제        | 내용 (발표 자료 기준)                                                                                      |
|-----------------------|------------------------------------------------------------------------------------------------------------|
| 개발자 편의성         | 버전 업그레이드 MCP 제공(구버전 → 4.3.1/5.1 전환 지원), 데이터·용어 표준 MCP, 공통컴포넌트 MCP             |
| 실행환경 기능 개선    | 백포팅 패치 분기별 보안 대응, Spring 7 / Boot 4 조기 도입, SonarQube·OpenTelemetry·Modulith 운영 적용 확대 |
| AI 네이티브 개발 지원 | AI 네이티브 표준 재편(skills·rules·egov-ai CLI), 스펙 기반 개발(SDD)                                       |

#### ③ 2026년 AI 화두 리뷰 및 표준프레임워크 추진방향 제언 (양수열 리더)

2026년 AI 흐름을 에이전틱 AI, 피지컬 AI, AgentOps 세 가지로 정리하고, 표준프레임워크에 세 가지를 제언했습니다. 첫째, 공통컴포넌트에 **파운데이션 모델 연동 컴포넌트** 를 넣어 설정만 바꿔 모델을 교체하고 호출 기록을 한곳에 모으자는 것, 둘째, **멀티 에이전트 거버넌스** (에이전트 권한·호출 기록)를 표준에 넣자는 것, 셋째, 개발을 돕는 MCP를 넘어 운영 중인 시스템의 **공통 기능을 MCP로 여는 것** 입니다.

#### ④ AI·클라우드 시대, 표준프레임워크의 확장과 발전방향 (박준희 리더)

부제는 '코드를 만드는 표준에서, 검증하고 운영하는 표준으로'였습니다. AI 도구로 코드 생산 속도가 빨라진 만큼 검증 파이프라인이 필요하다는 문제 제기와 함께, 오픈소스 파이프라인 프로젝트 Nullus로 전자정부 웹 샘플의 parent를 5.1.0 beta 2로 바꿔 커밋하자 시크릿·의존성·SAST·이미지 검사 6단계를 통과해 2분 24초 만에 배포되는 시연을 보였습니다. 제언은 **공식 참조 파이프라인과 공통 검증 기준 확대** , 그리고 AI도 '만드는 부품'에서 '운영 기준'까지 표준에 담자는 두 가지였습니다.

#### ⑤ 표준프레임워크 구 버전 EOS 및 보안패치 안내 (신용호 이사)

공공 사이버 공격 증가 통계와 함께, 2026년 Spring 보안 공지가 211건으로 전년(16건)의 13.2배에 이르고 이 중 82%가 무료 지원이 끝난 버전의 수정판을 유료 Enterprise로만 제공한다는 점을 백포팅의 배경으로 들었습니다. 센터 대응은 ① 취약점 신속 대응 체계 ② 보안 백포팅 ③ 보안 점검·개발 운영 가이드 ④ 보안 패치 MCP(예정)의 네 가지이며, 보안 패치 공지는 2025년 3건에서 2026년 12건(10월 말)으로 늘어 **분기별 정기 패치 + 수시 긴급 공지** 체계로 바뀌었습니다.

특히 실무에서 챙겨야 할 부분은 백포팅에 포함된 **Spring 공식 수정의 기본 동작 변경 9항목** 입니다. 해당 기능을 쓰는 경우에만 영향이 있으며, 발표 자료에 실린 대표 항목은 아래와 같습니다.

| 변경 항목 (CVE)                         | 변경 내용                                          | 대상 · 확인 방법                                                     |
|-----------------------------------------|----------------------------------------------------|----------------------------------------------------------------------|
| SpEL 연산 상한 (CVE-2026-41850)         | 표현식 한 번의 계산이 10,000회 연산을 넘으면 오류  | 5.x · 4.x / 복잡한 SpEL 분리, `spring.expression.maxOperations` 확인 |
| 정적 자원 경로 검사 강화                | /a/../b.css 같은 비정상 경로, 이중 인코딩은 404    | 4.x / 비정상 경로 사용 여부 확인                                     |
| BCrypt 길이 제한 (CVE-2025-22228)       | 72바이트 초과 비밀번호 생성 거부, 기존 비교는 유지 | 4.x / 비밀번호 길이 정책·회원가입 로직 점검                          |
| 제네릭 계층 애노테이션 (CVE-2025-41249) | 누락되던 @Transactional·@PreAuthorize가 적용됨     | 4.x / 트랜잭션·접근 권한 변화 확인                                   |
| 내장 LDAP 바인딩 (CVE-2026-59270)       | 내장 LDAP 서버가 loopback 접속만 허용              | 5.x / 외부 접속 필요 시 주소 별도 설정                               |

다음 버전 계획도 나왔습니다. 발표 자료에 따르면 **Spring 7.x 기반 표준프레임워크 실행환경은 2027년 6월(상반기) 출시가 목표** 입니다. 또 Spring 6.2.x(실행환경 v5.1)의 유료 지원 종료는 2032년 6월, 5.3.x(v4.3.x)는 2029년 6월로, 표준프레임워크 5.x·4.x EOS 일정과 맞물려 있습니다.

[발표회 자료 (자료실, 2026.12.02) ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1825)

### 구성 요소별 변경 사항

| 구성                         | v5.1 베타의 주요 변경                                                                                              |
|------------------------------|--------------------------------------------------------------------------------------------------------------------|
| 실행환경                     | Spring Boot 3.5.16, Spring Framework 6.2.19-egov.2 등 오픈소스 업그레이드와 보안 백포팅                            |
| AI MCP 예제                  | Spring AI MCP 기반 RAG 예제 (MCP 서버 + 채팅 웹앱, Ollama, PGVector)                                               |
| 개발환경                     | Eclipse 2026-06(4.40) · Java 21, 표준프레임워크 플러그인 5.1.0, 국정원·NCSC·KISA 보안강화 패치, 컨트리뷰션 PR 23건 |
| VS Code 확장                 | 5.1.0 템플릿, Architecture Check, 4.3.2 템플릿 다운로드, ERD Preview                                               |
| MCP                          | 적용점검 · 코드생성 · 지식검색 MCP 3종 (폐쇄망용 통합 패키지 제공)                                                 |
| 공통컴포넌트                 | 79명 컨트리뷰션 1,873건 반영, KISA·NCSC 보안 점검 반영, IDOR 접근 제어 수정                                        |
| 모듈형 모놀리스 공통컴포넌트 | Spring Modulith 기반, 모듈 간 공개 범위 제한·경계 위반 검증, 비동기 이벤트 유실 보정                               |
| 모바일                       | Flutter 기반 디바이스 API 19종, AI Chat · IoT · Face Mesh 앱 추가, Riverpod, i18n                                  |

왜 중요할까

표준프레임워크는 공공 정보시스템 구축의 사실상 기본값이라, 버전 하나가 바뀌면 수많은 기관 시스템의 업그레이드 계획이 같이 움직입니다. 특히 이번에는 3.x 지원 종료(2026.12.31)가 한 달 앞이라, v5.1은 '새 기능'보다 '어디까지 올려야 하나'의 기준점 역할을 합니다.

[v5.1 베타 버전 안내 · 표준프레임워크 포털 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1975) [신규 버전 발표회 공지 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1974)

## 02 실행환경 오픈소스 버전과 보안 백포팅

v5.1.0 실행환경은 Spring Boot 3.5.16을 기준으로 하고, Spring 계열 라이브러리에는 센터가 직접 취약점을 패치한 **-egov.N** 버전을 씁니다.

### v5.1.0 베타 2 vs v4.3.2 주요 오픈소스

| 오픈소스           | v5.1.0 (beta 2)        | v4.3.2                     |
|--------------------|------------------------|----------------------------|
| Spring Boot        | 3.5.16                 | 2.7.18                     |
| Spring Framework   | 6.2.19-egov.2          | 5.3.39-egov.2              |
| Spring Security    | 6.5.11-egov.2          | 5.8.16-egov.2              |
| Spring Batch       | 5.2.6-egov.2           | 4.3.10                     |
| Spring Integration | 6.5.10-egov.2          | 5.5.20-egov.2              |
| Spring Data        | Data JPA 3.5.13-egov.2 | Data Commons 2.7.18-egov.2 |
| Spring Cloud       | 2025.0.3               | 2021.0.9                   |
| Spring AI          | 1.1.8-egov.1           | \-                         |
| Reactor Core       | 3.7.19-egov.2          | 3.4.41-egov.2              |
| Micrometer         | 1.15.12-egov.2         | 1.9.17-egov.2              |
| Jackson            | 2.21.8                 | 2.18.12                    |

### -egov 버전이란: 보안 백포팅

Spring 5·6 계열의 오픈소스 지원 주기가 짧아지면서, 지원이 끝난 버전의 보안 수정은 유료 구독으로만 받을 수 있게 됐습니다. 그래서 표준프레임워크센터는 최신 버전의 보안 수정을 이전 버전에 이식하는 **백포팅** 을 직접 하고, 그 결과물을 `-egov.1`, `-egov.2` 같은 접미사가 붙은 버전으로 배포합니다. 10월 배포(-egov.1)는 Critical·High 중심, 11월 17일 배포(-egov.2)는 Medium·Low 등급까지 추가로 조치했습니다.

![그림 1. 보안 백포팅이 만들어지는 과정과 버전별 해소 CVE 수 (발표 자료 기준)](assets/2026-11-30-egovframe-5-1-upgrade-fig1.png)

*그림 1. 보안 백포팅이 만들어지는 과정과 버전별 해소 CVE 수 (발표 자료 기준)*

두 실행환경 모두 Jackson Databind 버전을 올려 Critical 등급 취약점(CVE-2026-110879)을 조치했습니다. 이미 10월 패치를 적용한 시스템도 이번 추가 조치 대상인지 다시 확인하라는 것이 센터의 안내입니다.

### 함께 확인할 것: Java4Shell (CVE-2026-114938)

11월 18일 센터는 JVM에서 원격 코드 실행이 가능한 Java4Shell 취약점도 긴급 공지했습니다. 보안 수정이 적용되지 않은 OpenJDK 17.0.6 이상(Java 21·25 포함)과 AVX-512 VBMI를 지원하는 x86-64 CPU 조합이 영향 대상이며, ARM64는 영향이 없습니다. 패치된 JDK로 올리는 것이 기본이고, 당장 어렵다면 아래 임시 옵션 중 하나를 넣고 재시작하라고 안내합니다.

▶ Java4Shell 임시 조치 (x86-64 환경에만, 둘 중 하나)

```
# 1) Base64 인코딩/디코딩 하드웨어 가속 비활성화
JAVA_OPTS="$JAVA_OPTS -XX:-UseBASE64Intrinsics"

# 2) AVX-512 VBMI 기능 비활성화
JAVA_OPTS="$JAVA_OPTS -XX:UseAVX=2"

# 적용 확인: 실제 기동 중인 JVM 옵션 보기
jcmd <PID> VM.flags | tr ' ' '\n' | grep -E 'UseBASE64Intrinsics|UseAVX'
```

왜 중요할까

5.1로 올리면 JDK도 17 이상이 됩니다. 프레임워크 업그레이드와 JDK 패치를 한 번에 계획해야 같은 시스템을 두 번 재배포하지 않습니다.

[실행환경 v5.1.0 beta 2 · v4.3.2 보안 패치 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1972) [보안 백포팅 적용 방법 FAQ ↗](https://www.egovframe.go.kr/home/faqinfo/faqinfoRead.do?menuNo=68&faqId=FAQ_0000000000000944) [Java4Shell 취약점 공지 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1973)

## 03 AI 기능: MCP 3종과 Spring AI RAG 예제

v5.1에는 AI 코딩 도구가 표준프레임워크 규칙을 이해하도록 돕는 **MCP(Model Context Protocol) 서버 3종** 이 들어갑니다. 모두 폐쇄망에서 쓸 수 있도록 의존성을 포함한 통합 패키지로 제공됩니다.

![그림 2. 표준프레임워크 MCP 서버 3종의 연결 구조](assets/2026-11-30-egovframe-5-1-upgrade-fig2.png)

*그림 2. 표준프레임워크 MCP 서버 3종의 연결 구조*

<table>
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<thead>
<tr class="header">
<th>MCP</th>
<th>도구</th>
<th>하는 일</th>
</tr>
</thead>
<tbody>
<tr class="odd">
<td>적용점검 MCP</td>
<td><code>egov_check_compliance</code></td>
<td>pom.xml·build.gradle을 빌드 없이 읽어 실행환경 버전과 필수 라이브러리 4종 검사, Controller·Service(EgovAbstractServiceImpl 상속 등)·DAO/Mapper 레이어 점검, 레이어별 준수율 리포트와 CSV 내보내기</td>
</tr>
<tr class="even">
<td>코드생성 MCP</td>
<td><code>egov_scaffold_project</code><br />
<code>egov_add_entity</code><br />
<code>egov_add_query_view</code><br />
<code>egov_add_attach_file_infrastructure</code></td>
<td>DDL 한 줄로 프로젝트 골격 생성, 엔티티 CRUD 세트 추가, JOIN SELECT로 조회 전용 화면 생성, 표준 첨부파일 인프라 설치</td>
</tr>
<tr class="odd">
<td>지식검색 MCP</td>
<td><code>egov_search_knowledge</code></td>
<td>Node.js v22가 필요합니다. scope = guide(공식 가이드) / knowledge(묻고답하기·FAQ·적용가이드 PDF) / components(공통컴포넌트) / compatibility(호환 SW) / all</td>
</tr>
</tbody>
</table>

적용점검 MCP는 기존에 센터에 신청하던 '적용점검'을 개발자 PC의 AI 도구 안에서 미리 돌려 볼 수 있게 한 것입니다. 실행환경 AI MCP 예제는 문서 검색을 MCP 도구로 제공하는 서버와, 그 서버에 붙어 문서 기반으로 답하는 채팅 웹앱으로 구성되며, LLM은 Ollama, 벡터 DB는 PostgreSQL(PGVector)을 씁니다.

알아둘 점

MCP 서버를 Claude Code, Cursor 같은 MCP 클라이언트에 등록하는 구체적인 설정 방법과 배포 파일 이름은 포털의 개발환경 'AI 도구 다운로드' 메뉴에서 받는 패키지 안내를 기준으로 확인해야 합니다. 이 글에서는 공지에 나온 도구 이름과 역할만 정리했습니다.

왜 중요할까

공공 프로젝트는 외부 AI 서비스를 쓰기 어려운 폐쇄망이 많습니다. 의존성 포함 패키지와 Ollama 기반 예제를 같이 준 것은, 내부망에서도 AI 보조 개발을 표준 안에서 할 수 있도록 길을 연 것이라는 점에서 의미가 있습니다.

[v5.1 베타 버전 안내 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1975)

## 04 버전별 지원 종료(EOS)와 내 전환 경로

표준프레임워크 3.x 이하는 **2026년 12월 31일** , 4.x는 **2029년 6월** , 5.x는 **2032년 6월** 에 서비스 지원이 끝납니다.

![그림 3. 버전별 공식 전환 경로와 서비스 지원 종료 일정](assets/2026-11-30-egovframe-5-1-upgrade-fig3.png)

*그림 3. 버전별 공식 전환 경로와 서비스 지원 종료 일정*

지원이 끝나면 **오류 개선, 보안패치·백포팅 제공, 적용 점검, 호환성 확인** 이 중단됩니다. 취약점 관련 문의를 포함한 기술 문의 대응과 상위 버전 전환 안내는 계속 제공됩니다.

### 현재 버전별 권장 전환 경로

| 현재 실행환경       | 공식 권장 경로                | 사용할 가이드                                  |
|---------------------|-------------------------------|------------------------------------------------|
| 1.0.0 ~ 3.9.0       | 3.10.0 → 4.3.2 → (이후) 5.1.0 | 1.0~3.9 → 3.10.0 가이드, 3.10.0 → 4.3.2 가이드 |
| 3.10.0              | 4.3.2 → (이후) 5.1.0          | 3.10.0 → 4.3.2 가이드                          |
| 4.0.0 ~ 4.3.0       | 4.3.2 우선 적용 → 5.1.0 준비  | 4.0.0~4.3.0 → 4.3.2 가이드                     |
| 4.3.1 · 4.3.2 · 5.0 | 5.1.0 전환 검토               | 4.3.1&4.3.2 → 5.1.0 가이드                     |

주의

3.x에서 5.1로 한 번에 건너뛰는 경로는 공식 가이드에 없습니다. 센터는 4.3.2를 거치는 단계적 전환을 안내하고 있고, 현재 5.1.0은 베타이므로 배포 상태와 변경 사항을 확인한 뒤 시험환경에서 충분히 검증하라고 명시합니다.

왜 중요할까

3.x 시스템은 Spring 4 계열이라 남은 한 달 안에 5.1까지 가는 것은 현실적으로 어렵습니다. 공식 경로대로 먼저 4.3.2로 올려 보안패치 지원 범위 안에 들어가고, 그다음 5.1 전환을 별도 사업으로 잡는 순서가 센터 안내와 맞습니다.

[버전별 서비스 지원 종료(EOS) 안내 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1971) [3.10.0 → 4.3.2 가이드 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1822) [4.0~4.3.0 → 4.3.2 가이드 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1823)

## 05 4.3.x → 5.1.0 업그레이드 방법 (단계별)

공식 가이드(표준프레임워크 실행환경 v5.1.0 업그레이드 가이드, 4.3.1&4.3.2 대상, 2026.11.17)는 Maven 프로젝트에 5.1.0 Parent POM을 적용해 **직접** 올리는 절차를 다룹니다. 아래는 그 순서를 그대로 따라 정리한 것입니다.

![그림 4. 4.3.x → 5.1.0 업그레이드 6단계](assets/2026-11-30-egovframe-5-1-upgrade-fig4.png)

*그림 4. 4.3.x → 5.1.0 업그레이드 6단계*

### 0단계. 업그레이드 전 기준 환경 확인

5.1.0은 JDK 17과 Jakarta EE(jakarta 패키지)를 기준으로 하므로 라이브러리뿐 아니라 소스, 설정, **WAS도 함께 바뀝니다** . 특히 Web Parent와 Boot Parent의 기준 Servlet 버전이 다르다는 점이 중요합니다.

![그림 5. 4.3.x와 5.1.0의 기준 환경 비교](assets/2026-11-30-egovframe-5-1-upgrade-fig5.png)

*그림 5. 4.3.x와 5.1.0의 기준 환경 비교*

가이드는 업그레이드 전에 상속 중인 Parent·BOM·버전 속성·저장소·운영용 Maven 프로파일, javax 사용 위치와 XSD 설정, web.xml을 기록하고, 기존 배포 파일·외부 설정·데이터를 백업한 뒤 운영과 같은 검증 환경을 준비하라고 안내합니다.

▶ 사전 점검: JDK·Maven 버전과 javax 사용처 기록

```
java -version && mvn -v          # 빌드·운영 JDK 모두 17 이상인지
# 전환 대상 javax 패키지 사용 위치 (JDK 내장 javax.crypto, javax.sql 등은 제외)
grep -rnE 'javax\.(servlet|annotation|validation|persistence|transaction|websocket|mail|inject|xml\.bind)' \
  --include='*.java' --include='*.jsp' --include='*.xml' --include='*.tld' src/ > javax-usage.txt
wc -l javax-usage.txt
# XSD 방식 간소화 설정 사용 여부
grep -rlE 'egov-security:|egov-access:|egov-crypto:' src/main/resources src/main/webapp
```

### 1단계. Parent POM 5.1.0 적용

프로젝트 유형에 맞는 Parent를 하나 고릅니다. 가이드는 **WAR로 배포하더라도 Spring Boot를 쓰면 Boot Starter Parent** 를 선택하라고 합니다. 5.1.0에서는 두 Parent의 artifactId 자체가 바뀌었기 때문에(4.3.x: `org.egovframe.web.config.parent`, `org.egovframe.boot.starter.parent`) version만 바꾸면 Parent를 찾지 못합니다.

| 구분        | Web Config Parent                              | Boot Starter Parent                             |
|-------------|------------------------------------------------|-------------------------------------------------|
| 적용 대상   | Spring Boot를 쓰지 않는 웹 프로젝트            | Spring Boot 기반 프로젝트                       |
| groupId     | `org.egovframe.web`                            | `org.egovframe.boot`                            |
| artifactId  | `egovframe-web-config-parent`                  | `egovframe-boot-starter-parent`                 |
| 상위 Parent | 없음                                           | Spring Boot 3.5.16                              |
| 기준 환경   | JDK 17, Jakarta EE 9, Servlet 5.0, Tomcat 10.0 | JDK 17, Jakarta EE 10, Servlet 6.0, Tomcat 10.1 |

▶ Web Config Parent 적용 (Spring Boot 미사용 웹 프로젝트)

```
<parent>
    <groupId>org.egovframe.web</groupId>
    <artifactId>egovframe-web-config-parent</artifactId>
    <version>5.1.0</version>
    <relativePath/>
</parent>
```

▶ Boot Starter Parent 적용 (Spring Boot 프로젝트)

```
<parent>
    <groupId>org.egovframe.boot</groupId>
    <artifactId>egovframe-boot-starter-parent</artifactId>
    <version>5.1.0</version>
    <relativePath/>
</parent>
```

▶ 공식 저장소 설정 확인 (기관 내부 저장소면 settings.xml mirror·동기화 확인)

```
<repositories>
    <repository>
        <id>egovframe</id>
        <url>https://maven.egovframe.go.kr/maven/</url>
    </repository>
</repositories>
```

기관 공통 Parent를 쓰는 경우

Maven의 직접 상위 Parent는 하나뿐입니다. 기관 공통 Parent를 상속하고 있다면 거기서 받던 의존성·플러그인·배포 설정을 먼저 확인하고, 상속 구조를 기관 빌드 담당자와 정해야 한다고 가이드는 안내합니다.

### 2단계. 실행환경 모듈 artifactId 변경

실행환경 모듈 artifactId가 점(.) 구분에서 하이픈(-) 구분으로 바뀌었습니다. groupId는 `org.egovframe.rte` 그대로입니다. 규칙은 `org.egovframe.rte.(계층).(모듈)` → `egovframe-rte-(계층)-(모듈)`입니다.

| 4.3.1 / 4.3.2                      | 5.1.0                          |
|------------------------------------|--------------------------------|
| `org.egovframe.rte.ptl.mvc`        | `egovframe-rte-ptl-mvc`        |
| `org.egovframe.rte.psl.dataaccess` | `egovframe-rte-psl-dataaccess` |
| `org.egovframe.rte.fdl.cmmn`       | `egovframe-rte-fdl-cmmn`       |
| `org.egovframe.rte.fdl.idgnr`      | `egovframe-rte-fdl-idgnr`      |
| `org.egovframe.rte.fdl.property`   | `egovframe-rte-fdl-property`   |
| `org.egovframe.rte.fdl.security`   | `egovframe-rte-fdl-security`   |
| `org.egovframe.rte.fdl.crypto`     | `egovframe-rte-fdl-crypto`     |
| `org.egovframe.rte.bat.core`       | `egovframe-rte-bat-core`       |

▶ pom.xml 변경 예

```
 <dependency>
     <groupId>org.egovframe.rte</groupId>
-    <artifactId>org.egovframe.rte.ptl.mvc</artifactId>
-    <version>${org.egovframe.rte.version}</version>
+    <artifactId>egovframe-rte-ptl-mvc</artifactId>
 </dependency>
```

▶ 점(.) 구분 artifactId를 하이픈 구분으로 일괄 변경 (변경 후 diff로 꼭 확인)

```
sed -i.bak -E 's#<artifactId>org\.egovframe\.rte\.([a-z]+)\.([a-z]+)</artifactId>#<artifactId>egovframe-rte-\1-\2</artifactId>#g' pom.xml
diff pom.xml.bak pom.xml
```

### 3단계. Jakarta EE API 교체와 버전·속성·플러그인 정리

pom.xml에 선언된 javax API와 이를 쓰는 라이브러리를 Jakarta 아티팩트로 바꿉니다. 버전은 Parent가 관리하므로 생략합니다. Servlet·JSP·WebSocket API는 WAS가 제공하므로 scope는 `provided`를 유지합니다.

<table>
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<thead>
<tr class="header">
<th>용도</th>
<th>4.3.x (groupId:artifactId)</th>
<th>5.1.0 (groupId:artifactId)</th>
</tr>
</thead>
<tbody>
<tr class="odd">
<td>Servlet API</td>
<td><code>javax.servlet:javax.servlet-api</code></td>
<td><code>jakarta.servlet:jakarta.servlet-api</code></td>
</tr>
<tr class="even">
<td>JSP API</td>
<td><code>javax.servlet.jsp:javax.servlet.jsp-api</code></td>
<td><code>jakarta.servlet.jsp:jakarta.servlet.jsp-api</code></td>
</tr>
<tr class="odd">
<td>JSTL</td>
<td><code>javax.servlet.jsp.jstl:jstl-api</code><br />
<code>org.apache.taglibs:taglibs-standard-impl</code></td>
<td><code>jakarta.servlet.jsp.jstl:jakarta.servlet.jsp.jstl-api</code><br />
<code>org.glassfish.web:jakarta.servlet.jsp.jstl</code></td>
</tr>
<tr class="even">
<td>Bean Validation</td>
<td><code>javax.validation:validation-api</code></td>
<td><code>jakarta.validation:jakarta.validation-api</code></td>
</tr>
<tr class="odd">
<td>Annotation</td>
<td><code>javax.annotation:javax.annotation-api</code></td>
<td><code>jakarta.annotation:jakarta.annotation-api</code></td>
</tr>
<tr class="even">
<td>메일</td>
<td><code>org.apache.commons:commons-email</code><br />
<code>com.sun.mail:javax.mail</code></td>
<td><code>org.apache.commons:commons-email2-jakarta</code><br />
<code>com.sun.mail:jakarta.mail</code></td>
</tr>
<tr class="odd">
<td>파일 업로드</td>
<td><code>commons-fileupload:commons-fileupload</code></td>
<td><code>org.apache.commons:commons-fileupload2-jakarta-servlet5</code></td>
</tr>
</tbody>
</table>

이어서 가이드는 **Parent 관리 대상 의존성의 version을 지우고** , JDK 8·javax 환경 때문에 넣었던 선언을 정리하라고 합니다. 남겨 두면 이전 버전이 선택되거나 의존성 해석 오류가 납니다.

| 정리 대상                         | 예                                                                                    |
|-----------------------------------|---------------------------------------------------------------------------------------|
| Parent 값을 덮어쓰는 버전 속성    | 실행환경·Spring 버전 property 삭제, `java.version`은 17 이상으로                      |
| JDK 8용 classifier                | `org.hsqldb:hsqldb`의 `<classifier>jdk8</classifier>`                                 |
| javax/jakarta 중복 방지 exclusion | jakarta.validation-api, jakarta.mail, jakarta.transaction-api 등                      |
| 4.3.x 오류 회피용 javax 의존성    | `javax.faces:javax.faces-api` 등 (5.1.0은 javaee-api를 전이 의존성으로 포함하지 않음) |
| 남은 참조                         | 삭제한 속성의 \${...} 참조, 의존성 트리의 javax API 아티팩트                          |

▶ maven-compiler-plugin: source/target 1.8 대신 release 사용

```
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-compiler-plugin</artifactId>
    <configuration>
        <release>${java.version}</release>   <!-- Web Parent는 release 17 지정 -->
        <encoding>UTF-8</encoding>
    </configuration>
</plugin>
```

cargo 같은 WAS 실행 플러그인을 쓴다면 컨테이너도 Servlet 5.0 이상(예: tomcat10x)으로 바꿔야 합니다.

### 4단계. 간소화 서비스: XML 스키마 → properties

5.1.0의 Security 간소화, Session 방식 접근제어, Crypto 간소화 서비스는 **XSD를 더 이상 제공하지 않습니다** . `egov-security`, `egov-access`, `egov-crypto` 네임스페이스 XML은 properties 파일과 컴포넌트 스캔 방식으로 옮겨야 합니다.

![그림 6. 간소화 서비스 설정의 XML → properties 전환](assets/2026-11-30-egovframe-5-1-upgrade-fig6.png)

*그림 6. 간소화 서비스 설정의 XML → properties 전환*

▶ ① globals.properties에 설정 파일 경로 지정 (값은 한 줄로)

```
Globals.SecurityConfigPath = egovframework/egovProps/conf/egov-security-config.properties
Globals.AccessConfigPath   = egovframework/egovProps/conf/egov-access-config.properties
Globals.CryptoConfigPath   = egovframework/egovProps/conf/egov-crypto-config.properties
```

▶ ② egov-crypto-config.properties 예 (기존 XML 속성 이름을 키로, 값은 그대로)

```
id = egovCryptoConfig
initial = true
crypto = true
algorithm = SHA-256
algorithmKey = (기존 키)
algorithmKeyHash = (기존 키의 해시)
cryptoBlockSize = 1024
cryptoPropertyLocation = classpath:/egovframework/egovProps/globals.properties
```

▶ ③ 컴포넌트 스캔 추가 (Security·Crypto는 루트, 접근제어는 DispatcherServlet 컨텍스트)

```
<!-- 루트 컨텍스트 -->
<context:component-scan base-package="egovframework,
    org.egovframe.rte.fdl.security, org.egovframe.rte.fdl.crypto">
    ...
</context:component-scan>

<!-- DispatcherServlet 컨텍스트 -->
<context:component-scan base-package="egovframework,
    org.egovframe.rte.fdl.access">
    ...
</context:component-scan>
```

주의

기존 XML 파일(context-security.xml, context-crypto.xml, egov-com-access.xml)과 XSD 선언은 **반드시 삭제** 해야 합니다. 남겨 두면 기동 시 네임스페이스 처리기를 찾지 못하는 오류가 납니다. 또 암호화 키와 해시는 기존 값을 그대로 옮겨야 기존 암호문을 복호화할 수 있습니다.

#### Spring Security 설정 전환 시 이름·동작이 달라진 키

| 키                                          | 확인할 내용                                                                                          |
|---------------------------------------------|------------------------------------------------------------------------------------------------------|
| `loginProcessUrl` / `logoutUrl`             | 새로 추가된 키입니다. 로그인 화면 form의 action과 일치하는지 확인                                    |
| `permitAllList`                             | 인증 없이 허용할 URL을 쉼표로 지정. 기존 `<security:http security="none">` 설정을 여기로 이동        |
| `hash`                                      | 비밀번호 인코더(bcrypt, sha-256, egov-sha256, plaintext 등). 저장된 비밀번호 해시 방식과 일치해야 함 |
| `cacheControl`                              | true면 Cache-Control 보호 헤더가 비활성화됨. 의도한 동작인지 확인                                    |
| `sqlRolesAndMethod` / `sqlRolesAndPointcut` | 5.1.0 설정 항목에 없음. 메서드·포인트컷 방식 권한을 썼다면 대체 방법 검토                            |

서블릿 필터는 실행환경이 생성한 SecurityFilterChain 빈을 `springSecurityFilterChain` 이름으로 등록해 연결합니다. 로그인 화면 파라미터 이름이 Spring Security 기본값(username, password)과 다르면 변환 필터도 구성해야 합니다.

#### Spring Boot 프로젝트: 간소화 스타터 artifactId 변경

| 4.3.x                                        | 5.1.0                             |
|----------------------------------------------|-----------------------------------|
| `org.egovframe.security.spring.boot.starter` | `egovframe-boot-starter-security` |
| `org.egovframe.access.spring.boot.starter`   | `egovframe-boot-starter-access`   |
| `org.egovframe.crypto.spring.boot.starter`   | `egovframe-boot-starter-crypto`   |

▶ Boot 스타터 선언 예 (version은 Boot Starter Parent가 5.1.0으로 관리)

```
<dependency>
    <groupId>org.egovframe.boot</groupId>
    <artifactId>egovframe-boot-starter-security</artifactId>
</dependency>
<dependency>
    <groupId>org.egovframe.boot</groupId>
    <artifactId>egovframe-boot-starter-crypto</artifactId>   <!-- 필요한 경우만 -->
</dependency>
```

주의

Security 간소화 스타터와 Session 방식 접근제어 스타터를 **함께 넣으면 Session 방식 접근제어 설정이 무력화** 됩니다. 인증·인가 방식에 맞게 둘 중 하나만 선택하십시오.

### 5단계. Java 코드·웹 설정 변경

#### ① javax → jakarta

Jakarta EE로 넘어간 API의 import와 설정 파일 속 클래스 이름을 바꿉니다. **JDK에 포함된 javax 패키지는 바꾸지 않으므로** 일괄 치환할 때 대상 패키지를 한정해야 합니다. 메시지 키처럼 문자열로 쓴 `javax.validation` 이름과 XML·TLD 안의 클래스 이름도 함께 확인합니다.

▶ import 변경 예

```
// 변경 전 (4.3.x)
import javax.annotation.Resource;
import javax.servlet.http.HttpServletRequest;
import javax.validation.Valid;

// 변경 후 (5.1.0)
import jakarta.annotation.Resource;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
```

▶ 대상 패키지를 한정한 일괄 치환 예 (커밋 후 실행하고 diff로 검토)

```
grep -rlE 'javax\.(servlet|annotation|validation)' --include='*.java' --include='*.jsp' --include='*.xml' --include='*.tld' src/ \
  | xargs sed -i -E 's/javax\.(servlet|annotation|validation)/jakarta.\1/g'
git diff --stat
```

#### ② web.xml·TLD 스키마

web.xml과 TLD 스키마를 Servlet 5.0, JSP 3.0 기준(Web Parent)으로 바꿉니다. Boot Parent(Servlet 6.0) 프로젝트는 `web-app_6_0.xsd` 기준입니다. JSP의 JSTL taglib URI(`http://java.sun.com/jsp/jstl/core` 등)는 JSTL 2.0에서도 쓸 수 있어 **바꾸지 않습니다** .

▶ web.xml 루트 요소 변경 (Web Parent 기준)

```
-<web-app version="3.1"
-    xmlns="http://xmlns.jcp.org/xml/ns/javaee"
-    xsi:schemaLocation="http://xmlns.jcp.org/xml/ns/javaee
-        http://xmlns.jcp.org/xml/ns/javaee/web-app_3_1.xsd">
+<web-app version="5.0"
+    xmlns="https://jakarta.ee/xml/ns/jakartaee"
+    xsi:schemaLocation="https://jakarta.ee/xml/ns/jakartaee
+        https://jakarta.ee/xml/ns/jakartaee/web-app_5_0.xsd">
```

실행환경 클래스의 패키지도 일부 바뀌었습니다. `org.egovframe.rte.fdl.cryptography.*`는 `org.egovframe.rte.fdl.crypto.*`로, `EgovReloadableFilterInvocationSecurityMetadataSource`는 `...fdl.security.intercept`에서 `...fdl.security.bean` 패키지로 이동했습니다.

#### ③ Spring 6 계열 API 변경 (공통컴포넌트에서 확인된 항목)

| 대상                       | 조치                                                                                                   |
|----------------------------|--------------------------------------------------------------------------------------------------------|
| `CommonsMultipartResolver` | Spring 6에서 삭제. `StandardServletMultipartResolver`로 바꾸고 DispatcherServlet에 Multipart 설정 등록 |
| `AntPathRequestMatcher`    | Spring Security 6.5에서 deprecated. `PathPatternRequestMatcher.withDefaults().matcher(패턴)`으로 변경  |
| `ItemWriter.write(List)`   | Spring Batch 5에서 `write(Chunk)`로 변경                                                               |
| commons-fileupload 1.x     | `org.apache.commons.fileupload2` 패키지로 (Web Parent는 jakarta.servlet5 모듈)                         |
| commons-email 1.x          | `org.apache.commons.mail2.jakarta` 패키지로, EmailException은 `org.apache.commons.mail2.core`          |

▶ Multipart Resolver 변경

```
<!-- 변경 전 -->
<bean id="multipartResolver"
      class="org.springframework.web.multipart.commons.CommonsMultipartResolver">
    <property name="maxUploadSize" value="104857600"/>
</bean>

<!-- 변경 후: 업로드 크기 제한은 DispatcherServlet의 multipart 설정으로 이동 -->
<bean id="multipartResolver"
      class="org.springframework.web.multipart.support.StandardServletMultipartResolver"/>
```

▶ DispatcherServlet에 Multipart 설정 등록 (web.xml 방식이면 servlet 요소에 multipart-config 추가)

```
dispatcher.setMultipartConfig(
    new MultipartConfigElement("", maxFileSize, maxRequestSize, threshold));
```

#### ④ @Mapper → @EgovMapper

MyBatis 등 다른 라이브러리의 Mapper와 이름을 구분하기 위해 표준프레임워크 `@Mapper`가 `@EgovMapper`로 바뀌었고, 기존 `org.egovframe.rte.psl.dataaccess.mapper.Mapper`는 삭제됐습니다. 패키지와 value로 빈 이름을 지정하는 방식은 같습니다.

▶ Mapper 인터페이스 변경 예

```
// 변경 전 (4.3.1 / 4.3.2)
import org.egovframe.rte.psl.dataaccess.mapper.Mapper;

@Mapper("deptMapper")
public interface DeptMapper {
    List<DeptVO> selectDeptList(DeptVO vo);
}

// 변경 후 (5.1.0)
import org.egovframe.rte.psl.dataaccess.mapper.EgovMapper;

@EgovMapper("deptMapper")
public interface DeptMapper {
    List<DeptVO> selectDeptList(DeptVO vo);
}
```

▶ 표준프레임워크 Mapper만 골라 치환 (MyBatis의 org.apache.ibatis...Mapper는 건드리지 않음)

```
grep -rl 'import org.egovframe.rte.psl.dataaccess.mapper.Mapper;' --include='*.java' src/ \
  | xargs sed -i -e 's/import org\.egovframe\.rte\.psl\.dataaccess\.mapper\.Mapper;/import org.egovframe.rte.psl.dataaccess.mapper.EgovMapper;/' \
                 -e 's/^@Mapper(/@EgovMapper(/'
```

실행환경의 `MapperConfigurer`는 5.1.0에서 `@EgovMapper`를 스캔하므로 설정을 바꿀 필요가 없습니다. 다만 `MapperScannerConfigurer`의 `annotationClass`에 기존 Mapper 클래스를 직접 지정했다면 `org.egovframe.rte.psl.dataaccess.mapper.EgovMapper`로 바꿔야 합니다.

### 6단계. 빌드·기동 검증

실제 배포 모듈에서 운영과 같은 Maven 프로파일로 아래 명령을 돌려 최종 설정과 선택된 라이브러리를 확인하고, 테스트를 포함해 빌드합니다.

▶ 가이드가 제시한 검증 명령

```
mvn help:effective-pom -Doutput=effective-pom.xml
mvn dependency:tree -DoutputFile=dependency-tree.txt
mvn clean verify

# 덧붙여 확인: javax API 아티팩트가 남아 있지 않아야 함
grep -nE 'javax\.(servlet|validation|annotation|mail)' dependency-tree.txt || echo "javax API 없음"
```

| 점검 대상      | 통과 기준                                                                                  |
|----------------|--------------------------------------------------------------------------------------------|
| 유효 POM       | Parent 5.1.0과 관리 설정, 상속된 의존성·플러그인 관리, 자체 재정의 확인                    |
| 의존성 트리    | RTE 모듈 5.1.0, Spring 계열 기준 버전(Framework 6.2.19-egov.2 등), javax API 아티팩트 없음 |
| 최종 배포 파일 | WAR의 WEB-INF/lib, Boot JAR의 BOOT-INF/lib, WAS 공용 lib에 구버전·중복 JAR 없음            |
| 기능 테스트    | 기동, 로그인·권한 거부, DB 연결·트랜잭션, 파일·배치 등 실제 사용하는 기능                  |

[5.1.0 업그레이드 가이드 (4.3.1&4.3.2 대상) ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1824) [보안 백포팅 적용 방법 FAQ ↗](https://www.egovframe.go.kr/home/faqinfo/faqinfoRead.do?menuNo=68&faqId=FAQ_0000000000000944)

## 06 업그레이드 유의사항과 자주 나는 오류

가이드는 오류가 나면 아래 순서로 확인하라고 정리해 두었습니다. 대부분은 '이름이 바뀐 것'과 '남아 있는 javax'에서 시작합니다.

| 증상                                     | 우선 확인할 내용                                                                                      |
|------------------------------------------|-------------------------------------------------------------------------------------------------------|
| Parent 다운로드 실패                     | 바뀐 groupId·artifactId와 5.1.0 버전, 공식/기관 저장소 주소, Maven mirror, 내부 저장소 동기화         |
| 실행환경 모듈을 찾지 못함                | egovframe-rte-\* 형식으로 바꾼 artifactId, 직접 지정한 version과 남은 속성 참조                       |
| javax 패키지 컴파일 오류                 | jakarta로 바꾸지 않은 import, javax가 남은 의존성, javax 기반 외부 라이브러리                         |
| XML 네임스페이스 오류 (egov-security 등) | XSD 방식 XML 설정 파일 삭제 여부, properties 파일 위치와 컴포넌트 스캔 대상                           |
| 기동 중 javax.servlet 클래스를 찾지 못함 | WAS의 Servlet 버전(Web 5.0, Boot 6.0), 배포 파일 안 javax 기반 JAR, web.xml의 필터·리스너 클래스 이름 |
| DB 접속 실패                             | DBMS·JDK·드라이버 호환성, 연결 URL, 계정 설정, 암호화 키·암호문 일치                                  |

### 놓치기 쉬운 유의사항 5가지

| \#  | 유의사항                                                                                                                                                                                                                                                  |
|-----|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1   | **WAS 버전이 Parent마다 다릅니다.** Web Parent는 Servlet 5.0(Tomcat 10.0 등), Boot Parent는 Servlet 6.0(Tomcat 10.1 등) 기준입니다.                                                                                                                       |
| 2   | **MockMvc 테스트 오류:** Spring 6.2 테스트용 Mock 객체는 Servlet 6.0 API를 씁니다. Web Parent 프로젝트에서 `NoClassDefFoundError(jakarta/servlet/ServletConnection)`가 나면 테스트용 프로파일에서만 `jakarta.servlet-api.version`을 6.0.0으로 지정합니다. |
| 3   | **암호화 키는 그대로:** crypto 설정의 키·해시를 바꾸면 기존 암호문을 복호화할 수 없습니다. 키까지 바꾼다면 재암호화와 복구를 따로 검증해야 합니다.                                                                                                        |
| 4   | **보안 검증은 실패 경로까지:** 정상 로그인뿐 아니라 로그인 실패, 세션 만료, 권한 없는 요청 차단, 로그아웃, CSRF 토큰 없는 요청 차단을 확인하라고 가이드는 안내합니다.                                                                                     |
| 5   | **되돌릴 길 확보:** 운영 반영 전에 기존 배포 파일과 설정으로 복구할 수 있는지 확인합니다. 또 4.3.x에서 관리하던 spring-modules-validation은 5.1.0 관리 목록에 없습니다.                                                                                   |

주의

현재 5.1.0은 베타입니다. 센터 공지는 적용 시점의 배포 상태와 변경 사항을 확인하고, 시스템별 영향도·호환성 검토와 충분한 검증을 거쳐 적용하라고 명시합니다. 오류가 계속되면 포털 기술지원(Q&A)에 현재·목표 버전, 환경, 재현 절차, 원인 예외를 첨부하되 비밀번호·토큰·암호화 키·개인정보는 지우라고 안내합니다.

왜 중요할까

Spring Boot 2.7 → 3.5는 패키지 이름 자체가 바뀌는 전환이라 직접 짠 코드보다 오래된 서드파티 라이브러리와 WAS가 일정을 좌우하는 경우가 많습니다. 가이드가 '업그레이드 전에 기록할 내용'을 맨 앞에 둔 것도 그 때문입니다.

[EOS 및 보안패치 적용 안내 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1971) [5.1.0 업그레이드 가이드 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1824)

## 정리

**무엇이 나왔나:** 전자정부 표준프레임워크 v5.1 (Java 17 · Spring Boot 3.5.16 · Spring Framework 6.2.19-egov.2), MCP 3종과 Spring Modulith 공통컴포넌트 포함, 현재 베타 2.

**어떻게 올리나:** 4.3.x → 5.1.0은 JDK 17·WAS 확인 → Parent POM(이름도 바뀜) 교체 → 모듈 artifactId 하이픈 표기 → Jakarta API·버전 정리 → 간소화 설정 properties 전환 → javax→jakarta·web.xml·Spring 6 API·@EgovMapper → effective-pom·dependency:tree·verify 검증 순서.

**언제까지:** 3.x 이하는 2026.12.31 지원 종료, 4.x는 2029.06, 5.x는 2032.06.

지금 해볼 것

☐ 운영 중인 시스템의 실행환경 버전(pom.xml의 egovframe 버전) 목록 만들기

☐ 3.x 시스템은 연내 4.3.2 전환 계획부터 확정하기

☐ 운영 JDK 배포판·버전 확인 후 Java4Shell 패치 또는 임시 옵션 적용

☐ 4.3.x 시스템은 javax·@Mapper·XSD 설정 grep으로 5.1.0 전환 작업량 미리 재기

☐ 운영 WAS가 Tomcat 10.0(Web) / 10.1(Boot) 이상인지 확인

## 자주 묻는 질문

### Q. 전자정부 표준프레임워크 5.1은 언제 나왔나요?

실행환경 v5.1.0은 2026년 10월 29일 베타, 11월 17일 베타 2가 배포됐고, 2026년 11월 30일 신규 버전 발표회에서 v5.1이 공식 소개됐습니다. 현재 포털 공지 기준으로는 베타 상태이므로, 운영 적용 전에 정식 버전 공개 여부를 확인하는 것이 좋습니다.

### Q. 표준프레임워크 4.x에서 5.1로 바로 올릴 수 있나요?

실행환경 4.3.1·4.3.2는 공식 가이드로 5.1.0에 직접 올릴 수 있습니다. 4.0.0~4.3.0은 보안패치가 반영된 4.3.2를 먼저 적용한 뒤 5.1.0 전환을 준비하라는 것이 센터 안내입니다. 핵심 작업은 JDK 17과 Tomcat 10.x 준비, Parent·모듈 artifactId 변경, javax→jakarta, 간소화 서비스 XML 설정의 properties 전환, @Mapper→@EgovMapper입니다.

### Q. 표준프레임워크 3.x 지원 종료는 언제인가요?

3.x 이하(1.x·2.x·3.x, 3.10.0 포함)는 2026년 12월 31일에 지원이 끝납니다. 이후에는 보안패치·백포팅·적용점검·호환성 확인이 중단되고 기술 문의와 전환 안내만 남습니다. 공식 경로는 3.10.0 → 4.3.2 → 5.1.0의 단계적 전환입니다.

## 참고 링크

[표준프레임워크 포털 ↗](https://www.egovframe.go.kr/home/main.do) [발표회 자료 (자료실) ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1825) [v5.1 베타 버전 안내 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1975) [신규 버전 발표회 공지 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1974) [v5.1.0 beta 2 · v4.3.2 보안 패치 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1972) [EOS 및 보안패치 적용 안내 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1971) [5.1.0 업그레이드 가이드 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1824) [4.3.2 업그레이드 가이드 (4.0~4.3.0) ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1823) [4.3.2 업그레이드 가이드 (3.10.0) ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=75&bbsId=3&nttId=1822) [보안 백포팅 적용 방법 FAQ ↗](https://www.egovframe.go.kr/home/faqinfo/faqinfoRead.do?menuNo=68&faqId=FAQ_0000000000000944) [Java4Shell 공지 ↗](https://www.egovframe.go.kr/home/ntt/nttRead.do?menuNo=74&bbsId=6&nttId=1973) [5.0 공개 기사 · 바이라인네트워크 ↗](https://byline.network/2025/12/5-364/)

---

`#전자정부표준프레임워크` `#eGovFrame` `#표준프레임워크5.1` `#업그레이드가이드` `#SpringBoot3` `#Jakarta` `#javax jakarta` `#지원종료EOS` `#공공SI` `#MCP`
