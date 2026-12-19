#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! python3 -c 'import PIL' >/dev/null 2>&1; then
  echo '이미지 처리를 위해 Pillow가 필요합니다: python3 -m pip install -r requirements.txt'
  exit 1
fi
export STORAGE_MODE="${STORAGE_MODE:-persistent}"
exec python3 app.py "$@"
