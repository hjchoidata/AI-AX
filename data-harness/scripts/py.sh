#!/usr/bin/env sh
# 파이썬 실행기: python3가 없으면 python(윈도우)을 쓴다.
if command -v python3 >/dev/null 2>&1 && python3 -c "import sys" >/dev/null 2>&1; then
  exec python3 "$@"
else
  exec python "$@"
fi
