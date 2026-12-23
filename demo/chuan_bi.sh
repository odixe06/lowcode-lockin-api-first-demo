#!/usr/bin/env bash
# Chạy một lần trước buổi trình bày: cài Node-RED đã pin rồi chạy mọi kiểm tra của repo.
set -euo pipefail
cd "$(dirname "$0")/.."
for tool in python3 node npm; do
  command -v "$tool" >/dev/null || { echo "Thiếu $tool"; exit 1; }
done
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' || { echo "Cần Python 3.10 trở lên"; exit 1; }
[ -x .runtime/node_modules/.bin/node-red ] || npm install --no-fund --no-audit --prefix .runtime node-red@4.1.0
python3 -m unittest discover -p 'test_*.py'
python3 scripts/check_demo.py
echo "SẴN SÀNG. Trình diễn: python3 demo/chay_demo.py"
