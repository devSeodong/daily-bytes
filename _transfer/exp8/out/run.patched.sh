#!/bin/bash
# 맥 미니에서 실행: bash run.sh  (Ollama 실행 중이어야 함)
set -x
cd "$(dirname "$0")"
python3.12 -m venv .venv 2>/dev/null; source .venv/bin/activate
pip install -q numpy open_clip_torch torch pillow scikit-image
python3 exp8.py > out8.txt 2>&1
python3 exp9_clip.py > out9.txt 2>&1
tail -3 out8.txt out9.txt
