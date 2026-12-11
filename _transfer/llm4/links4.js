// 발행된 1~3편 편집기(tinymce) 안에서 실행: ([self, url4, urls]) => 결과 객체
// self: "1편"|"2편"|"3편", url4: 4편 주소, urls: {"1편":..,"2편":..,"3편":..,"4편":url4}
([self, url4, urls]) => {
  const e = tinymce.activeEditor, doc = e.getDoc(), body = e.getBody(); const out = {row: false, linked: []};
  // 1) 시리즈 표에 4편 줄 추가 (이미 있으면 링크만 갱신)
  const title = [...body.querySelectorAll('p')].find(p => p.textContent.trim() === 'LLM 뚜껑 열기 시리즈');
  const box = title && title.parentElement;
  if (box) {
    const rows = [...box.children].filter(x => x.tagName === 'DIV');
    let r4 = rows.find(r => r.textContent.trim().startsWith('4편'));
    if (!r4) {
      const r3 = rows.find(r => r.textContent.trim().startsWith('3편'));
      const tpl = self === '3편' ? rows.find(r => r.textContent.trim().startsWith('2편')) : r3;  // 링크가 있는 줄을 본뜸
      r4 = tpl.cloneNode(true); r4.style.background = '#ffffff';
      r3.after(r4);
    }
    const spans = r4.querySelectorAll(':scope > span');
    spans[0].textContent = '4편 · 프롬프팅';
    spans[1].innerHTML = '';
    const a = doc.createElement('a'); a.href = url4;
    a.setAttribute('style', 'color: #1b1f27; text-decoration: underline; text-decoration-color: #9db4f0;');
    a.textContent = '같은 AI인데 왜 답변이 다를까: 프롬프트, 문맥, 확률 그리고 인간의 의도';
    spans[1].appendChild(a); out.row = true;
  }
  // 2) 본문 속 "N편" 글자에 링크 (자기 자신, 링크 안, 시리즈 표, 코드 안은 제외)
  const walker = doc.createTreeWalker(body, NodeFilter.SHOW_TEXT);
  const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const t of nodes) {
    if (!/[1-4]편/.test(t.nodeValue)) continue;
    if (t.parentElement.closest('a, pre, code, h1, h2, h3, figcaption') || (box && box.contains(t))) continue;
    const parts = t.nodeValue.split(/([1-4]편)/); if (parts.length < 2) continue;
    const frag = doc.createDocumentFragment(); let changed = false;
    for (const p of parts) {
      if (/^[1-4]편$/.test(p) && p !== self && urls[p]) {
        const a = doc.createElement('a'); a.href = urls[p]; a.setAttribute('style', 'color: #2357d9;'); a.textContent = p;
        frag.appendChild(a); out.linked.push(p + ': ' + t.nodeValue.slice(0, 30)); changed = true;
      } else frag.appendChild(doc.createTextNode(p));
    }
    if (changed) t.replaceWith(frag);
  }
  e.undoManager.add(); e.fire('change');
  return out;
}
