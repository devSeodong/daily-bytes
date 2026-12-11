"""캡처용: results5e.json 표 + Llama 3B 틀린 답 예시"""
import json, random
src = open("exp5e.py", encoding="utf-8").read().split("def chat")[0]
exec(src.replace('LOG = open("log5e.txt", "w", encoding="utf-8")', ""))
R = json.load(open("results5e.json", encoding="utf-8"))
L = [json.loads(l) for l in open("log5e.txt", encoding="utf-8")]
print(f"실험 E2 결과 ({R['time']}, 자료 {R['chars']:,}자, 도시 60곳, 문단마다 다른 암호)\n")
print("맞힌 수 /8          Qwen 7B   Llama 3B")
for q in ("질문 뒤", "질문 앞"):
    for p in ("처음", "가운데", "끝"):
        k = f"{q}·{p}"
        print(f"  {k}" + " " * (16 - 2 * len(k)) + f"{round(R['qwen2.5:7b'][k]*8):>6}    {round(R['llama3.2:3b'][k]*8):>6}")
print("\nLlama 3B, 질문 앞 조건에서 틀린 답 (예시)")
for k, (pos, s) in enumerate([(p, s) for p in ("처음", "가운데", "끝") for s in range(8)]):
    if s != 0: continue
    r = random.Random(100 + s); codes = [r.randint(1000, 9999) for _ in CITIES]
    idx = {"처음": 1, "가운데": 30, "끝": 58}[pos]; o = L[72 + k]["o"]
    w = [i + 1 for i, c in enumerate(codes) if str(c) in o]
    print(f"  {CITIES[idx]}시(자료 {idx+1}) 정답 {codes[idx]} -> 답 {o}  = 자료 {w[0]}({CITIES[w[0]-1]}시)의 암호")
print("\n틀린 22번 모두 자료 1의 암호를 답함")
