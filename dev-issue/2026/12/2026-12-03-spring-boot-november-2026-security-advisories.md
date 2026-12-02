---
title: "스프링부트 긴급 보안 패치 (2026.11.19) - CVSS 9.1 두 건, Actuator 보안 꺼짐과 경로 끝 슬래시 우회"
date: 2026-12-03
category: "개발 이슈"
tistory: https://dongseodong.tistory.com/101
tags: ["개발이슈", "SpringBoot", "스프링부트", "SpringFramework", "SpringSecurity", "Actuator", "CVE", "보안패치", "인증우회", "자바"]
cover: assets/2026-12-03-spring-boot-november-2026-security-advisories.png
---
# 스프링부트 긴급 보안 패치 (2026.11.19) - CVSS 9.1 두 건, Actuator 보안 꺼짐과 경로 끝 슬래시 우회

> 🛠️ **개발 이슈** · 2026-12-03 · 📝 [티스토리에서 보기](https://dongseodong.tistory.com/101)

![대표 이미지](assets/2026-12-03-spring-boot-november-2026-security-advisories.png)

Spring Boot를 쓰는 서비스라면 지금 버전부터 확인해야 합니다. Spring 팀이 2026년 11월 19일에 Spring Boot와 Spring Framework 보안 공지를 한꺼번에 공개했고, 그중 두 건은 공식 CVSS 벡터 기준 **9.1점(Critical)** 입니다. 하나는 Actuator를 쓰는 앱을 Cloud Foundry에 올리면 Spring Boot의 기본 웹 보안이 통째로 꺼지는 문제이고, 다른 하나는 경로 끝에 슬래시(/) 하나만 붙여도 보호해야 할 경로가 열릴 수 있는 문제입니다. 무엇이 문제이고, 내 프로젝트가 해당하는지, 지금 무엇을 해야 하는지 spring.io 공식 공지를 기준으로 정리했습니다.

TL;DR · 한눈에 보기

1 Spring이 **11월 19일** Spring Boot·Spring Framework 보안 공지를 공개했고, 오픈소스 수정판 **Spring Boot 4.1.3 / 4.0.10** 은 11월 20일에 나왔습니다.

2 **CVE-2026-59411** (9.1): Cloud Foundry에 배포한 서블릿 + Actuator 앱에서 기본 웹 보안이 꺼집니다. 보안 설정을 직접 정의한 앱은 해당하지 않습니다.

3 **CVE-2026-59414** (9.1): EndpointRequest·PathRequest로 만든 보안 규칙이 끝에 슬래시가 붙은 경로를 놓칠 수 있습니다. **2.7 계열까지** 영향 범위에 들어갑니다.

4 Jersey Health 경로 인증 우회(**8.2** ), Spring Framework 데이터 바인딩 제한 우회(**7.5** )도 같이 고쳐졌습니다.

5 **3.5 이하 계열의 수정판은 상용(Enterprise) 지원 전용** 입니다. 오픈소스로 쓰고 있다면 4.0.10 / 4.1.3으로 올리거나 공식 완화책을 적용해야 합니다.

목차

[1. 무슨 일이 있었나](#s1)

[2. 공지 한 표로 보기](#s2)

[3. CVE-2026-59411 — Cloud Foundry에서 기본 보안이 꺼지는 문제](#s3)

[4. CVE-2026-59414 — 끝에 붙은 슬래시 하나로 열리는 경로](#s4)

[5. 같이 고쳐진 Jersey Health 우회와 데이터 바인딩 우회](#s5)

[6. 지금 해야 할 일](#s6)

[정리](#s-sum)

[자주 묻는 질문](#s-faq)

[참고 링크](#s-ref)

## 1. 무슨 일이 있었나

Spring 팀은 보안 공지를 spring.io/security에 CVE 단위로 올립니다. 이번에는 11월 19일 하루에 Spring Boot와 Spring Framework 공지가 함께 올라왔고, 다음 날 오픈소스 수정판이 배포됐습니다.

| 날짜       | 무슨 일                | 내용                                                                                                             |
|------------|------------------------|------------------------------------------------------------------------------------------------------------------|
| 2026-11-19 | 보안 공지 공개         | Spring Boot 공지(CVE-2026-59411, 59414, 59378, 59410, 59412)와 Spring Framework 공지(CVE-2026-59374, 59419) 게시 |
| 2026-11-19 | Spring Boot 4.2.0 공개 | 새 마이너 버전. 위 공지들의 영향 버전 목록에는 4.2가 들어 있지 않습니다                                          |
| 2026-11-20 | 오픈소스 수정판        | Spring Boot **4.1.3** , **4.0.10** 배포. 두 버전 모두 Spring Framework **7.0.11** 을 함께 가져옵니다             |
| 2026-11-26 | 상용 수정판 추가       | CVE-2026-59414 공지에 3.5.18, 3.4.19, 2.7.36(상용 지원 전용) 아티팩트 반영 이력 추가                             |

Spring Boot 4.1.3과 4.0.10이 관리하는 Spring Framework 버전은 Maven Central의 `spring-boot-dependencies` POM에서 확인했습니다. 두 버전 모두 `spring-framework.version`이 **7.0.11** 로 잡혀 있어서, Boot만 올리면 Framework 쪽 수정도 같이 들어옵니다.

악용 여부

spring.io 공지에는 실제 공격에 쓰였다는 내용이 없습니다. 다만 두 Critical 건은 공식 벡터가 **네트워크 공격, 낮은 복잡도, 인증 불필요, 사용자 개입 불필요** (AV:N/AC:L/PR:N/UI:N)로 되어 있어, 해당 조건의 앱은 외부에서 바로 시도할 수 있는 유형입니다.

[출처 · spring.io 보안 공지 ↗](https://spring.io/security) [출처 · Spring Boot 4.1.3 릴리스 ↗](https://spring.io/blog/2026/11/20/spring-boot-4-1-3-available-now/)

## 2. 공지 한 표로 보기

spring.io 공지 페이지는 심각도 등급만 적고 숫자 점수는 따로 적지 않습니다. 아래 점수는 각 공지에 연결된 공식 CVSS 3.1 벡터로 계산한 값입니다. 수정 버전은 **오픈소스(OSS)** 만 적었습니다.

| CVE            | 대상      | 내용                                                              | CVSS | 영향 범위                                                         | 오픈소스 수정판 |
|----------------|-----------|-------------------------------------------------------------------|------|-------------------------------------------------------------------|-----------------|
| CVE-2026-59411 | Boot      | Cloud Foundry 자동 설정이 기본 서블릿 보안을 끔                   | 9.1  | 4.1.0~4.1.2, 4.0.0~4.0.9, 3.5.0~3.5.17                            | 4.1.3, 4.0.10   |
| CVE-2026-59414 | Boot      | EndpointRequest·PathRequest의 경로 정규화 불일치로 인가 우회      | 9.1  | 4.1.0~4.1.2, 4.0.0~4.0.9, 3.5.0~3.5.17, 3.0.0~3.4.18, 2.7.35 이하 | 4.1.3, 4.0.10   |
| CVE-2026-59378 | Boot      | Jersey 환경에서 Actuator Health 경로 아래 리소스 인증 우회        | 8.2  | 4.1.0~4.1.2, 4.0.0~4.0.9, 3.5.0~3.5.17, 3.0.0~3.4.18              | 4.1.3, 4.0.10   |
| CVE-2026-59374 | Framework | 데이터 바인딩 허용·차단 필드 제한이 중첩·Map·List 속성에서 우회됨 | 7.5  | 7.0.0~7.0.10, 6.2.0~6.2.20, 6.1.x, 6.0.x, 5.3.x, 5.2.26 이하      | 7.0.11          |
| CVE-2026-59410 | Boot      | JDK HttpClient 사용 시 리다이렉트 대상에 InetAddressFilter 미적용 | 6.8  | 4.1.0~4.1.2                                                       | 4.1.3           |
| CVE-2026-59419 | Framework | HTTP 클라이언트 관측(메트릭)으로 인한 서비스 거부                 | 5.9  | 7.0.0~7.0.10, 6.2.x, 6.1.x, 6.0.x                                 | 7.0.11          |
| CVE-2026-59412 | Boot      | InetAddressFilter의 '0비트' 마스크가 IPv4·IPv6를 모두 매칭        | 5.3  | 4.1.0~4.1.2                                                       | 4.1.3           |

3.5 이하는 오픈소스 수정판이 없습니다

공지마다 3.5.18, 3.4.19, 2.7.36, Spring Framework 6.2.21 같은 수정판이 적혀 있지만, 전부 **Enterprise Support Only** 로 표기되어 있습니다. Maven Central에서 받아 쓰는 오픈소스 사용자가 바로 올릴 수 있는 버전은 **Spring Boot 4.0.10 / 4.1.3** , **Spring Framework 7.0.11** 뿐입니다. 3.x를 쓰고 있다면 4.x로 옮기거나, 아래 6장의 완화책을 먼저 적용해야 합니다.

왜 중요할까

Spring Boot는 자바 백엔드에서 가장 널리 쓰이는 프레임워크 가운데 하나입니다. 두 Critical 건은 모두 "보안 설정은 해 뒀다"고 믿는 지점, 즉 기본 보안 설정과 경로 기반 보안 규칙에서 생긴 구멍이라 코드만 보고는 알아채기 어렵습니다. 특히 CVE-2026-59414는 2.7 계열까지 걸쳐 있어 오래된 사내 시스템도 점검 대상입니다.

[출처 · CVE-2026-59411 ↗](https://spring.io/security/cve-2026-59411/) [출처 · CVE-2026-59414 ↗](https://spring.io/security/cve-2026-59414/) [출처 · CVE-2026-59374 ↗](https://spring.io/security/cve-2026-59374/)

## 3. CVE-2026-59411 — Cloud Foundry에서 기본 보안이 꺼지는 문제

Spring Boot는 Spring Security가 클래스패스에 있고 개발자가 보안 설정을 따로 만들지 않으면 **기본 웹 보안** 을 자동으로 켭니다. 모든 요청에 인증을 요구하는 그 기본 설정입니다. 공식 공지에 따르면 **서블릿 기반 앱이 Actuator를 쓰고 Cloud Foundry에 배포되면** 이 기본 웹 보안이 꺼집니다. Cloud Foundry 지원을 위한 자동 설정이 기본 보안 설정과 엉키면서 생긴 문제입니다.

1\. 서블릿 앱

Spring MVC 등 서블릿 기반 (WebFlux 리액티브 앱은 해당 없음)

2\. Actuator 사용

spring-boot-starter-actuator 의존성

3\. Cloud Foundry 배포

Cloud Foundry 환경에서 실행

4\. 기본 보안에 의존

SecurityFilterChain 등을 직접 정의하지 않음

5\. 결과

기본 웹 보안이 꺼져 인증 없이 접근될 수 있음

네 조건이 모두 맞아야 성립합니다. 반대로 말하면 **리액티브(WebFlux) 앱** 이나 **보안 설정을 직접 정의한 서블릿 앱** 은 공지에서 명시적으로 영향이 없다고 적혀 있습니다. Cloud Foundry를 쓰지 않는 환경(일반 VM, 쿠버네티스 등)도 이 건의 조건에는 들지 않습니다.

공식 완화책

업그레이드할 수 없는 앱은 **보안 설정을 직접 정의** 하라는 것이 공지의 권고입니다. 기본 설정에 기대지 않고 SecurityFilterChain 빈을 하나 만들어 두면 이 건의 조건에서 벗어납니다. 예시는 6장에 있습니다.

[출처 · spring.io CVE-2026-59411 ↗](https://spring.io/security/cve-2026-59411/)

## 4. CVE-2026-59414 — 끝에 붙은 슬래시 하나로 열리는 경로

Spring Boot는 보안 규칙을 쓰기 쉽게 두 가지 요청 매처를 제공합니다. `EndpointRequest`는 Actuator 엔드포인트(/actuator/env, /actuator/heapdump 등)를, `PathRequest`는 정적 리소스나 H2 콘솔 같은 공통 경로를 가리킵니다. 공지에 따르면 이 매처들이 **끝에 슬래시가 붙은 경로** 를 제대로 처리하지 못할 수 있고, 그 결과 보호해야 할 경로가 의도치 않게 열릴 수 있습니다.

| 요청 경로          | 보안 규칙이 보는 경로          | 실제로 처리되는 곳                   |
|--------------------|--------------------------------|--------------------------------------|
| /actuator/env      | 규칙과 일치 → 인증 요구        | env 엔드포인트                       |
| /actuator/env**/** | 규칙과 불일치로 판단될 수 있음 | 같은 env 엔드포인트로 처리될 수 있음 |

위 표는 공지가 설명하는 "경로 정규화 불일치"를 이해하기 쉽게 그린 개념도입니다. 보안 규칙이 보는 경로와 실제 요청이 도착하는 곳이 한 글자 차이로 어긋나는 것이 핵심입니다. 실제로 어떤 경로가 열리는지는 앱의 규칙 구성에 따라 다르기 때문에, 6장의 점검 명령으로 직접 확인하는 것이 확실합니다.

이 건이 특히 무거운 이유는 영향 범위입니다. 4.1, 4.0, 3.5뿐 아니라 **3.0~3.4와 2.7.35 이하** 까지 들어갑니다. 공지는 업그레이드 외에 별도 완화책을 적지 않았고 "추가 조치는 필요 없다"고만 적었습니다. 그래서 오픈소스 3.x / 2.7 사용자는 4.x로 옮기기 전까지 규칙을 스스로 보강해야 합니다.

[출처 · spring.io CVE-2026-59414 ↗](https://spring.io/security/cve-2026-59414/)

## 5. 같이 고쳐진 Jersey Health 우회와 데이터 바인딩 우회

### CVE-2026-59378 (8.2) — Jersey에서 Health 경로 아래 리소스의 인증 우회

Spring MVC나 WebFlux가 아니라 **Jersey** (spring-boot-starter-jersey)로 REST API를 만든 앱에서만 성립합니다. 공지가 적은 조건은 다섯 가지이고, 모두 맞아야 합니다.

| 조건             | 내용                                                                                                                                                                                               |
|------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 웹 스택          | Jersey 사용 (MVC·WebFlux 아님)                                                                                                                                                                     |
| Actuator         | 클래스패스에 Actuator가 있음                                                                                                                                                                       |
| 보안 설정        | Spring Security 기본 설정을 그대로 씀                                                                                                                                                              |
| 경로 겹침        | Health 엔드포인트가 앱의 JAX-RS 리소스와 같은 경로에 노출됨 (예: management.endpoint.health.probes.add-additional-paths=true, Health 그룹의 additional-path, management.endpoints.web.base-path=/) |
| 인증 필요 리소스 | 그 경로의 리소스가 인증을 요구함                                                                                                                                                                   |

공지는 이런 구성이 운영 환경에서는 드물다고 적었습니다. 완화책은 **Health 경로(/health/\*\*, /livez, /readyz 등) 아래에 JAX-RS @Path 리소스를 두지 않는 것** 입니다.

### CVE-2026-59374 (7.5) — 데이터 바인딩 필드 제한이 중첩 속성에서 뚫리는 문제

Spring MVC는 요청 파라미터를 객체에 자동으로 채워 줍니다. 이때 민감한 필드(예: `role`, `admin`)를 막으려고 `DataBinder`의 `setDisallowedFields`나 `setAllowedFields`를 쓰는 경우가 있습니다. 공지에 따르면 이 제한이 **중첩 속성, Map 키 속성, List 인덱스 속성** 에서는 우회될 수 있어, 막아 둔 필드를 공격자가 써넣을 수 있습니다.

공지가 적은 성립 조건은 사용자 요청 파라미터를 객체에 바인딩하고, 정확한 이름의 disallowedFields(또는 느슨한 allowedFields)로 제한하며, 와일드카드 패턴이나 더 엄격한 allowedFields를 쓰지 않는 경우입니다. Spring Framework 7.0.11이 오픈소스 수정판이고, Spring Boot 4.1.3 / 4.0.10으로 올리면 함께 들어옵니다.

### 나머지 세 건

**CVE-2026-59410** 과 **CVE-2026-59412** 는 Spring Boot 4.1에서 새로 생긴 `InetAddressFilter`(HTTP 클라이언트가 내부망 주소로 나가지 못하게 막는 필터)의 문제라 **4.1.0~4.1.2만** 해당합니다. JDK HttpClient를 쓰면 리다이렉트 대상에는 필터가 적용되지 않아 302 응답으로 내부 주소 응답을 받아 올 수 있고(59410, 공식 완화책은 다른 HTTP 클라이언트로 바꾸기), 0비트 마스크가 IPv4와 IPv6를 모두 매칭합니다(59412). **CVE-2026-59419** 는 HTTP 메서드를 외부 입력으로 정하는 앱에서 메서드마다 새 메트릭이 생겨 메모리를 고갈시킬 수 있는 문제입니다.

[출처 · CVE-2026-59378 ↗](https://spring.io/security/cve-2026-59378/) [출처 · CVE-2026-59374 ↗](https://spring.io/security/cve-2026-59374/) [출처 · CVE-2026-59410 ↗](https://spring.io/security/cve-2026-59410/) [출처 · CVE-2026-59412 ↗](https://spring.io/security/cve-2026-59412/) [출처 · CVE-2026-59419 ↗](https://spring.io/security/cve-2026-59419/)

## 6. 지금 해야 할 일

### 1단계 — 내 프로젝트의 Spring Boot·Framework 버전 확인

▶ Maven / Gradle 에서 실제로 해석된 버전 보기

```
# Maven: spring-boot, spring-core 가 실제로 몇 버전으로 들어오는지 확인
./mvnw dependency:tree -Dincludes=org.springframework.boot:spring-boot,org.springframework:spring-core

# Gradle
./gradlew dependencyInsight --dependency spring-boot --configuration runtimeClasspath
./gradlew dependencyInsight --dependency spring-core --configuration runtimeClasspath

# 이미 빌드된 jar 라면 BOOT-INF/lib 안의 파일 이름으로 확인
unzip -l app.jar | grep -E "spring-(boot|core)-[0-9]"
```

### 2단계 — 오픈소스 수정판으로 올리기

▶ Maven: 부모 POM 버전 올리기

```
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <!-- 4.1.x 사용 중이면 4.1.3, 4.0.x 사용 중이면 4.0.10 -->
    <version>4.1.3</version>
</parent>

<!-- spring-framework.version 을 직접 고정해 두었다면 7.0.11 이상인지 확인 -->
<properties>
    <spring-framework.version>7.0.11</spring-framework.version>
</properties>
```

▶ Gradle (Kotlin DSL)

```
plugins {
    id("org.springframework.boot") version "4.1.3"   // 또는 4.0.10
    // 나머지 플러그인은 기존 설정 그대로
}

// Framework 버전을 따로 고정해 둔 경우에만 필요
extra["spring-framework.version"] = "7.0.11"
```

버전을 올린 뒤

4.1.3과 4.0.10은 같은 계열 안의 패치 릴리스라 큰 변경은 없지만, 테스트는 꼭 돌려야 합니다. CVE-2026-59414 수정은 경로 매칭 방식을 바꾸는 것이라, 끝 슬래시에 기대던 규칙이 있었다면 동작이 달라질 수 있습니다.

### 3단계 — 바로 올릴 수 없다면: 보안 설정을 직접 정의하기 (CVE-2026-59411)

▶ 기본 보안에 기대지 않는 SecurityFilterChain 예시

```
@Configuration
@EnableWebSecurity
public class SecurityConfig {

    @Bean
    SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
            .authorizeHttpRequests(auth -> auth
                // 공개해도 되는 Actuator 엔드포인트만 명시적으로 허용
                .requestMatchers(EndpointRequest.to(HealthEndpoint.class)).permitAll()
                // 나머지 Actuator 는 관리자만
                .requestMatchers(EndpointRequest.toAnyEndpoint()).hasRole("ADMIN")
                // 그 밖의 모든 요청은 인증 필요
                .anyRequest().authenticated())
            .httpBasic(Customizer.withDefaults());
        return http.build();
    }
}
```

공지는 "보안 설정을 직접 정의한 서블릿 앱은 해당하지 않는다"고 적었으므로, 이렇게 SecurityFilterChain을 직접 두는 것이 59411의 완화책입니다. 다만 위 예시도 `EndpointRequest`를 쓰기 때문에 **59414(끝 슬래시)는 업그레이드 전까지 남아 있습니다** . 그래서 다음 단계의 노출 최소화를 함께 하는 것이 좋습니다.

### 4단계 — Actuator 노출 줄이기와 끝 슬래시 점검

▶ application.yml: 꼭 필요한 엔드포인트만 웹에 노출

```
management:
  endpoints:
    web:
      exposure:
        include: health,info      # env, heapdump, beans 등은 웹에 노출하지 않기
  server:
    port: 9001                    # 관리용 포트를 분리해 외부 방화벽에서 막기
  endpoint:
    health:
      show-details: never
```

▶ 끝 슬래시를 붙였을 때 응답이 달라지는지 확인 (인증 없이 요청)

```
BASE=https://내-서비스-주소
for p in /actuator/env /actuator/beans /actuator/heapdump /h2-console; do
  a=$(curl -s -o /dev/null -w "%{http_code}" "$BASE$p")
  b=$(curl -s -o /dev/null -w "%{http_code}" "$BASE$p/")
  echo "$p -> $a   |   $p/ -> $b"
done
# 슬래시 없는 쪽이 401/403 인데 슬래시 붙인 쪽이 200 이면 즉시 조치가 필요합니다.
```

▶ Jersey 사용 시: Health 추가 경로 설정 확인 (CVE-2026-59378)

```
# 아래 설정이 켜져 있고, 같은 경로에 JAX-RS @Path 리소스가 있는지 확인
grep -rnE "add-additional-paths|additional-path|endpoints.web.base-path" src/main/resources/
grep -rnE '@Path\("/(health|livez|readyz)' src/main/java/
```

왜 중요할까

업그레이드가 가장 확실한 해결책이지만, 운영 중인 서비스는 당장 배포하기 어려운 경우가 많습니다. 그럴 때 Actuator를 외부에 최소한으로만 노출하고 관리 포트를 분리해 두면, 이번 같은 경로 우회 문제가 다시 나와도 피해 범위가 크게 줄어듭니다.

## 정리

**공지:** 2026년 11월 19일 spring.io 보안 공지, 오픈소스 수정판 Spring Boot 4.1.3 / 4.0.10은 11월 20일 배포

**Critical 두 건:** Cloud Foundry에서 기본 보안이 꺼지는 CVE-2026-59411(9.1), 끝 슬래시로 경로 규칙이 우회되는 CVE-2026-59414(9.1)

**같이 고쳐진 것:** Jersey Health 경로 인증 우회 CVE-2026-59378(8.2), 데이터 바인딩 제한 우회 CVE-2026-59374(7.5) 등

**주의:** 3.5 이하 계열의 수정판은 상용 지원 전용이라, 오픈소스 사용자는 4.x로 옮기거나 완화책을 먼저 적용해야 합니다

✦ 지금 해볼 것

☐ dependency:tree / dependencyInsight 로 Spring Boot·spring-core 실제 버전 확인하기

☐ 4.1.x → 4.1.3, 4.0.x → 4.0.10 으로 올리고 테스트 돌리기

☐ Cloud Foundry + Actuator + 기본 보안 조합이면 SecurityFilterChain 직접 정의하기

☐ Actuator 웹 노출을 health, info 정도로 줄이고 관리 포트 분리하기

☐ /actuator/env 와 /actuator/env/ 응답 코드를 비교해 끝 슬래시 우회 점검하기

## 자주 묻는 질문

### Q. Cloud Foundry를 안 쓰면 안전한가요?

CVE-2026-59411은 Cloud Foundry 배포가 조건이라 해당하지 않습니다. 하지만 같은 9.1점인 CVE-2026-59414는 배포 환경과 상관없이 EndpointRequest나 PathRequest로 보안 규칙을 만든 앱이면 해당할 수 있고, 2.7.35 이하부터 4.1.2까지 영향 범위가 넓습니다. Cloud Foundry를 쓰지 않더라도 버전 확인과 업그레이드는 필요합니다.

### Q. Spring Boot 3.5를 쓰는데 3.5.18로 올리면 되나요?

공지에 따르면 3.5.18은 상용(Enterprise) 지원 전용 수정판입니다. Maven Central에서 받아 쓰는 오픈소스 사용자가 바로 올릴 수 있는 수정판은 Spring Boot 4.0.10과 4.1.3입니다. 당장 4.x로 옮기기 어렵다면 보안 설정 직접 정의, Actuator 노출 축소, 끝 슬래시 점검 같은 완화책을 먼저 적용해야 합니다.

### Q. Spring Boot 4.2.0도 업데이트해야 하나요?

11월 19일에 나온 Spring Boot 4.2.0은 이번 공지들의 영향 버전 목록에 들어 있지 않습니다. 4.2.0이 가져오는 Spring Framework도 7.1.0으로, Framework 공지의 영향 범위(7.0.0~7.0.10 등)에 없습니다. 다만 앞으로 나오는 4.2.x 패치 릴리스는 계속 챙기는 것이 좋습니다.

## 참고 링크

- [spring.io 보안 공지 목록](https://spring.io/security)
- [CVE-2026-59411 · Cloud Foundry 자동 설정이 기본 서블릿 보안을 끔](https://spring.io/security/cve-2026-59411/)
- [CVE-2026-59414 · 경로 정규화 불일치로 인한 인가 우회](https://spring.io/security/cve-2026-59414/)
- [CVE-2026-59378 · Jersey에서 Actuator Health 경로 인증 우회](https://spring.io/security/cve-2026-59378/)
- [CVE-2026-59374 · Spring Framework 데이터 바인딩 우회](https://spring.io/security/cve-2026-59374/)
- [CVE-2026-59410 · 리다이렉트 대상에 InetAddressFilter 미적용](https://spring.io/security/cve-2026-59410/)
- [CVE-2026-59412 · InetAddressFilter 0비트 마스크](https://spring.io/security/cve-2026-59412/)
- [CVE-2026-59419 · HTTP 클라이언트 관측 서비스 거부](https://spring.io/security/cve-2026-59419/)
- [Spring Boot 4.1.3 릴리스 (2026-11-20)](https://spring.io/blog/2026/11/20/spring-boot-4-1-3-available-now/)
- [Spring Boot 4.0.10 릴리스 (2026-11-20)](https://spring.io/blog/2026/11/20/spring-boot-4-0-10-available-now)

이 글은 AI(Claude)로 자료를 조사하고 정리했으며, 내용은 본문의 1차 출처 링크로 확인할 수 있습니다.

---

`#개발이슈` `#SpringBoot` `#스프링부트` `#SpringFramework` `#SpringSecurity` `#Actuator` `#CVE` `#보안패치` `#인증우회` `#자바`
