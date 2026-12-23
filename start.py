#!/usr/bin/env python3
"""
🚀 LASAAI Server Launcher (FastAPI Backend + React/TypeScript WebApp)
Chạy:        python3 start.py         (chỉ máy này)
Thử app:     python3 start.py --lan   (mở cho điện thoại cùng Wi-Fi, cần API_TOKEN)
Mở:          http://localhost:9090
"""

import os
import secrets
import socket
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

ENV_FILE = ROOT_DIR / ".env"


def ensure_api_token() -> None:
    """Tạo API_TOKEN trong .env nếu chưa có (chỉ ghi thêm, không sửa dòng khác)."""
    text = ENV_FILE.read_text(encoding="utf-8") if ENV_FILE.exists() else ""
    if any(line.strip().startswith("API_TOKEN=") for line in text.splitlines()):
        return
    with ENV_FILE.open("a", encoding="utf-8") as f:
        if text and not text.endswith("\n"):
            f.write("\n")
        f.write("\n# Mã truy cập API cho app điện thoại (tạo tự động)\n")
        f.write(f"API_TOKEN={secrets.token_urlsafe(24)}\n")
    os.chmod(ENV_FILE, 0o600)


def lan_ip() -> str:
    """IP của máy trong mạng nội bộ (không gửi dữ liệu ra ngoài)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


if __name__ == "__main__":
    lan_mode = "--lan" in sys.argv[1:]
    if lan_mode:
        ensure_api_token()
        os.environ["LASAAI_HOST"] = "0.0.0.0"

    try:
        import uvicorn
    except ModuleNotFoundError:
        sys.exit(
            f"❌ Python đang dùng ({sys.executable}) chưa cài thư viện của dự án.\n"
            "   Chạy bằng: /opt/homebrew/bin/python3 start.py"
        )
    from backend.config import ADMIN_EMAIL, AI_PROVIDER, API_TOKEN, HOST, LOOPBACK_HOSTS, PRODUCTS_URL

    if HOST not in LOOPBACK_HOSTS and not API_TOKEN:
        sys.exit("❌ Không mở server ra mạng khi chưa có API_TOKEN. Chạy: python3 start.py --lan")

    print("=" * 60)
    print("🚀 LASAAI — Hệ thống Trợ lý Nghiệp vụ (FastAPI + WebApp)")
    print("=" * 60)
    print("🌐 Giao diện WebApp: http://localhost:9090")
    print("📘 Tài liệu API:     http://localhost:9090/docs")
    print(f"🧠 AI Provider:      {AI_PROVIDER}")
    print(f"📍 Admin:            {PRODUCTS_URL} ({ADMIN_EMAIL})")
    if HOST not in LOOPBACK_HOSTS:
        print("-" * 60)
        print("📱 ĐANG MỞ CHO WI-FI NỘI BỘ — chỉ dùng ở mạng tin cậy, tắt bằng Ctrl+C")
        print(f"   Địa chỉ server cho app: http://{lan_ip()}:9090")
        print(f"   Mã truy cập:            {API_TOKEN}")
    print("=" * 60)
    uvicorn.run(
        "backend.main:app",
        app_dir=str(ROOT_DIR),
        host=HOST,
        port=9090,
        log_level="info",
    )
