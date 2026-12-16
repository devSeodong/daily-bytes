/* sd: glossary (단어장) 2026-12-16
 * 데이터: glossary/glossary.json (devSeodong/daily-bytes main)
 * - 카테고리 목록 페이지: 제목 줄 오른쪽에 [단어장] 버튼 → 그 카테고리 용어로 모달
 * - 글 페이지: 본문 맨 위에 "미리 보는 단어장" 상자 → 용어를 누르면 뜻, [단어장 열기]는 이 글 용어로 모달
 * - 상단 메뉴·모바일 하단 바에 [단어장] 항목 → 전체 용어 모달 (주소 끝 #glossary 로도 열림)
 */
(function () {
  'use strict';
  if (window.__sdGlossary) return;
  window.__sdGlossary = true;

  var DATA_URLS = [
    'https://raw.githubusercontent.com/devSeodong/daily-bytes/main/glossary/glossary.json',
    'https://cdn.jsdelivr.net/gh/devSeodong/daily-bytes@main/glossary/glossary.json'
  ];
  // 카테고리 칩 순서 (없는 이름은 뒤에 붙음)
  var CAT_ORDER = ['AI/AI 입문', 'AI/AI 심화', 'AI/AI 실전 활용기', 'Computer Science/컴퓨터 구조', 'Computer Science/운영체제',
    'Computer Science/자료구조', 'Computer Science/네트워크', 'Computer Science/데이터베이스',
    'Computer Science/성능 테스트·모니터링', 'Computer Science/보안·암호학', 'Computer Science/컴퓨터 과학의 한계'];
  var CHO = ['ㄱ', 'ㄱ', 'ㄴ', 'ㄷ', 'ㄷ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅂ', 'ㅅ', 'ㅅ', 'ㅇ', 'ㅈ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ'];
  var KO_LETTERS = ['ㄱ', 'ㄴ', 'ㄷ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅅ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ', 'A–Z'];
  var EN_LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').concat(['#']);

  var D = null, loading = null;
  function load() {
    if (D) return Promise.resolve(D);
    if (window.SD_GLOSSARY) { D = prep(window.SD_GLOSSARY); return Promise.resolve(D); }
    if (loading) return loading;
    var i = 0;
    function next() {
      return fetch(DATA_URLS[i], { cache: 'no-cache' }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).catch(function (e) { if (++i < DATA_URLS.length) return next(); throw e; });
    }
    loading = next().then(function (j) { D = prep(j); return D; });
    return loading;
  }
  function prep(j) {
    var topicLabel = {};
    (j.topics || []).forEach(function (t) { topicLabel[t.id] = t.label; });
    j.terms.forEach(function (t, i) {
      t._i = i;
      t.posts = (t.posts || []).slice().sort(function (a, b) { return a - b; });
      t._cats = {};
      (t.posts || []).forEach(function (p) { var m = j.posts[p]; if (m) t._cats[m.category] = 1; });
      t._ko = letterKo(t.ko);
      t._en = letterEn(t.en || t.ko);
      t._q = (t.ko + ' ' + (t.en || '') + ' ' + t.def).toLowerCase();
    });
    j._topicLabel = topicLabel;
    return j;
  }
  function letterKo(s) {
    var c = s.charCodeAt(0);
    if (c >= 0xAC00 && c <= 0xD7A3) return CHO[Math.floor((c - 0xAC00) / 588)];
    return 'A–Z';
  }
  function letterEn(s) {
    var ch = s.charAt(0).toUpperCase();
    return /[A-Z]/.test(ch) ? ch : '#';
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
  }
  function hl(text, q) {
    var t = esc(text);
    if (!q) return t;
    var i = text.toLowerCase().indexOf(q);
    if (i < 0) return t;
    return esc(text.slice(0, i)) + '<mark class="sdg-hl">' + esc(text.slice(i, i + q.length)) + '</mark>' + esc(text.slice(i + q.length));
  }
  function subName(cat) { var p = cat.split('/'); return p[p.length - 1]; }
  function inCat(t, cat) {
    for (var c in t._cats) if (c === cat || c.indexOf(cat + '/') === 0) return true;
    return false;
  }

  /* ---------- 현재 페이지 정보 ---------- */
  function currentPostId() {
    var m = location.pathname.match(/^\/(\d+)(?:\/|$)/);
    if (m && document.querySelector('.article-view')) return m[1];
    return null;
  }
  function currentCategory() {
    if (location.pathname.indexOf('/category/') !== 0) return null;
    var b = document.querySelector('.title-search .archives');
    if (b) return b.textContent.trim();
    try { return decodeURIComponent(location.pathname.slice(10)).replace(/\/+$/, ''); } catch (e) { return null; }
  }
  var OV = window.SD_GLOSSARY_PAGE || {};  // 미리보기용 덮어쓰기 {post:'112'} / {cat:'AI/AI 입문'}
  var POST = OV.post || (OV.cat ? null : currentPostId());
  var PAGE_CAT = OV.cat || (OV.post ? null : currentCategory());

  /* ---------- 모달 ---------- */
  var S = { mode: 'ko', scope: 'all', topic: null, q: '' };
  var el = {}, lastFocus = null;

  function buildModal() {
    if (el.ov) return;
    var ov = document.createElement('div');
    ov.className = 'sdg-overlay';
    ov.hidden = true;
    ov.innerHTML =
      '<div class="sdg-modal" role="dialog" aria-modal="true" aria-labelledby="sdg-title">' +
      '<div class="sdg-top">' +
      '<div class="sdg-head"><h2 id="sdg-title">단어장</h2><span class="sdg-count"></span>' +
      '<button type="button" class="sdg-close" aria-label="단어장 닫기">×</button></div>' +
      '<input type="search" class="sdg-search" placeholder="용어 검색 (한글·영문·뜻)" aria-label="용어 검색">' +
      '<div class="sdg-row"><span class="sdg-label">범위</span><div class="sdg-chips" data-k="scope"></div></div>' +
      '<div class="sdg-row"><span class="sdg-label">주제</span><div class="sdg-chips" data-k="topic"></div></div>' +
      '<div class="sdg-row"><span class="sdg-label">색인</span>' +
      '<div class="sdg-seg"><button type="button" data-mode="ko">ㄱ–ㅎ</button><button type="button" data-mode="en">A–Z</button></div>' +
      '<div class="sdg-letters"></div></div>' +
      '</div>' +
      '<div class="sdg-list" tabindex="-1"></div>' +
      '</div>';
    document.body.appendChild(ov);
    el.ov = ov;
    el.count = ov.querySelector('.sdg-count');
    el.search = ov.querySelector('.sdg-search');
    el.scope = ov.querySelector('[data-k=scope]');
    el.topic = ov.querySelector('[data-k=topic]');
    el.letters = ov.querySelector('.sdg-letters');
    el.list = ov.querySelector('.sdg-list');
    el.seg = ov.querySelector('.sdg-seg');

    ov.addEventListener('click', function (e) {
      if (e.target === ov || e.target.closest('.sdg-close')) return close();
      var b = e.target.closest('button');
      if (!b) return;
      if (b.dataset.scope) { S.scope = b.dataset.scope; render(); }
      else if (b.dataset.topic !== undefined) { S.topic = (S.topic === b.dataset.topic || !b.dataset.topic) ? null : b.dataset.topic; render(); }
      else if (b.dataset.mode) { S.mode = b.dataset.mode; render(); }
      else if (b.dataset.letter) {
        var g = el.list.querySelector('[data-group="' + b.dataset.letter + '"]');
        if (g) el.list.scrollTop = g.offsetTop - el.list.offsetTop - 4;
      }
    });
    el.search.addEventListener('input', function () { S.q = el.search.value.trim().toLowerCase(); render(); });
    document.addEventListener('keydown', function (e) {
      if (!el.ov.hidden && e.key === 'Escape') close();
    });
  }

  function scopeTest(t) {
    if (S.scope === 'all') return true;
    if (S.scope === 'post') return t.posts.indexOf(+POST) >= 0;
    return inCat(t, S.scope);
  }

  function render() {
    var terms = D.terms;
    var inScope = terms.filter(scopeTest);
    var shown = inScope.filter(function (t) {
      return (!S.topic || t.topics.indexOf(S.topic) >= 0) && (!S.q || t._q.indexOf(S.q) >= 0);
    });

    // 범위 칩
    var cats = {};
    terms.forEach(function (t) { for (var c in t._cats) cats[c] = (cats[c] || 0) + 1; });
    var catList = Object.keys(cats).sort(function (a, b) {
      var ia = CAT_ORDER.indexOf(a), ib = CAT_ORDER.indexOf(b);
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b);
    });
    var h = chip('scope', 'all', '전체', terms.length);
    if (POST) h += chip('scope', 'post', '이 글', terms.filter(function (t) { return t.posts.indexOf(+POST) >= 0; }).length);
    if (PAGE_CAT && !cats[PAGE_CAT] && PAGE_CAT.indexOf('/') < 0) {
      h += chip('scope', PAGE_CAT, PAGE_CAT, terms.filter(function (t) { return inCat(t, PAGE_CAT); }).length);
    }
    catList.forEach(function (c) { h += chip('scope', c, subName(c), cats[c]); });
    el.scope.innerHTML = h;

    // 주제 칩
    var tc = {};
    inScope.forEach(function (t) { t.topics.forEach(function (x) { tc[x] = (tc[x] || 0) + 1; }); });
    h = chipT('', '전체', null);
    D.topics.forEach(function (tp) { if (tc[tp.id]) h += chipT(tp.id, tp.label, tc[tp.id]); });
    el.topic.innerHTML = h;

    // 색인
    [].forEach.call(el.seg.children, function (b) { b.setAttribute('aria-pressed', b.dataset.mode === S.mode); });
    var key = S.mode === 'ko' ? '_ko' : '_en';
    var nameA = S.mode === 'ko' ? 'ko' : 'en';
    var letters = S.mode === 'ko' ? KO_LETTERS : EN_LETTERS;
    shown.sort(function (a, b) {
      var la = letters.indexOf(a[key]), lb = letters.indexOf(b[key]);
      return la - lb || (a[nameA] || a.ko).localeCompare(b[nameA] || b.ko, S.mode === 'ko' ? 'ko' : 'en');
    });
    var has = {};
    shown.forEach(function (t) { has[t[key]] = 1; });
    el.letters.innerHTML = letters.map(function (l) {
      return '<button type="button" data-letter="' + esc(l) + '"' + (has[l] ? '' : ' disabled') + '>' + esc(l) + '</button>';
    }).join('');

    // 목록
    var out = '', cur = null;
    shown.forEach(function (t) {
      if (t[key] !== cur) { cur = t[key]; out += '<div class="sdg-group" data-group="' + esc(cur) + '">' + esc(cur) + '</div>'; }
      out += termHTML(t);
    });
    el.list.innerHTML = out || '<div class="sdg-empty">조건에 맞는 용어가 없습니다.</div>';
    el.count.textContent = shown.length + '개';
  }

  function chip(k, v, label, n) {
    var on = S[k] === v;
    return '<button type="button" class="sdg-chip" data-' + k + '="' + esc(v) + '" aria-pressed="' + on + '">' +
      esc(label) + (n != null ? '<small>' + n + '</small>' : '') + '</button>';
  }
  function chipT(v, label, n) {
    var on = (S.topic || '') === v;
    return '<button type="button" class="sdg-chip" data-topic="' + esc(v) + '" aria-pressed="' + on + '">' +
      esc(label) + (n != null ? '<small>' + n + '</small>' : '') + '</button>';
  }
  function termHTML(t) {
    var first = S.mode === 'ko' ? t.ko : (t.en || t.ko);
    var second = S.mode === 'ko' ? t.en : t.ko;
    var h = '<article class="sdg-term"><div class="sdg-term-h"><b>' + hl(first, S.q) + '</b>' +
      (second && second !== first ? '<span class="sdg-en">' + hl(second, S.q) + '</span>' : '') + '</div>' +
      '<p>' + hl(t.def, S.q) + '</p><div class="sdg-meta">';
    t.topics.forEach(function (x) { h += '<span class="sdg-tp">' + esc(D._topicLabel[x] || x) + '</span>'; });
    t.posts.forEach(function (p) {
      var m = D.posts[p];
      if (!m) return;
      if (String(p) === POST) h += '<span class="sdg-here">현재 글</span>';
      else h += '<a href="/' + p + '">' + esc(m.title) + '</a>';
    });
    return h + '</div></article>';
  }

  function open(opts) {
    opts = opts || {};
    lastFocus = document.activeElement;
    load().then(function () {
      buildModal();
      S.scope = opts.scope || 'all';
      S.topic = null;
      S.q = '';
      el.search.value = '';
      render();
      el.ov.hidden = false;
      document.documentElement.classList.add('sdg-lock');
      el.list.scrollTop = 0;
      if (window.matchMedia('(min-width: 768px)').matches) el.search.focus();
      else el.list.focus();
    }).catch(function () {
      alertLoadFail();
    });
  }
  function close() {
    el.ov.hidden = true;
    document.documentElement.classList.remove('sdg-lock');
    if (location.hash === '#glossary') history.replaceState(null, '', location.pathname + location.search);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  function alertLoadFail() {
    if (window.console) console.warn('[단어장] 데이터를 불러오지 못했습니다.');
  }
  function btn(label) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'sdg-btn';
    b.innerHTML = '<span class="sdg-ico" aria-hidden="true"></span>' + esc(label);
    return b;
  }

  /* ---------- 페이지에 붙이기 ---------- */
  function addMenu() {
    var ul = document.querySelector('.area-gnb nav ul');
    if (!ul || ul.querySelector('.sdg-menu')) return;
    var li = document.createElement('li');
    li.className = 'sdg-menu';
    li.innerHTML = '<a href="#glossary">단어장</a>';
    li.firstChild.addEventListener('click', function (e) { e.preventDefault(); open({ scope: POST ? 'post' : (PAGE_CAT || 'all') }); });
    var last = ul.querySelector('li.last');
    ul.insertBefore(li, last || null);
  }

  // 모바일 하단 바(sd: mobile bottom nav)에 [단어장] 추가: 카테고리 다음 칸
  function addBottomNav(tries) {
    var nav = document.querySelector('.sd-bottom-nav');
    if (!nav) { if ((tries || 0) < 20) setTimeout(function () { addBottomNav((tries || 0) + 1); }, 150); return; }
    if (nav.querySelector('.sdg-bnav')) return;
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'sdg-bnav';
    b.innerHTML = '<span class="ic sdg-bico" aria-hidden="true"></span>단어장';
    b.addEventListener('click', function () { open({ scope: POST ? 'post' : (PAGE_CAT || 'all') }); });
    var menu = nav.querySelector('[data-act=menu]');
    nav.insertBefore(b, menu ? menu.nextSibling : nav.firstChild);
  }

  function addCategoryButton() {
    if (!PAGE_CAT) return;
    var h2 = document.querySelector('.area-common .title-search') || document.querySelector('.title-search');
    if (!h2 || h2.querySelector('.sdg-btn')) return;
    load().then(function () {
      var n = D.terms.filter(function (t) { return inCat(t, PAGE_CAT); }).length;
      if (!n) return;
      var b = btn('단어장 ' + n);
      b.setAttribute('aria-label', subName(PAGE_CAT) + ' 단어장 열기, 용어 ' + n + '개');
      b.addEventListener('click', function () { open({ scope: PAGE_CAT }); });
      h2.classList.add('sdg-has-btn');
      h2.appendChild(b);
    }).catch(alertLoadFail);
  }

  function addPostBox() {
    if (!POST) return;
    var view = document.querySelector('.article-view');
    if (!view || view.querySelector('.sdg-post')) return;
    load().then(function () {
      var list = D.terms.filter(function (t) { return t.posts.indexOf(+POST) >= 0; });
      if (!list.length) return;
      var box = document.createElement('section');
      box.className = 'sdg-post';
      box.setAttribute('aria-label', '미리 보는 단어장');
      box.innerHTML =
        '<div class="sdg-post-h"><span class="sdg-post-t">미리 보는 단어장</span>' +
        '<span class="sdg-post-n">' + list.length + '개</span></div>' +
        '<p class="sdg-post-sub">이 글에 나오는 용어입니다. 눌러서 뜻을 먼저 확인해 보세요.</p>' +
        '<div class="sdg-post-chips">' + list.map(function (t) {
          return '<button type="button" class="sdg-chip" aria-pressed="false" data-i="' + t._i + '">' + esc(t.ko) + '</button>';
        }).join('') + '</div>' +
        '<div class="sdg-post-def" hidden aria-live="polite"></div>';
      var more = btn('단어장 열기');
      box.querySelector('.sdg-post-h').appendChild(more);
      more.addEventListener('click', function () { open({ scope: 'post' }); });
      var def = box.querySelector('.sdg-post-def');
      box.querySelector('.sdg-post-chips').addEventListener('click', function (e) {
        var b = e.target.closest('.sdg-chip');
        if (!b) return;
        var on = b.getAttribute('aria-pressed') === 'true';
        [].forEach.call(this.children, function (x) { x.setAttribute('aria-pressed', 'false'); });
        if (on) { def.hidden = true; return; }
        b.setAttribute('aria-pressed', 'true');
        var t = D.terms[+b.dataset.i];
        def.innerHTML = '<b>' + esc(t.ko) + '</b>' + (t.en && t.en !== t.ko ? '<span class="sdg-en">' + esc(t.en) + '</span>' : '') + esc(t.def);
        def.hidden = false;
      });
      view.insertBefore(box, view.firstChild);
    }).catch(alertLoadFail);
  }

  function init() {
    addMenu();
    addBottomNav();
    addCategoryButton();
    addPostBox();
    if (location.hash === '#glossary') open({ scope: POST ? 'post' : (PAGE_CAT || 'all') });
    window.addEventListener('hashchange', function () { if (location.hash === '#glossary') open({ scope: POST ? 'post' : (PAGE_CAT || 'all') }); });
  }
  window.sdGlossaryOpen = open;
  if (document.readyState !== 'loading') init();
  else document.addEventListener('DOMContentLoaded', init);
})();
