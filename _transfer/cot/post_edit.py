"""1회용: 이미 올린 글(/110)의 본문 맨 위 커버 이미지와 목록 썸네일을 0.png로 바꾸고, 공개 범위를 정해 수정 발행한다.
실행: cd ~/daily-bytes-src/bot && PYTHONPATH=~/daily-bytes-src/bot ~/daily-bytes-bot/venv/bin/python <이 파일> <자료 폴더> <글번호> <public|private>
문단 사이에 빈 줄(티스토리 빈 문단)도 넣는다. 본문의 나머지(그림 14장, 캡션), 제목, 태그, 카테고리는 그대로 둔다.
"""
import base64, json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
import publish as P
from config import BLOG

SWAP_JS = """async ([b64]) => {
  const e = tinymce.activeEditor, body = e.getBody();
  const fig = body.querySelector('figure');
  if (!fig) return 'nofig';
  // 커버 figure를 감싼 최상위 블록을 빈 문단으로 바꾼 뒤 그 자리에 붙여넣기
  let top = fig; while (top.parentNode && top.parentNode !== body) top = top.parentNode;
  if (top !== body.firstElementChild) return 'notfirst';
  const p = e.getDoc().createElement('p'); p.innerHTML = '<br>';
  body.replaceChild(p, top);
  e.selection.setCursorLocation(p, 0); e.focus();
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const dt = new DataTransfer(); dt.items.add(new File([bin], 'cover.png', {type: 'image/png'}));
  body.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
  return 'ok';
}"""
SPACING_JS = """() => {
  const e = tinymce.activeEditor, body = e.getBody();
  const isText = el => el && el.tagName === 'P' && /line-height:\\s*1\\.85/.test(el.getAttribute('style') || '');
  let n = 0;
  for (const p of [...body.children]) {
    const nx = p.nextElementSibling;
    if (isText(p) && isText(nx)) {
      const b = e.getDoc().createElement('p'); b.setAttribute('data-ke-size', 'size16'); b.innerHTML = '&nbsp;';
      body.insertBefore(b, nx); n++;
    }
  }
  e.undoManager.add(); e.fire('change');
  return n;
}"""
COUNT = "(tinymce.activeEditor.getContent().match(/\\[##_Image/g) || []).length"


def main(src, pid, vis):
    src = Path(src).expanduser()
    with sync_playwright() as p:
        ctx, page = P.browser(p)
        if not P.logged_in(page) and not P.auto_relogin(page):
            print("로그인 실패"); ctx.close(); sys.exit(2)
        P.save_state(ctx)
        page.goto(f"{BLOG}/manage/newpost/{pid}?type=post", wait_until="domcontentloaded")
        page.wait_for_selector("#post-title-inp", timeout=30000)
        page.wait_for_function("window.tinymce && tinymce.activeEditor && tinymce.activeEditor.initialized", timeout=30000)
        time.sleep(2)
        before = page.evaluate(COUNT)
        print("기존 이미지 수:", before, flush=True)
        b64 = base64.b64encode((src / "0.png").read_bytes()).decode()
        r = page.evaluate(SWAP_JS, [b64])
        if r != "ok":
            raise RuntimeError(f"커버 교체 실패: {r}")
        page.wait_for_function(f"{COUNT} >= {before}", timeout=180000)
        time.sleep(2)
        after = page.evaluate(COUNT)
        print("교체 후 이미지 수:", after, flush=True)
        if after != before:
            raise RuntimeError(f"이미지 수가 달라짐: {before} -> {after}")
        print("빈 줄 추가:", page.evaluate(SPACING_JS), flush=True)
        page.click("#publish-layer-btn")
        page.wait_for_selector(P.VIS[vis], state="attached", timeout=10000)
        if not page.is_checked(P.VIS[vis]):
            page.click(f"label[for={P.VIS[vis][1:]}] .checkbox-text")
        if not page.is_checked(P.VIS[vis]):
            raise RuntimeError(f"{vis} 선택 실패")
        try:
            page.locator(".box_thumb .btn_del, .box_thumb button:has-text('삭제')").first.click(timeout=3000)
        except Exception:
            pass
        page.set_input_files(".box_thumb input[type=file]", str(src / "0.png"))
        time.sleep(4)
        with page.expect_navigation(timeout=60000):
            page.click("#publish-btn")
        time.sleep(2)
        url = f"{BLOG}/{pid}"
        (src / "result_edit.json").write_text(json.dumps({"url": url, "visibility": vis}, ensure_ascii=False), encoding="utf-8")
        print("수정 완료:", url, vis, flush=True)
        P.save_state(ctx); ctx.close()


if __name__ == "__main__":
    try:
        main(sys.argv[1], sys.argv[2], sys.argv[3])
    except Exception as e:
        print("실패:", e); sys.exit(1)
