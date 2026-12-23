#!/usr/bin/env zsh
set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

echo "🔨 Đang build WebApp..."
npm --prefix "$ROOT_DIR/webapp" run build

echo "📱 Đang đồng bộ sang Capacitor Mobile..."
npm --prefix "$ROOT_DIR/webapp" run mobile:copy || true

echo "🛑 Đang dừng server cũ trên cổng 9090 (nếu có)..."
OLD_PIDS=$(lsof -ti :9090 2>/dev/null || true)
if [[ -n "$OLD_PIDS" ]]; then
  kill $OLD_PIDS 2>/dev/null || true
  sleep 1
fi

echo "🚀 Đang khởi động lại LASAAI tại http://localhost:9090 ..."
exec python3 "$ROOT_DIR/start.py"

