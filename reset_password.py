#!/usr/bin/env python3
"""Đặt lại mật khẩu đăng nhập LASAAI khi quên. Chạy ngay trên máy chứa app.

    python3 reset_password.py            (tài khoản admin)
    python3 reset_password.py kienit     (tài khoản khác)
"""

import getpass
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend.services import user_service as U  # noqa: E402


def main(argv: list[str]) -> int:
    username = (argv[0] if argv else "admin").strip().lower()
    if not U.USERS_DB_PATH.exists():
        print(f"Không thấy dữ liệu tài khoản: {U.USERS_DB_PATH}")
        return 1
    with U._connect() as conn:
        user = conn.execute("SELECT * FROM users WHERE lower(username) = ?", (username,)).fetchone()
    if not user:
        print(f"Không có tài khoản '{username}'.")
        return 1

    print(f"Đặt lại mật khẩu cho: {user['username']} ({user['full_name']})")
    password = getpass.getpass("Mật khẩu mới (khi gõ không hiện chữ): ")
    if len(password) < 6:
        print("Mật khẩu phải có ít nhất 6 ký tự. Chưa đổi gì.")
        return 1
    if password != getpass.getpass("Nhập lại mật khẩu mới: "):
        print("Hai lần nhập không giống nhau. Chưa đổi gì.")
        return 1

    with U._connect() as conn:
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (U.hash_password(password), user["id"]))
        conn.execute("UPDATE password_resets SET used = 1 WHERE user_id = ? AND used = 0", (user["id"],))
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))
        conn.commit()
    print("Đã đổi mật khẩu. Các máy đang đăng nhập tài khoản này phải đăng nhập lại.")
    if not user["is_active"] or user["employment_status"] == "Nghỉ việc":
        print("Lưu ý: tài khoản đang bị khóa hoặc đã nghỉ việc nên vẫn chưa đăng nhập được.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (KeyboardInterrupt, EOFError):
        print("\nĐã hủy, chưa đổi gì.")
        sys.exit(1)
