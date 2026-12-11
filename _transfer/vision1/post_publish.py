"""1회용: Vision AI ①을 배치 봇 브라우저로 예약 발행 (PNG·GIF 붙여넣기 업로드 + 캡션 + 예약).
실행: cd ~/daily-bytes-src/bot && PYTHONPATH=~/daily-bytes-src/bot ~/daily-bytes-bot/venv/bin/python <이 파일> <자료 폴더>
자료 폴더: meta.json(title, tags, category, visibility, n, files, reserve), body.html(IMGMARK0~n), caps.json, files의 그림들.
reserve()는 12-10에 완성된 ~/daily-bytes-bot/work/emotion/post_publish.py 의 것을 그대로 불러 쓴다.
"""
import base64, importlib.util, json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
import publish as P
from config import BLOG, add_ai_note

_spec = importlib.util.spec_from_file_location("emo", str(Path.home() / "daily-bytes-bot/work/emotion/post_publish.py"))
_emo = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_emo)
reserve = _emo.reserve

PASTE_JS = """async ([b64, mark, name, mime]) => {
  const e = tinymce.activeEditor, body = e.getBody();
  const p = [...body.querySelectorAll('p')].find(x => x.textContent.trim() === mark);
  if (!p) return 'nomark';
  p.innerHTML = '<br>';
  e.selection.setCursorLocation(p, 0); e.focus();
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const dt = new DataTransfer(); dt.items.add(new File([bin], name, {type: mime}));
  body.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
  return 'ok';
}"""
CAPTION_JS = _emo.CAPTION_JS


def count_images(page):
    return page.evaluate("(tinymce.activeEditor.getContent().match(/\\[##_Image/g) || []).length")


def main(src, dry=False):
    src = Path(src).expanduser()
    meta = json.loads((src / "meta.json").read_text(encoding="utf-8"))
    TITLE, TAGS, CATEGORY, VIS, N, FILES = meta["title"], meta["tags"], meta["category"], meta["visibility"], meta["n"], meta["files"]
    html = add_ai_note((src / "body.html").read_text(encoding="utf-8"))
    caps = json.loads((src / "caps.json").read_text(encoding="utf-8"))
    with sync_playwright() as p:
        ctx, page = P.browser(p)
        if not P.logged_in(page) and not P.auto_relogin(page):
            print("로그인 실패"); ctx.close(); sys.exit(2)
        P.save_state(ctx)
        page.goto(f"{BLOG}/manage/newpost/?type=post", wait_until="domcontentloaded")
        page.wait_for_selector("#post-title-inp", timeout=30000)
        P.pick_category(page, CATEGORY)
        page.fill("#post-title-inp", TITLE)
        page.wait_for_function("window.tinymce && tinymce.activeEditor && tinymce.activeEditor.initialized", timeout=30000)
        page.evaluate("h => { const e = tinymce.activeEditor; e.setContent(h); e.undoManager.add(); }", html)
        for n, fn in enumerate(FILES):
            mime = "image/gif" if fn.endswith(".gif") else "image/png"
            b64 = base64.b64encode((src / fn).read_bytes()).decode()
            r = page.evaluate(PASTE_JS, [b64, f"IMGMARK{n}", "cover.png" if n == 0 else f"vision1_{fn}", mime])
            if r != "ok":
                raise RuntimeError(f"IMGMARK{n} 자리를 못 찾음")
            page.wait_for_function(f"(tinymce.activeEditor.getContent().match(/\\[##_Image/g) || []).length >= {n + 1}", timeout=180000)
            print(f"그림 {n} ({fn}) 업로드 완료", flush=True)
            time.sleep(1)
        if count_images(page) != N + 1:
            raise RuntimeError(f"이미지 수가 {N + 1}이 아님: {count_images(page)}")
        print("캡션:", page.evaluate(CAPTION_JS, [caps[str(i)] for i in range(1, N + 1)]), flush=True)
        content = page.evaluate("tinymce.activeEditor.getContent()")
        print("캡션 반영:", sum(1 for i in range(1, N + 1) if caps[str(i)] in content), "/", N, flush=True)
        print("script 남음:", content.count("<script"), "/ 1", "| gif 업로드 흔적:", content.lower().count(".gif"), flush=True)
        if "IMGMARK" in content:
            raise RuntimeError("IMGMARK 글자가 남아 있음")
        try:
            fr = page.frame_locator("iframe#editor-tistory_ifr")
            fr.locator("img").first.click(timeout=5000)
            page.get_by_text("대표", exact=True).first.click(timeout=5000)
        except Exception as e:
            print("대표 버튼 실패(발행창 썸네일로 대체):", e)
        P.add_tags(page, TAGS)
        if dry:
            print("dry run: 발행하지 않고 종료"); ctx.close(); return
        page.click("#publish-layer-btn")
        page.wait_for_selector(P.VIS[VIS], state="attached", timeout=10000)
        page.click(f"label[for={P.VIS[VIS][1:]}] .checkbox-text")
        if not page.is_checked(P.VIS[VIS]):
            raise RuntimeError(f"{VIS} 선택 실패")
        reserve(page, meta["reserve"], src)
        page.set_input_files(".box_thumb input[type=file]", str(src / "0.png"))
        page.wait_for_selector(".box_thumb .txt_thumb", state="hidden", timeout=30000)
        time.sleep(1)
        with page.expect_navigation(timeout=60000):
            page.click("#publish-btn")
        time.sleep(3)
        page.goto(f"{BLOG}/manage/posts", wait_until="domcontentloaded"); time.sleep(2)
        url = page.evaluate("""t => { for (const a of document.querySelectorAll('a[href]')) {
            const x = a.textContent.trim().replace(/^\\[예약\\]\\s*/, '');
            if (x === t && /\\/\\d+$/.test(a.href)) return a.href; } return null; }""", TITLE)
        (src / "result.json").write_text(json.dumps({"title": TITLE, "url": url, "reserve": meta["reserve"]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("예약 발행 완료:", url, flush=True)
        ctx.close()


if __name__ == "__main__":
    try:
        main(sys.argv[1], dry="--dry" in sys.argv)
    except Exception as e:
        print("실패:", e)
        sys.exit(1)
