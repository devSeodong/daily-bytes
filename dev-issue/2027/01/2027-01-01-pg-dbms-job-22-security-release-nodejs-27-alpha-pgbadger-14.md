---
title: "오늘의 CS/개발 이슈 (2027.01.01) - 작업 스케줄러 안에서 SET ROLE이 막힌 이유, pg_dbms_job 2.2"
date: 2027-01-01
category: "개발 이슈"
tistory: https://dongseodong.tistory.com/195
tags: ["개발이슈", "PostgreSQL", "pg_dbms_job", "보안릴리스", "SETROLE", "Nodejs", "심볼릭링크", "pgbadger", "데이터베이스", "권한관리"]
cover: assets/2027-01-01-pg-dbms-job-22-security-release-nodejs-27-alpha-pgbadger-14.png
---
# 오늘의 CS/개발 이슈 (2027.01.01) - 작업 스케줄러 안에서 SET ROLE이 막힌 이유, pg_dbms_job 2.2

> 🛠️ **개발 이슈** · 2027-01-01 · 📝 [티스토리에서 보기](https://dongseodong.tistory.com/195)

![대표 이미지](assets/2027-01-01-pg-dbms-job-22-security-release-nodejs-27-alpha-pgbadger-14.png)

<figure data-ke-mobilestyle="widthOrigin" data-origin-height="630" data-origin-width="1200">

</figure>

데이터베이스 안에서 정해진 시간에 돌아가는 작업이 있습니다. 그 작업을 등록한 사람과, 그 작업이 실제로 실행될 때의 권한이 다르면 무슨 일이 생길까요. PostgreSQL용 작업 스케줄러 pg_dbms_job이 2026년 12월 24일 2.2 버전을 보안 릴리스로 내면서, 작업 안에서 SET ROLE을 쓰지 못하게 막았습니다.

 

오늘은 이 릴리스와 함께, 12월 30일 나온 Node.js 27 알파에 들어간 심볼릭 링크 관련 수정, 그리고 12월 26일 공개된 pgbadger 14.0의 마이그레이션 주의점을 정리합니다. 버전과 날짜는 모두 공식 릴리스 노트에서 확인한 것만 적었습니다.

 

TL;DR · 한눈에 보기

1 **pg_dbms_job 2.2** 는 보안 릴리스이며, 릴리스 노트는 **2.x를 쓰는 모든 사용자가 올려야 한다** 고 적고 있습니다. 라이브러리를 바꾼 뒤 PostgreSQL을 다시 시작해야 합니다.

2 작업 안에서 **SET ROLE, RESET ROLE, SET SESSION AUTHORIZATION** 이 막혔고, 스케줄러가 실행해야 하는 트리거는 **ENABLE ALWAYS** 로 바꿔야 합니다. pg_dbms_job 테이블에 GRANT ALL을 주라는 권고도 철회됐습니다.

3 **Node.js 27.0.0-alpha.0.6.0** (12월 30일)에 심볼릭 링크로 VFS 샌드박스를 벗어나는 것을 막는 수정이 들어갔습니다. URLPattern과 global navigator가 stable이 됐습니다. 알파 버전이라 운영에 쓸 단계는 아닙니다.

목차

[1. pg_dbms_job 2.2 - 작업을 등록한 사람의 권한으로만 돌게](#s1)

[2. 지금 쓰고 있다면 확인할 것](#s2)

[3. Node.js 27 알파 - 심볼릭 링크와 샌드박스](#s3)

[4. pgbadger 14.0 - 올리기 전에 알아야 할 것](#s4)

## 01 pg_dbms_job 2.2 - 작업을 등록한 사람의 권한으로만 돌게

**핵심부터 말하면, 작업이 자기를 등록한 사람의 권한을 벗어나지 못하도록 아홉 가지를 고친 보안 릴리스입니다. 릴리스 노트는 2.x 사용자 전부가 올려야 한다고 적고 있습니다.**

 

pg_dbms_job은 오라클의 DBMS_JOB과 비슷한 인터페이스를 PostgreSQL에 제공하는 확장입니다. 데이터베이스 안에 작업을 등록해 두면 백그라운드 워커가 정해진 간격마다 실행합니다. HexaCluster가 만들었고, 2026년 12월 24일자로 v2.2를 내면서 PostgreSQL 공식 뉴스에 12월 29일 올렸습니다.

 

### 무엇이 바뀌었나

| 항목        | 릴리스 노트가 적은 내용                                                                                                                   |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| 실행 권한   | 작업은 자기 소유자의 권한으로 실행되며, 작업 코드가 그것을 되돌릴 수 없습니다                                                             |
| 금지된 명령 | 작업 안에서 SET ROLE, RESET ROLE, SET SESSION AUTHORIZATION을 더는 쓸 수 없습니다                                                         |
| 간격 계산   | 작업 간격도 소유자의 신원으로 계산합니다. 계산할 수 없는 작업은 broken으로 표시되고, 더는 스케줄러 전체를 멈추지 않습니다                 |
| 쿼리 조립   | schema_user 칼럼의 내용으로 쿼리를 만들지 않습니다                                                                                        |
| 트리거      | 스케줄러 내부 쿼리가 작업 설정과 pg_dbms_job 테이블의 트리거로부터 보호됩니다. 스케줄러가 실행해야 하는 트리거는 ENABLE ALWAYS여야 합니다 |
| 권한 권고   | pg_dbms_job 테이블에 GRANT ALL을 주라고 더는 권하지 않습니다. 업데이트가 불필요한 권한을 가진 롤을 알려 주며, 직접 회수해야 합니다        |
| 뷰 범위     | dbms_job.all_jobs는 현재 사용자의 작업만 보여 줍니다. 슈퍼유저와 테이블 소유자는 여전히 전부 봅니다                                       |
| 버그 수정   | 작업 정의를 읽을 때 이미 해제된 메모리를 쓰던 문제, 작업 커밋 시점의 오류가 기록에 남지 않던 문제                                         |

💡 왜 중요할까

여덟 개 항목이 전부 "작업 코드가 자기 권한 밖으로 나가는 길"을 막는 쪽입니다. SET ROLE 금지, schema_user로 쿼리를 만들지 않기, 트리거로 스케줄러 내부 쿼리에 끼어들지 못하게 하기, 뷰에서 남의 작업 숨기기가 같은 방향을 가리킵니다. 릴리스 노트에 CVE 번호는 적혀 있지 않고, 영향 범위는 "2.x 버전 전부"로만 쓰여 있습니다.

[출처 · PostgreSQL 공식 뉴스 (2026-12-29 게시) ↗](https://www.postgresql.org/about/news/pg_dbms_job-v22-released-3505/)

## 02 지금 쓰고 있다면 확인할 것

**핵심부터 말하면, 올리기 전에 작업 본문에 SET ROLE이 들어 있는지, pg_dbms_job 테이블에 트리거를 달아 두었는지, 테이블에 GRANT ALL을 준 롤이 있는지 세 가지를 보면 됩니다.**

 

아래 쿼리는 확장이 설치된 데이터베이스에서 읽기만 합니다. 바꾸는 것은 없습니다.

 

▶ ① 작업 본문에서 금지된 명령 찾기

```
SELECT job, log_user, what
FROM   dbms_job.all_jobs
WHERE  what ~* '(set\s+role|reset\s+role|set\s+session\s+authorization)';
```

여기에 걸리는 작업은 2.2로 올린 뒤 실패합니다. 작업 코드에서 해당 줄을 빼고, 권한이 필요하면 작업 소유자 자체를 그 권한을 가진 롤로 다시 등록하는 쪽이 2.2가 의도하는 방향입니다.

 

▶ ② pg_dbms_job 테이블에 달린 트리거 확인

```
SELECT c.relname AS table_name,
       t.tgname  AS trigger_name,
       CASE t.tgenabled
            WHEN 'O' THEN 'ORIGIN (기본)'
            WHEN 'A' THEN 'ALWAYS'
            WHEN 'R' THEN 'REPLICA'
            WHEN 'D' THEN 'DISABLED'
       END AS enabled_mode
FROM   pg_trigger t
JOIN   pg_class c  ON c.oid = t.tgrelid
JOIN   pg_namespace n ON n.oid = c.relnamespace
WHERE  n.nspname = 'dbms_job'
AND    NOT t.tgisinternal;
```

스케줄러가 꼭 실행해야 하는 트리거가 여기 ORIGIN으로 나온다면 ALWAYS로 바꿔야 합니다.

 

▶ ③ 트리거를 ENABLE ALWAYS로 바꾸기

```
ALTER TABLE dbms_job.<테이블명> ENABLE ALWAYS TRIGGER <트리거명>;
```

ORIGIN으로 설정된 트리거는 일반 세션에서는 실행되지만, 복제나 내부 경로에서 오는 작업에는 실행되지 않습니다. ALWAYS는 어느 경로에서 와도 실행됩니다. 2.2가 스케줄러 내부 쿼리를 트리거로부터 분리하면서, 꼭 실행되어야 하는 트리거는 이 표시를 요구하게 된 것입니다.

 

▶ ④ pg_dbms_job 테이블에 넓은 권한을 가진 롤 찾기

```
SELECT grantee, table_name, string_agg(privilege_type, ', ' ORDER BY privilege_type) AS privs
FROM   information_schema.role_table_grants
WHERE  table_schema = 'dbms_job'
AND    grantee NOT IN ('PUBLIC', current_user)
GROUP  BY grantee, table_name
ORDER  BY grantee, table_name;
```

업데이트 과정에서도 불필요한 권한을 가진 롤을 알려 주지만, 회수는 자동으로 되지 않습니다. 직접 REVOKE 해야 합니다. 자세한 기준은 릴리스 노트가 문서의 Security 장을 보라고 적고 있습니다.

 

⚠️ 올릴 때

릴리스 노트는 "라이브러리를 업데이트하고 PostgreSQL을 다시 시작해야 한다"고 적고 있습니다. 확장만 ALTER EXTENSION 하는 것으로는 끝나지 않습니다. 백그라운드 워커가 공유 라이브러리를 들고 있기 때문입니다. 재시작 창을 잡고 작업하는 편이 안전합니다.

## 03 Node.js 27 알파 - 심볼릭 링크와 샌드박스

**핵심부터 말하면, 2026년 12월 30일 나온 27.0.0-alpha.0.6.0에 심볼릭 링크로 VFS 샌드박스를 벗어나는 것을 막는 수정이 들어갔습니다. 알파이므로 운영에 올릴 버전은 아닙니다.**

 

공식 블로그 기준으로 현재 Latest LTS는 26.15.1이고, 27 계열은 알파 단계입니다. [지난 12월 22일 글](https://dongseodong.tistory.com/161)에서 다룬 26.15.1의 JSON.parse 취약점과는 다른 건입니다.

 

### 보안 관련 커밋 세 건

| 영역   | 커밋 제목 (PR 번호)                                                |
|--------|--------------------------------------------------------------------|
| vfs    | 심볼릭 링크를 통한 RealFSProvider 샌드박스 탈출 방지 (#67971)      |
| crypto | setAAD의 plaintextLength를 int32 범위로 제한 (#68375)              |
| http2  | 스트림 단위 프로토콜 오류에서 세션을 파괴하지 않도록 수정 (#68644) |

릴리스 페이지에는 커밋 제목만 있고 본문 설명, CVE 번호, 영향 받는 버전 범위는 적혀 있지 않습니다. 따라서 이 수정들이 기존 LTS에도 해당하는지 여부는 이 페이지만으로는 알 수 없습니다.

 

세 번째 http2 수정은 보안 문제라기보다 가용성 쪽에 가깝습니다. 스트림 하나에서 프로토콜 오류가 났다고 세션 전체를 끊으면, HTTP/2로 여러 요청을 한 연결에 태우는 구조에서 잘못 만든 요청 하나가 멀쩡한 요청들까지 끊는 결과가 됩니다.

 

### stable이 된 것들

릴리스 노트가 "Notable Changes"로 꼽은 다섯 건은 모두 SEMVER-MINOR로 표시돼 있습니다. 깨지는 변경은 이 알파에 없습니다.

 

| 변경             | 내용                                                       |
|------------------|------------------------------------------------------------|
| URLPattern       | stable로 표시 (#68555). 실험 단계 경고 없이 쓸 수 있습니다 |
| global navigator | stable로 승격 (#68555)                                     |
| File API         | 지원 추가 (#67277)                                         |
| buffer           | rapidHash와 sipHash 계열 추가 (#68538)                     |
| sqlite           | limits 설정에 SQLITE_LIMIT_CTES 추가 (#68378)              |

▶ URLPattern으로 경로 맞추기

```
// Node.js 27부터는 실험 단계 표시 없이 쓸 수 있습니다
const pattern = new URLPattern({ pathname: '/posts/:id/comments/:cid' });

const m = pattern.exec('https://example.com/posts/190/comments/7');
console.log(m.pathname.groups);   // { id: '190', cid: '7' }
console.log(pattern.test('https://example.com/posts/190'));  // false
```

[출처 · Node.js 공식 릴리스 노트 (2026-12-30) ↗](https://nodejs.org/en/blog/release/v27.0.0-alpha.0.6.0)

## 04 pgbadger 14.0 - 올리기 전에 알아야 할 것

**핵심부터 말하면, 주간 리포트의 번호와 디렉터리가 달라지기 때문에, 기존 리포트를 유지할지 다시 만들지 먼저 정해야 합니다.**

 

pgbadger는 PostgreSQL 로그를 읽어 HTML 리포트를 만드는 도구입니다. 2026년 12월 26일자로 14.0이 나왔고, 공지는 메이저 릴리스라고 적고 있습니다.

 

| 항목        | 공지가 적은 내용                                                                            |
|-------------|---------------------------------------------------------------------------------------------|
| 속도        | 이전 버전보다 2배에서 8배 빠릅니다                                                          |
| 주간 리포트 | 일부 리포트의 번호와 디렉터리가 바뀝니다. 다시 만들려면 --rebuild, 그대로 두려면 --no-merge |
| 필터 옵션   | --include-db, --include-user, --include-app, --include-client으로 이름이 정리됐습니다       |
| 추가        | pgAudit 지원                                                                                |

▶ 주간 리포트를 다시 만드는 경우

```
# 먼저 기존 리포트 디렉터리를 통째로 백업합니다
cp -a /var/www/pgbadger /var/www/pgbadger.bak-$(date +%F)

# 증분 리포트를 새 구조로 다시 생성
pgbadger --rebuild -I -O /var/www/pgbadger

# 기존 구조를 그대로 두고 쓰려면
pgbadger --no-merge -I -O /var/www/pgbadger /var/log/postgresql/postgresql-*.log
```

📌 알아둘 점

cron으로 pgbadger를 돌리고 있다면, 스크립트에 쓰인 필터 옵션 이름이 바뀐 것부터 확인해야 합니다. 옵션 이름이 맞지 않으면 리포트가 조용히 비어 나오는 경우가 생깁니다. 위 백업 명령과 디렉터리 경로는 환경에 맞게 바꿔 쓰시면 됩니다.

[출처 · PostgreSQL 공식 뉴스 (2026-12-29 게시) ↗](https://www.postgresql.org/about/news/pgbadger-v140-has-been-released-3506/)

## 정리

1\. pg_dbms_job 2.2는 보안 릴리스이고, 2.x 사용자 전부가 대상입니다. 작업 안의 SET ROLE 계열 명령이 막혔고, 스케줄러가 실행해야 하는 트리거는 ENABLE ALWAYS여야 하며, 테이블에 GRANT ALL을 주라는 권고가 철회됐습니다. 라이브러리 교체 뒤 PostgreSQL 재시작이 필요합니다.

 

2\. Node.js 27.0.0-alpha.0.6.0에 심볼릭 링크로 VFS 샌드박스를 벗어나는 것을 막는 수정, setAAD 길이 제한, http2 세션 유지 수정이 들어갔습니다. URLPattern과 global navigator가 stable이 됐고, 깨지는 변경은 없습니다. 알파이므로 운영 적용은 이릅니다.

 

3\. pgbadger 14.0은 2배에서 8배 빨라졌지만, 주간 리포트의 번호와 디렉터리가 바뀝니다. --rebuild로 다시 만들거나 --no-merge로 유지하는 것을 올리기 전에 정해야 합니다.

 

✦ 지금 해볼 것

☐ pg_dbms_job을 쓰고 있다면 위 ① 쿼리로 작업 본문에 SET ROLE이 있는지 확인하기

☐ dbms_job 스키마에 직접 달아 둔 트리거가 있는지 ② 쿼리로 확인하기

☐ pgbadger cron 스크립트의 필터 옵션 이름 점검하기

☐ Node.js는 LTS 26.15.1에 머물러 있는지 확인하기

## 자주 묻는 질문

### Q. pg_dbms_job 2.2는 꼭 올려야 하나요?

2026년 12월 24일자 릴리스 노트가 "보안 릴리스이며 2.x 버전 사용자 전부가 업그레이드해야 한다"고 명시하고 있습니다. 다만 CVE 번호는 공지에 없고, 영향 범위도 "2.x"로만 적혀 있어 구체적인 위험도는 공개된 문서만으로는 판단하기 어렵습니다. 올릴 때는 라이브러리 교체와 PostgreSQL 재시작이 함께 필요합니다.

 

### Q. Node.js 27 알파를 지금 써도 되나요?

2026년 12월 30일자 공식 블로그 기준으로 27.0.0-alpha.0.6.0은 알파 단계이고, Latest LTS는 26.15.1입니다. 운영 환경은 LTS에 두는 편이 맞습니다. 다만 URLPattern이나 File API를 미리 시험해 볼 계획이라면 별도 환경에서 확인해 두면 27 정식 버전으로 넘어갈 때 수월합니다.

 

### Q. ENABLE ALWAYS 트리거는 일반 트리거와 무엇이 다른가요?

PostgreSQL 트리거에는 ORIGIN, ALWAYS, REPLICA, DISABLED 네 가지 상태가 있습니다. 기본값인 ORIGIN은 일반 세션의 변경에서만 실행되고, 복제로 들어온 변경에서는 실행되지 않습니다. ALWAYS는 어느 경로에서 온 변경이든 실행됩니다. pg_dbms_job 2.2는 스케줄러 내부 쿼리를 작업 쪽 트리거와 분리했기 때문에, 스케줄러가 반드시 실행해야 하는 트리거에는 이 표시가 필요합니다.

 

## 참고 링크

[PostgreSQL 뉴스 · pg_dbms_job v2.2 ↗](https://www.postgresql.org/about/news/pg_dbms_job-v22-released-3505/) [pg_dbms_job v2.2 ChangeLog ↗](https://github.com/HexaCluster/pg_dbms_job/blob/v2.2/ChangeLog) [Node.js 27.0.0-alpha.0.6.0 릴리스 노트 ↗](https://nodejs.org/en/blog/release/v27.0.0-alpha.0.6.0) [PostgreSQL 뉴스 · pgbadger v14.0 ↗](https://www.postgresql.org/about/news/pgbadger-v140-has-been-released-3506/) [지난 CS/개발 이슈 (2026.12.22) ↗](https://dongseodong.tistory.com/161)

---

`#개발이슈` `#PostgreSQL` `#pg_dbms_job` `#보안릴리스` `#SETROLE` `#Nodejs` `#심볼릭링크` `#pgbadger` `#데이터베이스` `#권한관리`
