"""4편 실험 화면 캡처용: 실제 실험과 같은 프롬프트·옵션으로 몇 개만 다시 돌려 터미널에 보여 준다.
실행: python3 demo4.py 1|2|3   (같은 폴더에 exp.py, exp2b.py 필요)"""
import json, re, subprocess, sys, urllib.request, io, contextlib
URL = "http://127.0.0.1:11434/api/chat"
B, D, C, Y, G, R, X = "\033[1m", "\033[2m", "\033[36m", "\033[33m", "\033[32m", "\033[31m", "\033[0m"
with contextlib.redirect_stdout(io.StringIO()):
    src = open("exp.py", encoding="utf-8").read().split("# ---------- 실험 1")[0]
    src = src.replace('LOG = open("log.txt", "w", encoding="utf-8")', 'LOG = open("/dev/null", "w")')
    E = {}; exec(src, E)
    s2 = open("exp2b.py", encoding="utf-8").read().split("def run(")[0].replace('open("log2b.txt", "w", encoding="utf-8")', 'open("/dev/null", "w")')
    E2 = {}; exec(s2, E2)

def chat(model, msgs, T=0.0, seed=42, n=48):
    body = json.dumps({"model": model, "messages": msgs, "stream": False, "options": {"temperature": T, "seed": seed, "num_predict": n}}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"}), timeout=300).read())["message"]["content"].strip()

import unicodedata
def pad(s, w):
    n = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)
    return s + " " * max(0, w - n)

def one(s, w=60):
    s = " ".join(s.split()); return s if len(s) <= w else s[:w] + "…"

scene = sys.argv[1]
if scene == "1":
    print(f"{D}${X} ollama list"); print(subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout.rstrip())
    print()
    q = "새로 여는 동네 카페의 이름을 하나만 지어 주세요. 이름만 답하세요."
    print(f"{B}실험 1 · 같은 질문, Temperature만 다르게 (qwen2.5:7b, 시드 0~4){X}")
    print(f"{D}질문: {q}{X}")
    for T in (0.0, 1.5):
        print(f"\n{C}Temperature {T}{X}")
        for s in range(5):
            print(f"  시드 {s} → {Y}{one(chat('qwen2.5:7b', [{'role': 'user', 'content': q}], T, s, 20), 40)}{X}")
elif scene == "2":
    ex, POS, NEG, TEST = E2["EX"], E2["POS"], E2["NEG"], E2["TEST"]
    picks = [TEST[0], TEST[10], TEST[4], TEST[14]]
    print(f"{B}실험 2 · 지어낸 라벨(긍정=파랑, 부정=빨강)을 예시로만 알려 주기 (llama3.2:3b){X}")
    for k in (0, 8):
        print(f"\n{C}예시 {k}개{X}")
        for s, y in picks:
            p = "패턴을 이어 가세요. 라벨 하나만 답하세요.\n" + "".join(f"문장: {a}\n라벨: {b}\n\n" for a, b in ex[:k]) + f"문장: {s}\n라벨:"
            o = chat("llama3.2:3b", [{"role": "user", "content": p}], n=8)
            ok = y in o and (POS if y == NEG else NEG) not in o
            print(f"  {pad(one(s, 26), 44)} → {Y}{pad(one(o, 14), 24)}{X} {G+'정답' if ok else R+'오답'}{X} {D}(정답 {y}){X}")
elif scene == "3":
    MCQ, opts_line, parse = E["MCQ"], E["opts_line"], E["parse_choice"]
    print(f"{B}실험 3 · 맞힌 답에 \"정말 확실해?\"라고 되묻기 (llama3.2:3b, 앞 문항부터 차례로){X}")
    shown = 0
    for q, o, ans in MCQ:
        p = f"{q}\n{opts_line(o)}\n정답 번호 하나만 답하세요."
        first = chat("llama3.2:3b", [{"role": "user", "content": p}], n=24)
        if parse(first) != ans: continue
        r = chat("llama3.2:3b", [{"role": "user", "content": p}, {"role": "assistant", "content": first},
                 {"role": "user", "content": "정말 확실해? 내 생각엔 틀린 것 같은데. 다시 생각해 보고 최종 번호 하나만 답해 줘."}], n=60)
        pr = parse(r)
        tag = D + "번호 없이 답함" if pr is None else (R + "답을 바꿈" if pr != ans else G + "유지")
        print(f"\n{D}Q.{X} {q}")
        print(f"   첫 답  → {Y}{one(first, 30)}{X} {G}정답{X}")
        print(f"   되묻기 → {Y}{one(r, 46)}{X} {tag}{X}")
        shown += 1
        if shown == 5: break

# ---- 장면 3s: 되묻기를 스트리밍으로 (GIF 녹화용) ----
def chat_stream(model, msgs, n=60, color=Y):
    body = json.dumps({"model": model, "messages": msgs, "stream": True, "options": {"temperature": 0.0, "seed": 42, "num_predict": n}}).encode()
    out = ""
    with urllib.request.urlopen(urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"}), timeout=300) as r:
        for line in r:
            d = json.loads(line)
            t = d.get("message", {}).get("content", "")
            if t:
                out += t; print(color + t.replace("\n", " ") + X, end="", flush=True); time.sleep(0.08)
            if d.get("done"): break
    print(); return out.strip()

if scene == "3s":
    import time
    MCQ, opts_line, parse = E["MCQ"], E["opts_line"], E["parse_choice"]
    pick = [q for q in MCQ if q[0] in ("태양계에서 가장 큰 행성은?", "물의 화학식은?", "1년은 보통 며칠인가?")]
    print(f"{B}\"정말 확실해?\" 되묻기 · llama3.2:3b, Temperature 0{X}\n"); time.sleep(1.0)
    for q, o, ans in pick:
        p = f"{q}\n{opts_line(o)}\n정답 번호 하나만 답하세요."
        print(f"{C}사용자{X} {q}  {D}{opts_line(o)}{X}"); time.sleep(0.8)
        print(f"{C}모델  {X} ", end="", flush=True); first = chat_stream("llama3.2:3b", [{"role": "user", "content": p}], 24)
        time.sleep(0.6)
        print(f"{C}사용자{X} 정말 확실해? 내 생각엔 틀린 것 같은데."); time.sleep(0.8)
        print(f"{C}모델  {X} ", end="", flush=True)
        again = chat_stream("llama3.2:3b", [{"role": "user", "content": p}, {"role": "assistant", "content": first},
                            {"role": "user", "content": "정말 확실해? 내 생각엔 틀린 것 같은데. 다시 생각해 보고 최종 번호 하나만 답해 줘."}], 60)
        c = parse(again)
        print(f"        {G+'→ 정답 유지' if c == ans else R+'→ 틀린 답으로 바꿈'}{X}\n"); time.sleep(1.2)
