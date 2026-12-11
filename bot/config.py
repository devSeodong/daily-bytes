"""맥 미니 배치 공통 설정. 경로는 환경변수로 바꿀 수 있어요."""
import os
from pathlib import Path

HOME = Path.home()
BOT = Path(os.environ.get("DB_BOT_HOME", HOME / "daily-bytes-bot"))
WORK = BOT / "work"                      # 날짜별 작업 폴더: research.json, drafts, covers, published.json
PROFILE = BOT / "browser-profile"        # Playwright 전용 로그인 프로필 (티스토리 세션 저장)
ARCHIVE_REPO = Path(os.environ.get("DB_ARCHIVE_REPO", HOME / "daily-bytes"))  # devSeodong/daily-bytes 클론
LAST30 = HOME / ".claude/skills/last30days/scripts/last30days.py"
LAST30_ENV = HOME / ".config/last30days/.env"
PY = os.environ.get("DB_PY", "/opt/homebrew/bin/python3.12")      # last30days 실행용 (시스템 python3.12)
BOT_PY = os.environ.get("DB_BOT_PY", str(BOT / "venv/bin/python"))  # 봇 스크립트/add_post.py용 venv (pillow, playwright, bs4)
BLOG = "https://dongseodong.tistory.com"

# 파일 번호 → 카테고리 정보
CATS = {
    "01-ai-issue":     {"slug": "ai-issue",  "label": "AI 이슈",   "head": "오늘의 AI 이슈",   "color": "#7C5CFF"},
    "02-ai-trend":     {"slug": "ai-trend",  "label": "AI 트렌드", "head": "오늘의 AI 트렌드", "color": "#10B981"},
    "03-cs-dev-issue": {"slug": "dev-issue", "label": "개발 이슈", "head": "오늘의 CS/개발 이슈", "color": "#F59E0B"},
}

# 비정기 심층 시리즈 (2026-11-28~): 초안 이름이 "ai-deep-"으로 시작하면 이 카테고리.
# parent: 썸네일 하단에 찍히는 상위 카테고리 (2026-12-09 심층·입문은 "AI" 아래로 이동).
# label: 티스토리 하위 카테고리 이름이자 썸네일 알약 문구 (2026-12-11 "AI 심층 분석" → "AI 심화"로 이름 변경).
# 같은 날 여러 편을 올릴 수 있도록 키(파일 이름)는 글마다 달라요. 예: ai-deep-01-riemann
DEEP = {"slug": "ai-deep", "label": "AI 심화", "head": "AI 심화", "color": "#EC4899", "parent": "AI"}


def cat(key: str):
    """초안 키 → 카테고리 정보 (모르는 키면 None)."""
    if key in CATS:
        return CATS[key]
    if key.startswith("ai-deep-"):
        return DEEP
    return None

# 요일별 발행 (2026-11-27부터 하루 1편). datetime.weekday(): 월=0 ... 일=6. 일요일은 휴재.
SCHEDULE = {0: "01-ai-issue", 3: "01-ai-issue", 1: "03-cs-dev-issue", 4: "03-cs-dev-issue",
            2: "02-ai-trend", 5: "02-ai-trend"}


def todays_key(date: str):
    """그날 발행할 초안 키. 일요일이면 None."""
    import datetime as _dt
    return SCHEDULE.get(_dt.date.fromisoformat(date).weekday())


def day_dir(date: str) -> Path:
    d = WORK / date
    d.mkdir(parents=True, exist_ok=True)
    return d


def notify(title: str, msg: str):
    """맥 알림 + status 파일. 클라우드 쪽 AI가 status.json을 읽어 사용자에게 알려요."""
    import json, subprocess, time
    try:
        subprocess.run(["osascript", "-e", f'display notification {json.dumps(msg, ensure_ascii=False)} with title {json.dumps(title, ensure_ascii=False)} sound name "Glass"'], timeout=10)
    except Exception:
        pass
    st = BOT / "status.json"
    st.write_text(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "title": title, "msg": msg}, ensure_ascii=False, indent=2), encoding="utf-8")


def read_meta(html: str) -> dict:
    """초안 맨 위 <!-- 키: 값 --> 주석을 읽어요. 제목/태그(필수), 커버/슬러그(선택)."""
    import re
    meta = {}
    for k, v in re.findall(r"<!--\s*(제목|태그|커버|슬러그):\s*(.*?)\s*-->", html):
        meta[k] = v
    return meta


def strip_meta(html: str) -> str:
    import re
    return re.sub(r"<!--\s*(제목|태그|커버|슬러그):.*?-->\s*", "", html).strip()


# AI 활용 표기 (사용자 선택 2026-12-01, SEO 점검 후속). 모든 글 맨 끝에 붙여요.
AI_NOTE_TEXT = "이 글은 AI(Claude)로 자료를 조사하고 정리했으며, 내용은 본문의 1차 출처 링크로 확인할 수 있습니다."
AI_NOTE = ('<p data-sd="ai-note" style="margin: 16px 0 0; font-size: 13px; color: #8a93a3; line-height: 1.7;">'
           + AI_NOTE_TEXT + "</p>")


def add_ai_note(html: str) -> str:
    """본문 끝에 AI 활용 표기를 붙여요. 이미 있으면 그대로 둬요."""
    if AI_NOTE_TEXT in html or 'data-sd="ai-note"' in html:
        return html
    return html.rstrip() + "\n" + AI_NOTE


# 문단 간격 (사용자 요청 2026-12-09)
# 티스토리 본문에는 tt_article_useless_p_margin 클래스가 붙고, 스킨의 uselessPMargin.css 가
# 그 안의 p 에 margin/padding: 0 !important 를 걸어 버린다. 그래서 초안에 적어 둔 인라인
# margin 이 무시되고 문단이 다닥다닥 붙어 보인다. 에디터가 쓰는 방식 그대로, 문단과 문단
# 사이에 빈 문단을 하나 끼워 간격을 만든다.
GAP_P = '<p data-ke-size="size16" data-sd="gap">&nbsp;</p>'
# 안쪽 문단(표 칸, 콜아웃 상자 등)에는 넣지 않으려고 깊이를 센다.
_CONTAINERS = ("div", "table", "blockquote", "ul", "ol", "pre", "li",
               "td", "th", "tr", "thead", "tbody", "figure")


def space_paragraphs(html: str) -> str:
    """본문 최상위에서 </p> 와 다음 <p> 사이에 빈 문단을 넣어요. 이미 넣었으면 그대로 둬요."""
    import re
    if 'data-sd="gap"' in html:
        return html
    depth = 0
    prev_p_end = None
    inserts = []
    for m in re.finditer(r"<(/?)([a-zA-Z0-9]+)[^>]*>", html):
        closing, name = m.group(1), m.group(2).lower()
        if name in _CONTAINERS:
            depth = max(0, depth - 1) if closing else depth + 1
            prev_p_end = None
            continue
        if depth:
            continue
        if name == "p":
            if closing:
                prev_p_end = m.end()
            else:
                if prev_p_end is not None:
                    inserts.append(prev_p_end)
                prev_p_end = None
        else:
            prev_p_end = None
    for pos in reversed(inserts):
        html = html[:pos] + "\n" + GAP_P + html[pos:]
    return html


def lead_problem(html: str):
    """티스토리는 본문 앞부분 글자로 메타 설명(검색 결과 요약)을 만들어요.
    첫 글자 단락이 코드거나 너무 짧으면 그 이유를, 괜찮으면 None을 돌려줘요."""
    import re
    body = re.sub(r"\[##_.*?_##\]", "", strip_meta(html), flags=re.S)
    for m in re.finditer(r"<(p|pre|div|h[1-6]|ul|ol|table)\b[^>]*>(.*?)</\1>", body, flags=re.S | re.I):
        text = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        if not text:
            continue
        if m.group(1).lower() == "pre" or "<code" in m.group(2).lower():
            return "첫 단락이 코드예요. 맨 앞에 1~2문장 요약을 두세요."
        if len(text) < 40:
            return f"첫 단락이 너무 짧아요({len(text)}자). 맨 앞에 1~2문장 요약을 두세요."
        return None
    return "본문에 글자 단락이 없어요."
