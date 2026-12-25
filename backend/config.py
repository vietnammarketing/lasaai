"""LASAAI Backend — Configuration & Environment"""

from datetime import date
import os
import re
import shutil
import unicodedata
from typing import Optional
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_DIR = ROOT_DIR / "output"
WEBAPP_DIST_DIR = ROOT_DIR / "webapp" / "dist"

DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

COOKIE_FILE = DATA_DIR / "session_cookies.json"
CODEX_SCHEMA_FILE = ROOT_DIR / "codex_schema.json"
CODEX_BIN = shutil.which("codex") or "/opt/homebrew/bin/codex"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                v = val.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
                    v = v[1:-1]
                env[key.strip()] = v
    return env


ENV = load_env()
LOGIN_URL = ENV.get("LOGIN_URL", "http://e-sim1.test/admin/login")
PRODUCTS_URL = ENV.get("PRODUCTS_URL", "http://e-sim1.test/admin/esim-products")
ADMIN_EMAIL = ENV.get("ADMIN_EMAIL", "")
ADMIN_PASSWORD = ENV.get("ADMIN_PASSWORD", "")
AI_PROVIDER = ENV.get("AI_PROVIDER", "codex").lower()

# Mặc định chỉ máy này truy cập được. `python3 start.py --lan` mở cho Wi-Fi nội bộ.
HOST = os.environ.get("LASAAI_HOST") or ENV.get("HOST", "127.0.0.1")
LOOPBACK_HOSTS = {"127.0.0.1", "::1", "localhost"}

# Mã truy cập API cho thiết bị khác (app điện thoại). Máy này truy cập không cần mã.
API_TOKEN = ENV.get("API_TOKEN", "")

# ── Module Báo giá BHLĐ (Codex CLI chạy skill lasa-bao-gia) ──
# Chạy trên máy Windows văn phòng có \\lasaserver và đăng nhập AMIS CRM.
def _split_list(value: str) -> list[str]:
    return [p.strip() for p in value.split(";") if p.strip()]


BHLD_SCHEMA_FILE = ROOT_DIR / "bhld_schema.json"
BHLD_JOBS_FILE = DATA_DIR / "bhld_jobs.json"
BHLD_CODEX_BIN = ENV.get("BHLD_CODEX_BIN") or CODEX_BIN
# Thư mục gốc dữ liệu LASA:
# - Phương án 1 (cục bộ): /Users/kien/Documents/code/AI/DATA_AI
# - Phương án 2 (ổ mạng mount): /Volumes/00. du lieu chung (hoặc \\lasaserver\00. du lieu chung)
_raw_lasa_root = (ENV.get("LASA_DATA_ROOT") or "").strip()
LASA_DATA_ROOT = Path(_raw_lasa_root) if _raw_lasa_root else (ROOT_DIR / "DATA_AI")
if LASA_DATA_ROOT.resolve().is_relative_to(ROOT_DIR.resolve()):
    LASA_DATA_ROOT.mkdir(parents=True, exist_ok=True)

# Nguồn skill chính thức: các file .zip trên ổ Dữ liệu chung (không giữ bản sao trong app).
# Mặc định: <LASA_DATA_ROOT>/00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY/01. Dữ liệu đầu vào chung công ty/0. Các kỹ năng AI
_raw_skills_root = (ENV.get("LASA_SKILLS_ROOT") or "").strip()
LASA_SKILLS_ROOT = (
    Path(_raw_skills_root)
    if _raw_skills_root
    else LASA_DATA_ROOT
    / "00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY"
    / "01. Dữ liệu đầu vào chung công ty"
    / "0. Các kỹ năng AI"
)
# Bản giải nén tự động (AI/skills) để Codex đọc file và để đối chiếu lại; luôn ghi đè theo zip, không sửa tay.
SKILLS_CACHE_DIR = Path((ENV.get("LASA_SKILLS_CACHE") or "").strip() or (ROOT_DIR / "skills"))

# Mọi thư mục dữ liệu khác là thư mục con của LASA_DATA_ROOT (mỗi máy gắn ổ khác nhau).
SHARE_NAME = "00. du lieu chung"  # tên share trên lasaserver; nội dung của nó nằm thẳng trong LASA_DATA_ROOT
DATA_SHARE_NAME = "DATA"  # share `\\lasaserver\DATA` chứa thư mục `00. DU LIEU CHUNG`
AI_DIR_NAME = "00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY"
DEFAULT_QUOTES_DIR = "10. DU LIEU CHUNG LASA/09. BÁO GIÁ"
DEFAULT_COMMERCIAL_DIR = ("00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY/02. Dữ liệu chung BP Kinh doanh/"
                          "2026.2112 BAO GIA THUONG MAI LASA")


def _find_child(parent: Path, target_name: str) -> Path:
    """Tìm file/thư mục con không phân biệt chuẩn Unicode NFC/NFD (fix ổ mạng SMB trên macOS)."""
    direct = parent / target_name
    if direct.exists():
        return direct
    if parent.exists() and parent.is_dir():
        want = unicodedata.normalize("NFC", target_name).lower()
        try:
            for entry in parent.iterdir():
                if unicodedata.normalize("NFC", entry.name).lower() == want:
                    return entry
        except OSError:
            pass
    return direct


def quote_month_dir(day: date) -> Path:
    base = under_root(ENV.get("LASA_QUOTES_ROOT") or DEFAULT_QUOTES_DIR)
    suffix = f". BÁO GIÁ NĂM {day.year}"
    years = [p for p in base.iterdir() if unicodedata.normalize("NFC", p.name).upper().endswith(suffix) and p.is_dir()] if base.is_dir() else []
    if len(years) > 1:
        raise ValueError(f"Nhiều thư mục báo giá năm {day.year} tại {base}")
    year = years[0] if years else base / suffix[2:]
    return _find_child(year, day.strftime("T%m.%Y"))


def drive_path(win_path: str) -> Path:
    """Đường dẫn ổ Windows trong skill (`Y:\\a\\b`, `X:\\...`) -> LASA_DATA_ROOT/a/b.

    Mỗi máy gắn ổ khác nhau, nên mọi thư mục đều là thư mục con của LASA_DATA_ROOT trong .env.
    Khớp tên có sẵn không phân biệt NFC/NFD; phần chưa có giữ nguyên tên để tạo khi lưu.
    """
    rest = win_path.strip()
    unc = rest.startswith("\\\\")
    rest = re.sub(r"^(?:[A-Za-z]:|\\\\[^\\/]+)", "", rest)  # bỏ ổ `Y:` hoặc máy chủ `\\lasaserver`
    parts = [x for x in re.split(r"[\\/]+", rest) if x]

    def _key(s: str) -> str:
        return unicodedata.normalize("NFC", s).casefold()

    if unc and parts and _key(parts[0]) == _key(DATA_SHARE_NAME):
        parts = parts[1:]  # `\\lasaserver\DATA\...`: ổ DATA chứa `00. DU LIEU CHUNG`
    if parts and _key(parts[0]) in {_key(LASA_DATA_ROOT.name), _key(SHARE_NAME)}:
        parts = parts[1:]  # `\\lasaserver\00. du lieu chung\...`, `Z:\00. DU LIEU CHUNG\...`
    base = LASA_DATA_ROOT
    if parts and not _find_child(base, parts[0]).exists():
        # Ổ không thuộc Dữ liệu chung (Y:, D:, E:...): dùng thư mục cùng tên đã có trong
        # `00. DATA AI…` nếu có, nếu không thì tạo thư mục đó ngay trong Dữ liệu chung.
        ai = _find_child(base, AI_DIR_NAME)
        if _find_child(ai, parts[0]).exists():
            base = ai
    cur = base
    for part in parts:
        cur = _find_child(cur, part)
    return cur


def under_root(value: str) -> Path:
    """Đường dẫn cấu hình trong .env: tương đối là thư mục con của LASA_DATA_ROOT, tuyệt đối giữ nguyên."""
    v = value.strip()
    if Path(v).is_absolute():
        p = Path(v)
        return _find_child(p.parent, p.name)
    return drive_path(v)


def resolve_lasa_paths(quote_date=None) -> dict:
    """Tự động nhận diện cấu trúc PA1 (DATA_AI) hay PA2 (/Volumes/00. du lieu chung)."""
    root = LASA_DATA_ROOT
    root_exists = root.exists()
    nested_ai = _find_child(root, "00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY")
    is_volume_layout = nested_ai.exists() or root.name.lower().startswith("00. du lieu chung")

    if is_volume_layout:
        mode = "PA2_VOLUME"
        ai_dir = nested_ai
        images_dir = _find_child(_find_child(root, "10. DU LIEU CHUNG LASA"), "02. HINH ANH SAN PHAM")
        jogger_images_dir = _find_child(_find_child(root, "11. DU LIEU CHUNG JOGGER"), "03. HINH ANH")
        ncc_raw_dir = _find_child(_find_child(root, "07. DỮ LIỆU NCC, HÃNG, SẢN PHẨM MỚI"), "01. NCC BAO GIA")
    else:
        mode = "PA1_LOCAL"
        ai_dir = root
        images_dir = _find_child(root, "02. HINH ANH SAN PHAM")
        jogger_images_dir = _find_child(root, "03. HINH ANH JOGGER")
        ncc_raw_dir = _find_child(root, "01. NCC BAO GIA")

    bp_kd_dir = _find_child(ai_dir, "02. Dữ liệu chung BP Kinh doanh")
    chung_cty_dir = _find_child(ai_dir, "01. Dữ liệu đầu vào chung công ty")
    quotes_month_dir = quote_month_dir(quote_date or date.today())

    commercial_dir = under_root(ENV.get("LASA_COMMERCIAL_DIR") or DEFAULT_COMMERCIAL_DIR)

    return {
        "mode": mode,
        "root": str(root),
        "root_exists": root_exists,
        "ai_dir": str(ai_dir),
        "ai_dir_exists": ai_dir.exists(),
        "template_file": str(_find_child(bp_kd_dir, "03.12.2026-BAO GIA SO 12014- LASA.AI - MAU CHUNG.xlsx")),
        "guide_file": str(_find_child(bp_kd_dir, "HUONG DAN BAO GIA LASA.xlsx")),
        "retail_rule_file": str(_find_child(bp_kd_dir, "2026 QUY ĐỊNH XÂY DỰNG GIÁ BÁN LẺ LASA.docx")),
        "ncc_dir": str(_find_child(bp_kd_dir, "2026.1124 TỔNG HỢP BÁO GIÁ NCC")),
        "ncc_raw_dir": str(ncc_raw_dir),
        "commercial_dir": str(commercial_dir),
        "images_dir": str(images_dir),
        "jogger_images_dir": str(jogger_images_dir),
        "contacts_file": str(_find_child(chung_cty_dir, "03. Danh sách email, số điện thoại Bộ phận kinh doanh.xlsx")),
        "drafts_dir": str(quotes_month_dir),
        "quotes_month_dir": str(quotes_month_dir),
    }


# Thư mục lưu phiên đăng nhập AMIS CRM riêng cho từng nhân viên (user_<id>)
CRM_PROFILES_DIR = DATA_DIR / "crm_profiles"
CRM_PROFILES_DIR.mkdir(parents=True, exist_ok=True)
# Thư mục làm việc của Codex (file tạm, bản trích xuất)
BHLD_WORKDIR = Path(ENV.get("BHLD_WORKDIR") or (DATA_DIR / "bhld_work"))
# read-only | workspace-write | danger-full-access
BHLD_SANDBOX = ENV.get("BHLD_SANDBOX", "workspace-write")
BHLD_REASONING = ENV.get("BHLD_REASONING", "medium")
BHLD_MODEL = ENV.get("BHLD_MODEL", "")
BHLD_TIMEOUT = int(ENV.get("BHLD_TIMEOUT", "1800"))
# Thư mục Codex được ghi thêm (LASA_DATA_ROOT và BHLD_WRITABLE_DIRS), cách nhau bởi ;
_env_writable = _split_list(ENV.get("BHLD_WRITABLE_DIRS", ""))
_extra_roots = [str(LASA_DATA_ROOT)]
BHLD_WRITABLE_DIRS = list(dict.fromkeys([*_extra_roots, *_env_writable]))
# Thư mục app được phép cho tải file về (mặc định: thư mục làm việc + thư mục ghi thêm)
BHLD_FILE_ROOTS = _split_list(ENV.get("BHLD_FILE_ROOTS", "")) or [str(BHLD_WORKDIR), *BHLD_WRITABLE_DIRS]
# Tùy chọn -c thêm cho codex, cách nhau bởi ; (vd: sandbox_workspace_write.network_access=true)
BHLD_CODEX_CONFIG = _split_list(ENV.get("BHLD_CODEX_CONFIG", ""))
