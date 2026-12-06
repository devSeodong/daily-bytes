"""1회용: 전자정부 5.1 글을 배치 봇 브라우저로 공개 발행 (본문 그림 6장 붙여넣기 업로드 포함).
실행: cd ~/daily-bytes-src/bot && ~/daily-bytes-bot/venv/bin/python <이 파일> <자료 폴더>
자료 폴더: body.html(IMGMARK0~6), caps.json, 0.png(커버), 1~6.png
"""
import base64, json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
import publish as P
from config import BLOG, add_ai_note

TITLE = "전자정부 표준프레임워크 5.1 업그레이드 가이드 (2026.11.30) - 4.3에서 5.1.0 전환 방법과 유의사항, 3.x 지원 종료"
TAGS = ["전자정부표준프레임워크", "eGovFrame", "표준프레임워크5.1", "업그레이드가이드", "SpringBoot3",
        "Jakarta", "javax jakarta", "지원종료EOS", "공공SI", "MCP"]
CATEGORY = "개발 이슈"

PASTE_JS = """async ([b64, mark, name]) => {
  const e = tinymce.activeEditor, body = e.getBody();
  const p = [...body.querySelectorAll('p')].find(x => x.textContent.trim() === mark);
  if (!p) return 'nomark';
  p.innerHTML = '<br>';
  e.selection.setCursorLocation(p, 0); e.focus();
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const dt = new DataTransfer(); dt.items.add(new File([bin], name, {type: 'image/png'}));
  body.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
  return 'ok';
}"""

CAPTION_JS = """caps => {
  const e = tinymce.activeEditor, figs = [...e.getBody().querySelectorAll('figure')];
  let n = 0;
  caps.forEach((c, i) => { const f = figs[i + 1]; if (!f || !c) return;
    let fc = f.querySelector('figcaption');
    if (!fc) { fc = e.getDoc().createElement('figcaption'); f.appendChild(fc); }
    fc.textContent = c; n++; });
  e.undoManager.add(); e.fire('change');
  return [figs.length, n];
}"""


def count_images(page):
    return page.evaluate("(tinymce.activeEditor.getContent().match(/\\[##_Image/g) || []).length")


def main(src):
    src = Path(src).expanduser()
    html = add_ai_note((src / "body.html").read_text(encoding="utf-8"))
    caps = json.loads((src / "caps.json").read_text(encoding="utf-8"))
    out = src / "result.json"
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
        for n in range(7):
            b64 = base64.b64encode((src / f"{n}.png").read_bytes()).decode()
            r = page.evaluate(PASTE_JS, [b64, f"IMGMARK{n}", "cover.png" if n == 0 else f"egov-fig{n}.png"])
            if r != "ok":
                raise RuntimeError(f"IMGMARK{n} 자리를 못 찾음")
            page.wait_for_function(f"(tinymce.activeEditor.getContent().match(/\\[##_Image/g) || []).length >= {n + 1}", timeout=90000)
            print(f"그림 {n} 업로드 완료", flush=True)
            time.sleep(1)
        if count_images(page) != 7:
            raise RuntimeError(f"이미지 수가 7이 아님: {count_images(page)}")
        print("캡션:", page.evaluate(CAPTION_JS, [caps[str(i)] for i in range(1, 7)]), flush=True)
        content = page.evaluate("tinymce.activeEditor.getContent()")
        print("캡션 반영:", sum(1 for i in range(1, 7) if caps[str(i)] in content), "/ 6", flush=True)
        if "IMGMARK" in content:
            raise RuntimeError("IMGMARK 글자가 남아 있음")
        try:  # 첫 이미지(커버)를 대표로
            fr = page.frame_locator("iframe#editor-tistory_ifr")
            fr.locator("img").first.click(timeout=5000)
            page.get_by_text("대표", exact=True).first.click(timeout=5000)
        except Exception as e:
            print("대표 버튼 실패(발행창 썸네일로 대체):", e)
        P.add_tags(page, TAGS)
        page.click("#publish-layer-btn")
        page.wait_for_selector(P.VIS["public"], state="attached", timeout=10000)
        page.click(f"label[for={P.VIS['public'][1:]}] .checkbox-text")
        if not page.is_checked(P.VIS["public"]):
            raise RuntimeError("공개 선택 실패")
        page.set_input_files(".box_thumb input[type=file]", str(src / "0.png"))
        page.wait_for_selector(".box_thumb .txt_thumb", state="hidden", timeout=30000)
        time.sleep(1)
        with page.expect_navigation(timeout=60000):
            page.click("#publish-btn")
        time.sleep(3)
        page.goto(f"{BLOG}/manage/posts", wait_until="domcontentloaded"); time.sleep(2)
        url = page.evaluate("""t => { for (const a of document.querySelectorAll('a[href]')) {
            if (a.textContent.trim() === t && /\\/\\d+$/.test(a.href)) return a.href; } return null; }""", TITLE)
        out.write_text(json.dumps({"title": TITLE, "tags": TAGS, "url": url}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("발행 완료:", url, flush=True)
        ctx.close()


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Exception as e:
        print("실패:", e)
        sys.exit(1)
