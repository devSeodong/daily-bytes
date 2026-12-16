# 맥 미니 실행 중 고친 내용 (실험 설계·문장·프롬프트·모델·수치는 그대로)

1. run.sh: 기본 python3가 3.15라 scikit-image/torch 휠이 없어 설치 실패 → venv를 `python3.12 -m venv`로 생성.
2. exp8.py `chat()`: Ollama 0.40.21이 같은 토큰 반복 시 HTTP 500 `prediction aborted, token repeat limit reached`로 중단.
   qwen2.5:7b, RAG 없이 "결혼하면 휴가를 며칠 주나요?"(E4)에서 재현됨(temperature 0, seed 42 결정적).
   → 같은 요청을 stream=True로 다시 보내 중단 전까지의 출력을 받고 끝에 `[중단: …]` 표시를 붙여 기록. 해당 1건만 발생.
3. exp9_clip.py `pil()`: skimage 풀 이미지 중 bool(흑백 마스크) 배열이 있어 numpy bool 뺄셈 TypeError
   → bool이면 uint8 0/255로 변환하는 한 줄 추가.

수정본은 *.patched.py / run.patched.sh 로 함께 넣음.
