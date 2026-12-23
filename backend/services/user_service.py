"""LASAAI Backend — Quản lý Nhân sự, Tài khoản, Phiên đăng nhập & Phân quyền Module (SQLite)"""

import hashlib
import hmac
import json
import secrets
import sqlite3
import time
from datetime import datetime
from typing import Optional

from backend.config import DATA_DIR

USERS_DB_PATH = DATA_DIR / "users.db"
SESSION_TTL_SECONDS = 14 * 24 * 3600  # 14 ngày
RESET_CODE_TTL_SECONDS = 15 * 60      # 15 phút

ALL_MODULES = [
    "overview",
    "board",
    "business",
    "accounting",
    "warehouse",
    "hr",
    "marketing",
    "reports",
    "settings",
]


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(USERS_DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_hex.encode("utf-8"), 200_000)
    return f"{salt_hex}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if "$" not in stored_hash:
        return False
    salt_hex, _ = stored_hash.split("$", 1)
    expected = hash_password(password, salt_hex)
    return hmac.compare_digest(expected.encode("utf-8"), stored_hash.encode("utf-8"))


def _row_to_public_user(row: sqlite3.Row) -> dict:
    try:
        mods = json.loads(row["allowed_modules"] or "[]")
    except Exception:
        mods = ["overview"]
    if row["role"] == "admin" or "*" in mods:
        effective_mods = list(ALL_MODULES)
    else:
        effective_mods = [m for m in mods if m in ALL_MODULES]
        if not effective_mods:
            effective_mods = ["overview"]

    keys = row.keys()
    return {
        "id": row["id"],
        "username": row["username"],
        "email": row["email"],
        "full_name": row["full_name"],
        "title": row["title"],
        "department": row["department"] if "department" in keys else "Kinh doanh",
        "salary": int(row["salary"]) if "salary" in keys and row["salary"] is not None else 0,
        "employment_status": row["employment_status"] if "employment_status" in keys else "Đang làm",
        "crm_account": row["crm_account"] if "crm_account" in keys and row["crm_account"] else "",
        "phone": row["phone"] if "phone" in keys and row["phone"] else "",
        "role": row["role"],
        "allowed_modules": effective_mods,
        "is_active": bool(row["is_active"]),
        "created_at": row["created_at"],
    }


def _ensure_hr_columns(conn: sqlite3.Connection) -> None:
    cols = {r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()}
    if "department" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN department TEXT NOT NULL DEFAULT 'Kinh doanh'")
    if "salary" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN salary INTEGER NOT NULL DEFAULT 0")
    if "employment_status" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN employment_status TEXT NOT NULL DEFAULT 'Đang làm'")
    if "crm_account" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN crm_account TEXT NOT NULL DEFAULT ''")
    if "phone" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN phone TEXT NOT NULL DEFAULT ''")


def _ensure_leave_columns(conn: sqlite3.Connection) -> None:
    cols = {r[1] for r in conn.execute("PRAGMA table_info(leave_requests)").fetchall()}
    if "start_time" not in cols:
        conn.execute("ALTER TABLE leave_requests ADD COLUMN start_time TEXT NOT NULL DEFAULT '08:00'")
    if "end_time" not in cols:
        conn.execute("ALTER TABLE leave_requests ADD COLUMN end_time TEXT NOT NULL DEFAULT '17:30'")


def init_users_db() -> None:
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT '',
                department TEXT NOT NULL DEFAULT 'Kinh doanh',
                salary INTEGER NOT NULL DEFAULT 0,
                employment_status TEXT NOT NULL DEFAULT 'Đang làm',
                role TEXT NOT NULL DEFAULT 'staff',
                password_hash TEXT NOT NULL,
                allowed_modules TEXT NOT NULL DEFAULT '["overview"]',
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                created_at REAL NOT NULL,
                expires_at REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS password_resets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                code TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at REAL NOT NULL,
                used INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS leave_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                leave_type TEXT NOT NULL,
                start_date TEXT NOT NULL,
                start_time TEXT NOT NULL DEFAULT '08:00',
                end_date TEXT NOT NULL,
                end_time TEXT NOT NULL DEFAULT '17:30',
                days REAL NOT NULL DEFAULT 1,
                reason TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Chờ duyệt',
                approved_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
                approver_name TEXT NOT NULL DEFAULT '',
                decision_note TEXT NOT NULL DEFAULT '',
                decided_at TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            """
        )
        _ensure_hr_columns(conn)
        _ensure_leave_columns(conn)

        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count == 0:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            seeds = [
                (
                    "admin",
                    "admin@lasa.vn",
                    "Nguyễn Văn Hiếu",
                    "Tổng Giám đốc",
                    "Ban giám đốc",
                    45000000,
                    "Đang làm",
                    "admin",
                    hash_password("admin123"),
                    json.dumps(ALL_MODULES),
                    1,
                    now,
                ),
                (
                    "sale",
                    "sale@lasa.vn",
                    "Nguyễn Thị Mai Anh",
                    "Trưởng nhóm",
                    "Kinh doanh",
                    28000000,
                    "Đang làm",
                    "staff",
                    hash_password("sale123"),
                    json.dumps(["overview", "business"]),
                    1,
                    now,
                ),
                (
                    "ketoan",
                    "mai@lasa.vn",
                    "Trần Thị Mai",
                    "Kế toán trưởng",
                    "Kế toán",
                    32000000,
                    "Đang làm",
                    "manager",
                    hash_password("ketoan123"),
                    json.dumps(["overview", "accounting", "reports"]),
                    1,
                    now,
                ),
            ]
            conn.executemany(
                """
                INSERT INTO users (
                    username, email, full_name, title, department, salary, employment_status,
                    role, password_hash, allowed_modules, is_active, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                seeds,
            )
            conn.commit()
        else:
            # Bổ sung thông tin phòng ban & lương cho các tài khoản mẫu cũ nếu đang = 0
            defaults = [
                ("admin", "Ban giám đốc", 45000000),
                ("sale", "Kinh doanh", 28000000),
                ("ketoan", "Kế toán", 32000000),
            ]
            for uname, dept, sal in defaults:
                conn.execute(
                    "UPDATE users SET department = ?, salary = ? WHERE username = ? AND salary = 0",
                    (dept, sal, uname),
                )
            conn.commit()

        # Tạo 2 đơn nghỉ phép mẫu nếu chưa có đơn nào
        leave_count = conn.execute("SELECT COUNT(*) FROM leave_requests").fetchone()[0]
        if leave_count == 0:
            sale_row = conn.execute("SELECT id FROM users WHERE username = 'sale'").fetchone()
            kt_row = conn.execute("SELECT id FROM users WHERE username = 'ketoan'").fetchone()
            admin_row = conn.execute("SELECT id, full_name FROM users WHERE username = 'admin'").fetchone()
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            seed_leaves = []
            if sale_row:
                seed_leaves.append((
                    sale_row["id"],
                    "Nghỉ phép năm",
                    "2026-12-14",
                    "2026-12-15",
                    2,
                    "Giải quyết việc gia đình",
                    "Chờ duyệt",
                    None,
                    "",
                    "",
                    "",
                    now_str,
                ))
            if kt_row and admin_row:
                seed_leaves.append((
                    kt_row["id"],
                    "Nghỉ ốm",
                    "2026-12-10",
                    "2026-12-10",
                    1,
                    "Khám sức khỏe định kỳ",
                    "Đã duyệt",
                    admin_row["id"],
                    admin_row["full_name"],
                    "Đã phê duyệt",
                    now_str,
                    now_str,
                ))
            if seed_leaves:
                conn.executemany(
                    """
                    INSERT INTO leave_requests (
                        user_id, leave_type, start_date, end_date, days, reason,
                        status, approved_by, approver_name, decision_note, decided_at, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    seed_leaves,
                )
                conn.commit()


def authenticate_user(identifier: str, password: str) -> tuple[Optional[dict], Optional[str], Optional[str]]:
    ident = identifier.strip().lower()
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE lower(username) = ? OR lower(email) = ?",
            (ident, ident),
        ).fetchone()
        if not row or not verify_password(password, row["password_hash"]):
            return None, None, "Tên đăng nhập hoặc mật khẩu không chính xác."
        if row["employment_status"] == "Nghỉ việc" or not row["is_active"]:
            return None, None, "Tài khoản này đã bị khóa hoặc nhân sự đã nghỉ việc."

        token = secrets.token_urlsafe(32)
        now_ts = time.time()
        conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now_ts,))
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (token, row["id"], now_ts, now_ts + SESSION_TTL_SECONDS),
        )
        conn.commit()
        return _row_to_public_user(row), token, None


def get_user_by_token(token: str) -> Optional[dict]:
    if not token:
        return None
    now_ts = time.time()
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT u.* FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ? AND s.expires_at > ?
            """,
            (token, now_ts),
        ).fetchone()
        if not row or not row["is_active"] or row["employment_status"] == "Nghỉ việc":
            return None
        return _row_to_public_user(row)


def revoke_session(token: str) -> None:
    if not token:
        return
    with _connect() as conn:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()


def change_own_password(user_id: int, current_password: str, new_password: str, keep_token: str = "") -> Optional[str]:
    if len(new_password) < 6:
        return "Mật khẩu mới phải có ít nhất 6 ký tự."
    with _connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            return "Không tìm thấy tài khoản."
        if not verify_password(current_password, row["password_hash"]):
            return "Mật khẩu hiện tại không đúng."
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(new_password), user_id),
        )
        if keep_token:
            conn.execute("DELETE FROM sessions WHERE user_id = ? AND token != ?", (user_id, keep_token))
        else:
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
        conn.commit()
    return None


def list_all_users() -> list[dict]:
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM users ORDER BY id ASC").fetchall()
        return [_row_to_public_user(r) for r in rows]


def create_user_account(
    username: str,
    email: str,
    full_name: str,
    title: str,
    department: str,
    salary: int,
    employment_status: str,
    role: str,
    password: str,
    allowed_modules: list[str],
    is_active: bool = True,
    crm_account: str = "",
    phone: str = "",
) -> tuple[Optional[dict], Optional[str]]:
    uname = username.strip().lower()
    mail = email.strip().lower()
    if not uname or len(uname) < 2:
        return None, "Tên đăng nhập phải có ít nhất 2 ký tự."
    if len(password) < 6:
        return None, "Mật khẩu phải có ít nhất 6 ký tự."
    if role not in ("admin", "manager", "staff"):
        role = "staff"
    emp_status = employment_status if employment_status in ("Đang làm", "Thử việc", "Nghỉ việc") else "Đang làm"
    # Nhân viên nghỉ việc tự động khóa tài khoản
    effective_active = False if emp_status == "Nghỉ việc" else bool(is_active)
    clean_mods = ALL_MODULES if role == "admin" else ([m for m in allowed_modules if m in ALL_MODULES] or ["overview"])
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        with _connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO users (
                    username, email, full_name, title, department, salary, employment_status,
                    crm_account, phone, role, password_hash, allowed_modules, is_active, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    uname,
                    mail,
                    full_name.strip(),
                    title.strip(),
                    department.strip() or "Kinh doanh",
                    max(0, int(salary or 0)),
                    emp_status,
                    crm_account.strip(),
                    phone.strip(),
                    role,
                    hash_password(password),
                    json.dumps(clean_mods),
                    1 if effective_active else 0,
                    now,
                ),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
            return _row_to_public_user(row), None
    except sqlite3.IntegrityError:
        return None, "Tên đăng nhập hoặc email đã tồn tại."


def update_user_account(
    target_id: int,
    actor_id: int,
    email: str,
    full_name: str,
    title: str,
    department: str,
    salary: int,
    employment_status: str,
    role: str,
    allowed_modules: list[str],
    is_active: bool,
    new_password: Optional[str] = None,
    crm_account: str = "",
    phone: str = "",
) -> tuple[Optional[dict], Optional[str]]:
    if role not in ("admin", "manager", "staff"):
        role = "staff"
    emp_status = employment_status if employment_status in ("Đang làm", "Thử việc", "Nghỉ việc") else "Đang làm"
    effective_active = False if emp_status == "Nghỉ việc" else bool(is_active)

    if target_id == actor_id and (not effective_active or role != "admin"):
        return None, "Không thể tự khóa, tự chuyển Nghỉ việc hoặc tự hạ quyền Quản trị của chính mình."

    clean_mods = ALL_MODULES if role == "admin" else ([m for m in allowed_modules if m in ALL_MODULES] or ["overview"])

    with _connect() as conn:
        existing = conn.execute("SELECT * FROM users WHERE id = ?", (target_id,)).fetchone()
        if not existing:
            return None, "Không tìm thấy nhân viên / tài khoản."

        if existing["role"] == "admin" and (role != "admin" or not effective_active):
            other_admins = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin' AND is_active = 1 AND id != ?",
                (target_id,),
            ).fetchone()[0]
            if other_admins == 0:
                return None, "Hệ thống phải có ít nhất 1 tài khoản Quản trị đang hoạt động."

        if new_password:
            if len(new_password) < 6:
                return None, "Mật khẩu đặt lại phải có ít nhất 6 ký tự."
            conn.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (hash_password(new_password), target_id),
            )
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (target_id,))

        try:
            conn.execute(
                """
                UPDATE users
                SET email = ?, full_name = ?, title = ?, department = ?, salary = ?,
                    employment_status = ?, crm_account = ?, phone = ?, role = ?, allowed_modules = ?, is_active = ?
                WHERE id = ?
                """,
                (
                    email.strip().lower(),
                    full_name.strip(),
                    title.strip(),
                    department.strip() or "Kinh doanh",
                    max(0, int(salary or 0)),
                    emp_status,
                    crm_account.strip(),
                    phone.strip(),
                    role,
                    json.dumps(clean_mods),
                    1 if effective_active else 0,
                    target_id,
                ),
            )
            if not effective_active:
                conn.execute("DELETE FROM sessions WHERE user_id = ?", (target_id,))
            conn.commit()
        except sqlite3.IntegrityError:
            return None, "Email này đã được sử dụng bởi nhân viên khác."

        row = conn.execute("SELECT * FROM users WHERE id = ?", (target_id,)).fetchone()
        return _row_to_public_user(row), None


def delete_user_account(target_id: int, actor_id: int) -> Optional[str]:
    if target_id == actor_id:
        return "Không thể tự xóa tài khoản đang đăng nhập."
    with _connect() as conn:
        existing = conn.execute("SELECT * FROM users WHERE id = ?", (target_id,)).fetchone()
        if not existing:
            return "Không tìm thấy nhân viên."
        if existing["role"] == "admin":
            other_admins = conn.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin' AND is_active = 1 AND id != ?",
                (target_id,),
            ).fetchone()[0]
            if other_admins == 0:
                return "Không thể xóa tài khoản Quản trị duy nhất của hệ thống."
        conn.execute("DELETE FROM users WHERE id = ?", (target_id,))
        conn.commit()
    return None


def create_password_reset_request(identifier: str) -> tuple[bool, str, str]:
    ident = identifier.strip().lower()
    if not ident:
        return False, "Vui lòng nhập tên đăng nhập hoặc email.", "none"

    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE lower(username) = ? OR lower(email) = ?",
            (ident, ident),
        ).fetchone()
        if not row:
            return False, "Không tìm thấy tài khoản khớp với tên đăng nhập hoặc email này.", "none"
        if not row["is_active"] or row["employment_status"] == "Nghỉ việc":
            return False, "Tài khoản này đang bị khóa hoặc đã nghỉ việc.", "none"

        now_ts = time.time()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        code = f"{secrets.randbelow(900000) + 100000}"

        conn.execute("UPDATE password_resets SET used = 1 WHERE user_id = ? AND used = 0", (row["id"],))
        conn.execute(
            """
            INSERT INTO password_resets (user_id, code, created_at, expires_at, used)
            VALUES (?, ?, ?, ?, 0)
            """,
            (row["id"], code, now_str, now_ts + RESET_CODE_TTL_SECONDS),
        )
        conn.commit()
        print(f"🔑 [QUÊN MẬT KHẨU] Tài khoản @{row['username']} ({row['email']}) — Mã OTP: {code} (15 phút)")

    return (
        True,
        "Đã tạo mã xác nhận 6 số (hiệu lực 15 phút). Liên hệ Quản trị viên để nhận mã trong mục Nhân sự → Nhân viên & Tài khoản.",
        "admin",
    )


def verify_and_reset_password(identifier: str, code: str, new_password: str) -> Optional[str]:
    ident = identifier.strip().lower()
    clean_code = code.strip()
    if len(new_password) < 6:
        return "Mật khẩu mới phải có ít nhất 6 ký tự."
    if not clean_code:
        return "Vui lòng nhập mã xác nhận 6 số."

    now_ts = time.time()
    with _connect() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE lower(username) = ? OR lower(email) = ?",
            (ident, ident),
        ).fetchone()
        if not user or not user["is_active"] or user["employment_status"] == "Nghỉ việc":
            return "Tài khoản không hợp lệ hoặc đã bị khóa."

        reset_row = conn.execute(
            """
            SELECT * FROM password_resets
            WHERE user_id = ? AND used = 0 AND expires_at > ?
            ORDER BY id DESC LIMIT 1
            """,
            (user["id"], now_ts),
        ).fetchone()
        if not reset_row or not hmac.compare_digest(reset_row["code"], clean_code):
            return "Mã xác nhận không đúng hoặc đã hết hạn."

        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(new_password), user["id"]),
        )
        conn.execute("UPDATE password_resets SET used = 1 WHERE id = ?", (reset_row["id"],))
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))
        conn.commit()
    return None


def list_pending_reset_requests() -> list[dict]:
    now_ts = time.time()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT r.id, r.code, r.created_at, r.expires_at,
                   u.username, u.full_name, u.email
            FROM password_resets r
            JOIN users u ON u.id = r.user_id
            WHERE r.used = 0 AND r.expires_at > ?
            ORDER BY r.id DESC
            """,
            (now_ts,),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "username": r["username"],
                "full_name": r["full_name"],
                "email": r["email"],
                "code": r["code"],
                "created_at": r["created_at"],
                "expires_in_minutes": max(1, int((r["expires_at"] - now_ts) / 60)),
            }
            for r in rows
        ]


def can_approve_leaves(user: dict) -> bool:
    """Ban giám đốc (hoặc Quản trị viên có quyền Ban giám đốc) là cấp phê duyệt đơn nghỉ phép."""
    if not user:
        return False
    return (
        user.get("role") == "admin"
        or user.get("department") == "Ban giám đốc"
        or "board" in user.get("allowed_modules", [])
    )


def _minutes_of_day(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _work_minutes_in_range(start_m: int, end_m: int) -> int:
    """Tính phút làm việc trong 1 ngày (trừ giờ nghỉ trưa 12:00 - 13:30)."""
    if end_m <= start_m:
        return 0
    lunch_start, lunch_end = 12 * 60, 13 * 60 + 30
    overlap = max(0, min(end_m, lunch_end) - max(start_m, lunch_start))
    net = (end_m - start_m) - overlap
    return net if net > 0 else (end_m - start_m)


def _compute_leave_duration(start_date: str, start_time: str, end_date: str, end_time: str) -> tuple[float, str]:
    """Trả về (số ngày quy đổi, nhãn hiển thị dễ đọc như '0.5 ngày (4 giờ)', '2 giờ', '2 ngày')."""
    try:
        d_start = datetime.strptime(start_date, "%Y-%m-%d").date()
        d_end = datetime.strptime(end_date, "%Y-%m-%d").date()
        sm = _minutes_of_day(start_time)
        em = _minutes_of_day(end_time)
    except Exception:
        return 1.0, "1 ngày"

    if d_start == d_end:
        mins = _work_minutes_in_range(sm, em)
        hours = round(mins / 60.0, 2)
        days = round(hours / 8.0, 2)
        h_str = f"{hours:g} giờ"
        if hours >= 7.5:
            return 1.0, f"1 ngày ({h_str})"
        if 3.5 <= hours <= 4.5:
            return 0.5, f"0.5 ngày ({h_str})"
        return max(0.1, days), h_str

    day_diff = (d_end - d_start).days
    first_mins = _work_minutes_in_range(sm, 17 * 60 + 30) if sm < 17 * 60 + 30 else 0
    last_mins = _work_minutes_in_range(8 * 60, em) if em > 8 * 60 else 0
    middle_mins = max(0, day_diff - 1) * 8 * 60
    total_hours = round((first_mins + middle_mins + last_mins) / 60.0, 2)
    days = round(total_hours / 8.0, 2)
    if days <= 0:
        days = float(day_diff + 1)
    d_str = f"{days:g} ngày"
    return days, d_str


def _row_to_leave_public(row: sqlite3.Row) -> dict:
    keys = row.keys()
    s_time = row["start_time"] if "start_time" in keys and row["start_time"] else "08:00"
    e_time = row["end_time"] if "end_time" in keys and row["end_time"] else "17:30"
    days_val, dur_label = _compute_leave_duration(row["start_date"], s_time, row["end_date"], e_time)
    return {
        "id": row["id"],
        "user_id": row["user_id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "department": row["department"],
        "title": row["title"],
        "leave_type": row["leave_type"],
        "start_date": row["start_date"],
        "start_time": s_time,
        "end_date": row["end_date"],
        "end_time": e_time,
        "days": days_val,
        "duration_label": dur_label,
        "reason": row["reason"],
        "status": row["status"],
        "approver_name": row["approver_name"] or "",
        "decision_note": row["decision_note"] or "",
        "decided_at": row["decided_at"] or "",
        "created_at": row["created_at"],
    }


def list_leave_requests(user: dict) -> list[dict]:
    """Ban giám đốc & Nhân sự xem toàn bộ đơn; nhân viên xem đơn của chính mình."""
    can_view_all = (
        can_approve_leaves(user)
        or user.get("department") == "Nhân sự"
        or "hr" in user.get("allowed_modules", [])
    )
    with _connect() as conn:
        if can_view_all:
            rows = conn.execute(
                """
                SELECT l.*, u.username, u.full_name, u.department, u.title
                FROM leave_requests l
                JOIN users u ON u.id = l.user_id
                ORDER BY
                    CASE l.status WHEN 'Chờ duyệt' THEN 0 ELSE 1 END,
                    l.id DESC
                """
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT l.*, u.username, u.full_name, u.department, u.title
                FROM leave_requests l
                JOIN users u ON u.id = l.user_id
                WHERE l.user_id = ?
                ORDER BY l.id DESC
                """,
                (user["id"],),
            ).fetchall()
        return [_row_to_leave_public(r) for r in rows]


def create_leave_request(
    user: dict,
    leave_type: str,
    start_date: str,
    end_date: str,
    reason: str,
    start_time: str = "08:00",
    end_time: str = "17:30",
) -> tuple[Optional[dict], Optional[str]]:
    if not user or not user.get("id"):
        return None, "Không xác định được tài khoản người tạo đơn."
    try:
        dt_start = datetime.strptime(f"{start_date} {start_time}", "%Y-%m-%d %H:%M")
        dt_end = datetime.strptime(f"{end_date} {end_time}", "%Y-%m-%d %H:%M")
    except ValueError:
        return None, "Định dạng ngày hoặc giờ không hợp lệ."
    if dt_end <= dt_start:
        return None, "Thời gian kết thúc phải sau thời gian bắt đầu."
    days, _ = _compute_leave_duration(start_date, start_time, end_date, end_time)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO leave_requests (
                user_id, leave_type, start_date, start_time, end_date, end_time, days, reason,
                status, approved_by, approver_name, decision_note, decided_at, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Chờ duyệt', NULL, '', '', '', ?)
            """,
            (
                user["id"],
                leave_type.strip() or "Nghỉ phép năm",
                start_date,
                start_time,
                end_date,
                end_time,
                days,
                reason.strip(),
                now_str,
            ),
        )
        conn.commit()
        row = conn.execute(
            """
            SELECT l.*, u.username, u.full_name, u.department, u.title
            FROM leave_requests l
            JOIN users u ON u.id = l.user_id
            WHERE l.id = ?
            """,
            (cur.lastrowid,),
        ).fetchone()
        return _row_to_leave_public(row), None


def decide_leave_request(
    leave_id: int,
    approver: dict,
    status: str,
    decision_note: str = "",
) -> tuple[Optional[dict], Optional[str]]:
    if not can_approve_leaves(approver):
        return None, "Chỉ Ban giám đốc mới có quyền phê duyệt hoặc từ chối đơn nghỉ phép."
    if status not in ("Đã duyệt", "Từ chối"):
        return None, "Trạng thái phê duyệt không hợp lệ."
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _connect() as conn:
        existing = conn.execute("SELECT * FROM leave_requests WHERE id = ?", (leave_id,)).fetchone()
        if not existing:
            return None, "Không tìm thấy đơn nghỉ phép."
        conn.execute(
            """
            UPDATE leave_requests
            SET status = ?, approved_by = ?, approver_name = ?, decision_note = ?, decided_at = ?
            WHERE id = ?
            """,
            (
                status,
                approver["id"] if approver.get("id") else None,
                approver.get("full_name") or approver.get("username") or "Ban giám đốc",
                decision_note.strip(),
                now_str,
                leave_id,
            ),
        )
        conn.commit()
        row = conn.execute(
            """
            SELECT l.*, u.username, u.full_name, u.department, u.title
            FROM leave_requests l
            JOIN users u ON u.id = l.user_id
            WHERE l.id = ?
            """,
            (leave_id,),
        ).fetchone()
        return _row_to_leave_public(row), None


def delete_leave_request(leave_id: int, actor: dict) -> Optional[str]:
    with _connect() as conn:
        existing = conn.execute("SELECT * FROM leave_requests WHERE id = ?", (leave_id,)).fetchone()
        if not existing:
            return "Không tìm thấy đơn nghỉ phép."
        is_owner = existing["user_id"] == actor.get("id")
        if can_approve_leaves(actor):
            pass
        elif is_owner:
            if existing["status"] != "Chờ duyệt":
                return "Chỉ có thể hủy đơn khi đang ở trạng thái Chờ duyệt."
        else:
            return "Bạn không có quyền hủy đơn nghỉ phép này."
        conn.execute("DELETE FROM leave_requests WHERE id = ?", (leave_id,))
        conn.commit()
    return None


init_users_db()
