---
title: "Prometheus와 Grafana로 서버 모니터링 대시보드 만들기 - Docker Compose 실습과 PromQL 기초, 부하 테스트 함께 보기"
date: 2026-12-03
category: "Computer Science"
tistory: https://dongseodong.tistory.com/103
tags: ["Prometheus", "Grafana", "서버모니터링", "PromQL", "DockerCompose", "SpringBoot", "NodeExporter", "대시보드", "부하테스트", "ComputerScience"]
cover: assets/2026-12-03-prometheus-grafana-monitoring.png
---
# Prometheus와 Grafana로 서버 모니터링 대시보드 만들기 - Docker Compose 실습과 PromQL 기초, 부하 테스트 함께 보기

> 💻 **Computer Science** · 2026-12-03 · 📝 [티스토리에서 보기](https://dongseodong.tistory.com/103)

![대표 이미지](assets/2026-12-03-prometheus-grafana-monitoring.png)

부하 테스트를 돌리면 JMeter는 "몇 명부터 느려졌다"는 사실을 알려 줍니다. 그런데 **왜** 느려졌는지는 알려 주지 않습니다. 그 순간 서버의 CPU가 가득 찼는지, DB 커넥션이 모자랐는지, 스레드가 다 찼는지는 서버 안을 들여다봐야 알 수 있습니다. 운영 중인 서비스도 마찬가지입니다. 사용자가 "느려요"라고 말하기 전에 먼저 알아채려면, 서버 상태를 계속 기록하고 한눈에 볼 수 있어야 합니다.

이 글에서는 이 일을 하는 가장 대중적인 오픈소스 조합인 **Prometheus** (지표 수집·저장)와 **Grafana** (시각화)를 다룹니다. 동작 원리를 먼저 정리하고, Docker Compose로 둘을 띄운 뒤, Spring Boot 앱과 서버 자원 지표를 모아 **부하 테스트를 실시간으로 지켜보는 대시보드** 까지 만들어 봅니다. 부하 테스트 개념과 JMeter 실습은 이전 글에서 다뤘습니다.

✦ 먼저 읽으면 좋은 글

[부하 테스트 입문 - TPS·응답 시간·백분위수 개념부터 JMeter 실습으로 병목 찾는 법까지](https://dongseodong.tistory.com/102)

TL;DR · 한눈에 보기

1 **Prometheus** 는 서버와 앱이 노출한 지표를 주기적으로 **직접 가져가서** (Pull) 시계열 DB에 저장하고, **Grafana** 는 그 데이터에 PromQL로 질문해 그래프로 보여 줍니다.

2 Spring Boot는 Actuator와 Micrometer로 `/actuator/prometheus`를, 서버 자원은 **node_exporter** 로 노출합니다. Docker Compose 파일 하나로 전체를 띄울 수 있습니다.

3 대시보드는 **RED** (요청 수·에러율·응답 시간)와 **USE** (자원 사용률·포화도)로 구성하고, 부하 테스트와 같은 시간축에서 보면 병목이 바로 보입니다.

목차

[1. 모니터링은 왜 필요하고 무엇을 보나](#s1)

[2. Prometheus는 어떻게 동작하나](#s2)

[3. Docker Compose로 Prometheus와 Grafana 띄우기](#s3)

[4. Spring Boot 앱 지표 노출하기](#s4)

[5. PromQL 기초: 대시보드에 쓸 쿼리 7개](#s5)

[6. Grafana 대시보드 만들기](#s6)

[7. 부하 테스트와 대시보드 함께 보기](#s7)

## 01 모니터링은 왜 필요하고 무엇을 보나

**한 줄 답:** 모니터링은 시스템 상태를 계속 기록해 두고, 문제가 생기면 **언제, 어디서, 얼마나** 나빠졌는지 바로 볼 수 있게 하는 일입니다. 서버를 들여다보는 창은 크게 메트릭, 로그, 트레이스 세 가지입니다.

![그림 6](assets/2026-12-03-prometheus-grafana-monitoring-fig6.png)

메트릭·로그·트레이스는 각각 다른 질문에 답합니다. 이 글의 주제는 메트릭입니다

세 가지는 경쟁 관계가 아니라 순서대로 쓰는 도구입니다. 먼저 **메트릭** 으로 "5분 전부터 에러율이 올랐다"는 것을 알아채고, **트레이스** 로 "주문 API의 DB 구간이 느리다"를 좁히고, **로그** 로 "어떤 쿼리가 어떤 에러를 냈는지"를 확인합니다. 메트릭은 숫자만 저장하므로 가볍고 오래 보관할 수 있어서, 대부분의 모니터링은 메트릭에서 시작합니다.

### 무엇을 봐야 할까: RED와 USE

지표는 수천 개를 모을 수 있지만, 처음부터 다 볼 필요는 없습니다. 업계에서 널리 쓰는 두 가지 기준이 있습니다.

| 방법 | 대상                          | 보는 지표                                                                 | 답하는 질문                          |
|------|-------------------------------|---------------------------------------------------------------------------|--------------------------------------|
| RED  | 서비스(API)                   | **R** ate 초당 요청 수, **E** rrors 에러율, **D** uration 응답 시간       | 사용자가 느끼는 서비스 상태는 어떤가 |
| USE  | 자원(CPU, 메모리, 디스크, 풀) | **U** tilization 사용률, **S** aturation 포화도(대기열), **E** rrors 에러 | 어떤 자원이 한계에 닿았나            |

RED는 "증상", USE는 "원인"을 보여 줍니다. 이전 글의 표현으로 바꾸면, RED 그래프에서 TPS가 꺾이고 응답 시간이 오르는 순간을 찾고, 같은 시각의 USE 그래프에서 가득 찬 자원을 찾는 것이 병목 분석입니다.

## 02 Prometheus는 어떻게 동작하나

**한 줄 답:** 앱과 Exporter가 HTTP 주소에 현재 지표 값을 텍스트로 걸어 두면, Prometheus가 정해진 주기(보통 15초)마다 그 주소를 찾아가 값을 읽어 와(scrape) 시계열 DB에 저장합니다.

![그림 7](assets/2026-12-03-prometheus-grafana-monitoring-fig7.png)

Prometheus의 기본 구조. 화살표 방향처럼 Prometheus가 대상을 찾아가 가져옵니다

| 구성 요소             | 역할                                                                                                                | 기본 포트          |
|-----------------------|---------------------------------------------------------------------------------------------------------------------|--------------------|
| Prometheus 서버       | 대상 목록을 주기적으로 scrape하고, 시계열 DB(TSDB)에 저장하고, PromQL 질의에 답합니다. 기본 보관 기간은 15일입니다. | 9090               |
| Exporter              | 지표를 직접 내보내지 못하는 대상(OS, MySQL, Redis 등)의 상태를 Prometheus 형식으로 바꿔 노출합니다.                 | node_exporter 9100 |
| 클라이언트 라이브러리 | 앱 코드 안에서 지표를 만들어 노출합니다. Java·Spring은 Micrometer를 씁니다.                                         | 앱 포트            |
| Alertmanager          | Prometheus의 경보 규칙이 발동하면 묶고, 중복을 줄여 메일·슬랙 등으로 보냅니다.                                      | 9093               |
| Grafana               | Prometheus를 데이터 소스로 연결해 대시보드를 그립니다. Prometheus와 별개 프로젝트입니다.                            | 3000               |

### Pull 방식의 장점

대부분의 앱 로그 수집기는 앱이 데이터를 밀어 넣는 Push 방식인데, Prometheus는 반대로 당겨 가는 Pull 방식입니다. 이렇게 하면 앱은 수집 서버가 어디 있는지 몰라도 되고, **대상이 죽으면 scrape가 실패하는 것만으로 바로 알 수 있습니다** (`up` 지표가 0이 됩니다). 브라우저로 `/metrics` 주소를 열어 보면 지금 어떤 값이 나가고 있는지 사람이 직접 확인할 수도 있습니다. 배치 작업처럼 금방 끝나 버려서 가져갈 틈이 없는 대상은 Pushgateway를 거쳐 보냅니다.

▶ /metrics 주소를 열면 보이는 텍스트 (일부)

```
# HELP http_server_requests_seconds Duration of HTTP server request handling
# TYPE http_server_requests_seconds summary
http_server_requests_seconds_count{method="GET",status="200",uri="/api/slow"} 18234
http_server_requests_seconds_sum{method="GET",status="200",uri="/api/slow"} 1843.27
# TYPE node_load1 gauge
node_load1 0.42
```

지표 하나는 **이름 + 레이블** 로 구분됩니다. 위의 `{method="GET",status="200",uri="/api/slow"}`가 레이블이고, 레이블 조합 하나하나가 별도의 시계열이 됩니다. 그래서 사용자 ID나 요청 ID처럼 값의 종류가 무한히 많은 것을 레이블에 넣으면 시계열이 폭발해 Prometheus가 느려집니다. 레이블에는 HTTP 메서드, 상태 코드, URI 패턴처럼 종류가 한정된 값만 넣는 것이 원칙입니다.

### 네 가지 지표 타입

| 타입      | 특징                                                                                   | 예시                                               | 보통 함께 쓰는 함수       |
|-----------|----------------------------------------------------------------------------------------|----------------------------------------------------|---------------------------|
| Counter   | 계속 늘어나기만 합니다. 재시작하면 0부터 다시 셉니다.                                  | 누적 요청 수, 누적 에러 수                         | `rate()`, `increase()`    |
| Gauge     | 오르내리는 현재 값입니다.                                                              | 메모리 사용량, 활성 커넥션 수, 대기 중인 스레드 수 | 그대로, `avg_over_time()` |
| Histogram | 값을 구간(bucket)별로 세어 둡니다. 서버들의 값을 합쳐서 백분위수를 계산할 수 있습니다. | 응답 시간 분포                                     | `histogram_quantile()`    |
| Summary   | 앱이 백분위수를 직접 계산해 내보냅니다. 여러 서버 값을 합칠 수 없습니다.               | 단일 인스턴스의 응답 시간 분위수                   | 그대로                    |

![그림 8](assets/2026-12-03-prometheus-grafana-monitoring-fig8.png)

Counter 원래 값은 계속 쌓이기만 해서 읽기 어렵습니다. rate()로 바꿔야 '지금 초당 몇 건인가'가 보입니다 (예시 데이터)

## 03 Docker Compose로 Prometheus와 Grafana 띄우기

**한 줄 답:** `docker-compose.yml`, `prometheus.yml`, Grafana 데이터 소스 설정 파일 세 개만 있으면, `docker compose up -d` 한 줄로 수집부터 시각화까지 준비됩니다.

### 1단계: 폴더 구조

▶ monitoring 폴더 구조

```
monitoring/
├── docker-compose.yml
├── prometheus/
│   └── prometheus.yml
└── grafana/
    └── provisioning/
        └── datasources/
            └── prometheus.yml
```

### 2단계: docker-compose.yml

이 글을 쓰는 시점(2026년 12월) 기준으로 Prometheus는 3.x, Grafana는 13.x가 최신 계열입니다. 아래 예시는 Prometheus 장기 지원(LTS) 버전인 3.13.0을 고정했고, Grafana는 최신 이미지를 씁니다. 실제 운영에서는 둘 다 버전을 고정해 두는 것이 좋습니다.

▶ docker-compose.yml

```
services:
  prometheus:
    image: prom/prometheus:v3.13.0
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prometheus-data:/prometheus
    extra_hosts:
      - "host.docker.internal:host-gateway"   # 리눅스에서 호스트의 앱(8080)에 접근하기 위해 필요

  node-exporter:
    image: prom/node-exporter:latest
    ports:
      - "9100:9100"

  grafana:
    image: grafana/grafana:latest            # 운영에서는 13.x 등으로 버전 고정 권장
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=change-me  # 기본 admin/admin 대신 초기 비밀번호 지정
    volumes:
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - grafana-data:/var/lib/grafana
    depends_on:
      - prometheus

volumes:
  prometheus-data:
  grafana-data:
```

### 3단계: prometheus.yml (무엇을, 얼마나 자주 가져올지)

▶ prometheus/prometheus.yml

```
global:
  scrape_interval: 15s       # 15초마다 가져오기 (지정하지 않으면 기본값은 1분)
  evaluation_interval: 15s   # 경보 규칙 평가 주기

scrape_configs:
  - job_name: prometheus     # Prometheus 자기 자신
    static_configs:
      - targets: ["localhost:9090"]

  - job_name: node           # 서버 자원 (CPU, 메모리, 디스크, 네트워크)
    static_configs:
      - targets: ["node-exporter:9100"]

  - job_name: spring-app     # 호스트에서 실행 중인 Spring Boot 앱
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ["host.docker.internal:8080"]
```

### 4단계: Grafana 데이터 소스 자동 등록

Grafana는 `/etc/grafana/provisioning` 폴더의 YAML 파일을 읽어 시작할 때 데이터 소스와 대시보드를 자동으로 등록합니다. 화면에서 손으로 등록해도 되지만, 파일로 두면 다른 환경에서도 똑같이 재현할 수 있습니다.

▶ grafana/provisioning/datasources/prometheus.yml

```
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090   # 같은 Compose 네트워크 안의 서비스 이름으로 접근
    isDefault: true
```

▶ 실행과 확인

```
cd monitoring
docker compose up -d

# Prometheus: http://localhost:9090  → Status > Target health 에서 모든 대상이 UP인지 확인
# Grafana:    http://localhost:3000  → admin / (위에서 지정한 비밀번호)로 로그인
```

알아둘 점: macOS·Windows의 node_exporter

Docker Desktop(macOS·Windows)에서 컨테이너로 띄운 node_exporter는 내 노트북이 아니라 Docker가 쓰는 가상 머신의 CPU·메모리를 보여 줍니다. 실습 흐름을 익히는 데는 문제없지만, 실제 서버의 자원을 보려면 리눅스 서버에 node_exporter를 직접 설치해 띄웁니다.

## 04 Spring Boot 앱 지표 노출하기

**한 줄 답:** Actuator와 `micrometer-registry-prometheus` 의존성을 넣고, `prometheus` 엔드포인트를 열어 주면 `/actuator/prometheus`에서 HTTP·JVM·커넥션 풀 지표가 자동으로 나옵니다.

▶ build.gradle (Spring Boot 3.x)

```
dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-actuator'
    runtimeOnly 'io.micrometer:micrometer-registry-prometheus'
}
```

▶ application.yml

```
management:
  endpoints:
    web:
      exposure:
        include: health, prometheus   # 필요한 엔드포인트만 엽니다
  metrics:
    distribution:
      percentiles-histogram:
        http.server.requests: true    # p95·p99 계산용 bucket 지표 생성
server:
  tomcat:
    mbeanregistry:
      enabled: true                   # Tomcat 스레드 지표(tomcat_threads_*) 노출
```

앱을 실행하고 `http://localhost:8080/actuator/prometheus`를 열어 보면 수백 줄의 지표가 보입니다. 처음에 알아 두면 좋은 지표는 아래와 같습니다.

| 지표 이름                                  | 타입      | 의미                                                 |
|--------------------------------------------|-----------|------------------------------------------------------|
| `http_server_requests_seconds_count`       | Counter   | 처리한 HTTP 요청 수 (레이블: method, uri, status)    |
| `http_server_requests_seconds_bucket`      | Histogram | 응답 시간 구간별 요청 수 (위 설정을 켜야 생깁니다)   |
| `jvm_memory_used_bytes`                    | Gauge     | JVM 메모리 사용량 (영역별)                           |
| `jvm_gc_pause_seconds`                     | Timer     | GC로 멈춘 시간과 횟수                                |
| `hikaricp_connections_active` / `_pending` | Gauge     | 사용 중인 DB 커넥션 수 / 커넥션을 기다리는 스레드 수 |
| `tomcat_threads_busy_threads`              | Gauge     | 일하는 중인 Tomcat 스레드 수                         |

알아둘 점: 지표 주소는 외부에 열지 않습니다

Actuator 엔드포인트에는 내부 구조가 드러나는 정보가 많습니다. 운영에서는 `management.server.port`로 관리용 포트를 분리하고, 그 포트는 Prometheus가 있는 내부망에서만 접근하도록 막아 둡니다.

## 05 PromQL 기초: 대시보드에 쓸 쿼리 7개

**한 줄 답:** PromQL은 시계열을 고르고(**선택** ), 시간 구간의 변화율을 구하고(**rate** ), 레이블 기준으로 묶는(**sum by** ) 세 동작의 조합입니다. 아래 7개면 기본 대시보드를 만들 수 있습니다.

▶ RED: 초당 요청 수, 에러율, 응답 시간

```
# 1) 초당 요청 수 (Actuator 자체 요청은 제외)
sum(rate(http_server_requests_seconds_count{uri!~"/actuator.*"}[1m]))

# 2) 에러율 (5xx 응답 비율, 0~1)
sum(rate(http_server_requests_seconds_count{status=~"5.."}[1m]))
  / sum(rate(http_server_requests_seconds_count[1m]))

# 3) 응답 시간 p95 (초) - bucket 지표가 있어야 합니다
histogram_quantile(0.95,
  sum by (le) (rate(http_server_requests_seconds_bucket{uri!~"/actuator.*"}[1m])))

# 4) URI별 평균 응답 시간 (초)
sum by (uri) (rate(http_server_requests_seconds_sum[1m]))
  / sum by (uri) (rate(http_server_requests_seconds_count[1m]))
```

▶ USE: CPU, 메모리, 풀 포화도

```
# 5) CPU 사용률 (%) - idle이 아닌 시간의 비율
100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[1m])))

# 6) 메모리 사용률 (%)
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)

# 7) 포화도: 일하는 Tomcat 스레드 수와 DB 커넥션을 기다리는 스레드 수
tomcat_threads_busy_threads
hikaricp_connections_pending
```

| 문법                   | 뜻                                                                       |
|------------------------|--------------------------------------------------------------------------|
| `{status=~"5.."}`      | 레이블 필터. `=` 같음, `!=` 다름, `=~` 정규식 일치, `!~` 정규식 불일치   |
| `[1m]`                 | 지난 1분 구간의 값들 (범위 벡터)                                         |
| `rate()`               | Counter의 구간 평균 초당 증가량. 재시작으로 0이 된 것도 자동 보정합니다. |
| `sum by (uri)`         | uri 레이블별로 묶어 더하기. `by`를 빼면 전부 하나로 합칩니다.            |
| `histogram_quantile()` | bucket 분포에서 백분위수를 추정합니다. 반드시 `le` 레이블을 남겨 둡니다. |

rate()의 구간은 scrape 간격보다 충분히 길게

rate()는 구간 안에 값이 최소 두 개 있어야 계산됩니다. scrape 간격이 15초인데 `[15s]`로 쓰면 값이 하나뿐인 구간이 생겨 그래프가 끊깁니다. 보통 scrape 간격의 4배 이상(15초 간격이면 `[1m]`)을 씁니다. Grafana에서는 `[$__rate_interval]`이라고 쓰면 scrape 간격과 화면 해상도에 맞는 구간을 자동으로 넣어 줍니다.

## 06 Grafana 대시보드 만들기

**한 줄 답:** 처음에는 커뮤니티 대시보드를 가져와(Import) 전체 그림을 보고, 내 서비스에 맞는 핵심 패널은 직접 만듭니다.

### 방법 1: 커뮤니티 대시보드 가져오기

Grafana 공식 사이트에는 사용자들이 공유한 대시보드가 ID로 올라와 있습니다. Dashboards → New → Import에서 ID를 넣고 데이터 소스로 Prometheus를 고르면 바로 완성된 대시보드가 생깁니다.

| ID   | 이름               | 보여 주는 것                                    |
|------|--------------------|-------------------------------------------------|
| 1860 | Node Exporter Full | CPU, 메모리, 디스크, 네트워크 등 서버 자원 전체 |
| 4701 | JVM (Micrometer)   | 힙 메모리, GC, 스레드, 클래스 로딩 등 JVM 상태  |

가져온 대시보드는 패널이 수십 개라 처음 보기에는 좋지만, 장애 상황에서 빠르게 보기에는 너무 많습니다. 그래서 자기 서비스용 핵심 대시보드를 따로 만듭니다.

### 방법 2: RED 대시보드 직접 만들기

1\. 새 대시보드

Dashboards → New → New dashboard → Add visualization → 데이터 소스 Prometheus 선택

2\. 쿼리 입력

위 PromQL 1번을 넣고, 구간은 `[$__rate_interval]`로 바꿉니다. 패널 제목은 "초당 요청 수"

3\. 단위 지정

오른쪽 Standard options → Unit에서 requests/sec, 에러율은 Percent (0.0-1.0), 응답 시간은 seconds

4\. 패널 4개 배치

초당 요청 수, 에러율, p95 응답 시간, CPU 사용률을 2×2로 놓고 저장

여기에 대시보드 변수(Variables)로 `instance`를 만들어 두면, 서버가 여러 대일 때 화면 위 드롭다운으로 서버를 바꿔 가며 볼 수 있습니다. 쿼리 안에서는 `{instance="$instance"}`처럼 씁니다.

![그림 9](assets/2026-12-03-prometheus-grafana-monitoring-fig9.png)

RED 대시보드 예시. 부하가 오르는 동안 응답 시간과 에러율이 어느 시점부터 따라 오르는지가 핵심입니다

## 07 부하 테스트와 대시보드 함께 보기

**한 줄 답:** JMeter로 부하를 거는 동안 Grafana 대시보드를 같은 시간대로 열어 두면, 클라이언트가 본 결과(JMeter 리포트)와 서버가 본 결과(Grafana)를 맞춰 보며 병목을 찾을 수 있습니다.

![그림 10](assets/2026-12-03-prometheus-grafana-monitoring-fig10.png)

부하를 거는 쪽과 지켜보는 쪽을 분리하고, 두 결과를 같은 시간축에서 맞춰 봅니다

이전 글의 실습 서버(요청당 100ms, Tomcat 스레드 20개)에 Actuator 설정을 더하고, JMeter로 사용자를 10명에서 80명까지 올려 가며 대시보드를 지켜보면 이런 흐름이 보여야 합니다.

| JMeter 사용자 수 | 초당 요청 수  | p95 응답 시간 | tomcat_threads_busy_threads | CPU         |
|------------------|---------------|---------------|-----------------------------|-------------|
| 10명             | 약 100        | 약 0.1초      | 약 10                       | 낮음        |
| 20명             | 약 200        | 약 0.1초      | 20 (최대값 도달)            | 낮음        |
| 40명             | 약 200 (멈춤) | 약 0.2초      | 20 고정                     | 여전히 낮음 |
| 80명             | 약 200 (멈춤) | 약 0.4초      | 20 고정                     | 여전히 낮음 |

TPS는 멈췄는데 CPU는 한가하고, busy 스레드는 최대값에 붙어 있습니다. 이 세 가지가 동시에 보이면 병목은 CPU가 아니라 **스레드 풀과, 스레드를 오래 붙잡는 느린 작업** 이라는 결론이 나옵니다. JMeter 리포트만으로는 "느려졌다"까지만 알 수 있었던 것을, 대시보드가 "왜"까지 알려 주는 것입니다. 실제 DB를 쓰는 API라면 같은 자리에 `hikaricp_connections_pending`을 두고 커넥션 풀이 먼저 차는지 확인합니다.

### 경보 규칙 하나 걸어 두기

대시보드는 사람이 보고 있을 때만 쓸모가 있습니다. 보고 있지 않을 때를 위해 Prometheus 경보 규칙을 하나 걸어 두면 좋습니다. 아래 규칙은 5xx 에러율이 5%를 넘는 상태가 2분 이상 이어지면 경보를 냅니다.

▶ prometheus/alert-rules.yml (prometheus.yml의 rule_files에 등록)

```
groups:
  - name: api
    rules:
      - alert: HighErrorRate
        expr: |
          sum(rate(http_server_requests_seconds_count{status=~"5.."}[5m]))
            / sum(rate(http_server_requests_seconds_count[5m])) > 0.05
        for: 2m                      # 잠깐 튄 것은 무시하고 2분 이상 지속될 때만
        labels:
          severity: critical
        annotations:
          summary: "5xx 에러율이 5%를 넘었습니다"
```

경보를 실제로 메일이나 슬랙으로 받으려면 Alertmanager를 함께 띄우고 연결합니다. Grafana에도 자체 경보 기능이 있어서, 작은 규모라면 Grafana 화면에서 경보를 만드는 것도 방법입니다.

## 정리

**핵심 1.** Prometheus는 앱과 Exporter의 `/metrics`를 주기적으로 가져가 시계열로 저장하는 Pull 방식 수집기이고, Grafana는 PromQL로 그 데이터를 질의해 그리는 시각화 도구입니다.

**핵심 2.** Spring Boot는 Actuator와 Micrometer로, 서버 자원은 node_exporter로 지표를 노출합니다. Docker Compose 파일과 설정 파일 세 개면 전체 구성을 재현할 수 있습니다.

**핵심 3.** 대시보드는 RED(요청 수·에러율·응답 시간)로 증상을, USE(사용률·포화도)로 원인을 봅니다. 부하 테스트와 같은 시간축에서 보면 병목이 바로 드러납니다.

✦ 지금 해볼 것

☐ 위 Compose 파일로 Prometheus·Grafana를 띄우고 Target health에서 모든 대상이 UP인지 확인하기

☐ 대시보드 1860과 4701을 가져와 내 서버와 JVM 상태를 둘러보기

☐ 이전 글의 JMeter 실습을 다시 돌리면서, busy 스레드가 20에 붙는 순간과 p95가 오르는 순간이 같은지 확인하기

## 자주 묻는 질문

### Prometheus와 Grafana는 각각 무슨 역할을 하나요?

Prometheus는 서버와 앱이 노출한 지표를 주기적으로 가져와 시계열 데이터베이스에 저장하고, PromQL 질의와 경보 규칙을 처리하는 수집·저장 도구입니다. Grafana는 Prometheus 같은 데이터 소스에 질의해 결과를 그래프와 대시보드로 보여 주는 시각화 도구입니다. 둘은 별개 프로젝트지만 함께 쓰는 경우가 가장 많습니다.

### Prometheus는 왜 Push가 아니라 Pull 방식을 쓰나요?

Pull 방식에서는 Prometheus가 대상 목록을 직접 관리하고 찾아가 가져오므로, 앱은 수집 서버의 위치를 몰라도 되고 대상이 죽으면 scrape 실패(`up` 지표 0)로 바로 드러납니다. 또 `/metrics` 주소를 브라우저로 열어 현재 값을 사람이 직접 확인할 수 있습니다. 금방 끝나는 배치 작업처럼 가져갈 틈이 없는 대상은 Pushgateway를 거쳐 보냅니다.

### PromQL에서 rate()는 왜 써야 하나요?

요청 수 같은 Counter 지표는 계속 늘어나기만 하는 누적 값이라 그대로 그리면 오른쪽 위로 올라가는 선만 보입니다. `rate()`는 지정한 구간 동안의 초당 평균 증가량을 계산해 "지금 초당 몇 건인가"로 바꿔 주고, 앱 재시작으로 값이 0이 된 경우도 자동으로 보정합니다. 구간은 scrape 간격의 4배 이상으로 잡는 것이 일반적입니다.

## 참고 자료

[Prometheus · Overview ↗](https://prometheus.io/docs/introduction/overview/) [Prometheus · Metric types ↗](https://prometheus.io/docs/concepts/metric_types/) [Prometheus · Querying basics ↗](https://prometheus.io/docs/prometheus/latest/querying/basics/) [Prometheus · Configuration ↗](https://prometheus.io/docs/prometheus/latest/configuration/configuration/) [Prometheus 3.13.0 (LTS) 릴리스 ↗](https://github.com/prometheus/prometheus/releases/tag/v3.13.0) [Grafana · Provisioning ↗](https://grafana.com/docs/grafana/latest/administration/provisioning/) [Grafana · What's new in v13.0 ↗](https://grafana.com/docs/grafana/latest/whatsnew/whats-new-in-v13/whats-new-in-v13-0/) [Spring Boot · Actuator Metrics ↗](https://docs.spring.io/spring-boot/reference/actuator/metrics.html) [Grafana 대시보드 1860 · Node Exporter Full ↗](https://grafana.com/grafana/dashboards/1860-node-exporter-full/) [Grafana · The RED Method ↗](https://grafana.com/blog/2018/08/02/the-red-method-how-to-instrument-your-services/) [Brendan Gregg · The USE Method ↗](https://www.brendangregg.com/usemethod.html)

---

`#Prometheus` `#Grafana` `#서버모니터링` `#PromQL` `#DockerCompose` `#SpringBoot` `#NodeExporter` `#대시보드` `#부하테스트` `#ComputerScience`
