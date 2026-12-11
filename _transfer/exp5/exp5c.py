"""실험 C 재실행: 유명인과 겹치지 않는 이름으로. 결과 results5c.json, log5c.txt"""
import json, random, re, urllib.request, time
src = open("exp5.py", encoding="utf-8").read()
pre = src.split("R = {\"time\"")[0].replace('LOG = open("log5.txt", "w", encoding="utf-8")', 'LOG = open("log5c.txt", "w", encoding="utf-8")')
pre = pre.replace('NAMES = ["김민수", "이지은", "박서준", "최유나", "정하늘", "강도윤", "윤서아", "임재현", "한소희", "오세훈"]',
                  'NAMES = ["김민수", "이서연", "박준호", "최유나", "정다은", "강민재", "윤서아", "임채원", "한지우", "오현석"]')
assert "오현석" in pre
pre = pre.split('exec(open("mcq.py"')[0]
exec(pre)
R = {"time": time.strftime("%Y-%m-%d %H:%M"), "names": NAMES}
for m in ["qwen2.5:7b", "llama3.2:3b"]:
    c = {}; bad = []
    for name, f in C.items():
        sc = []
        for x in SENTS:
            o = chat(m, f(x["s"]), n=120); s = score_c(o, x["gold"]); sc.append(s)
            if not s["fields"] and name != "JSON으로만 요청": bad.append([name, x["s"], o])
        c[name] = {k: sum(s[k] for s in sc) / 20 for k in ("strict", "loose", "fields")}
    R[m] = c; R[m + "_bad"] = bad
    print(m, json.dumps(c, ensure_ascii=False), flush=True)
    for b in bad: print("  틀림:", b, flush=True)
json.dump(R, open("results5c.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE")
