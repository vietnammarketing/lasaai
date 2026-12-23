"""Nạp skill từ nguồn chính thức: các file .zip trên ổ Dữ liệu chung.

App không giữ bản sao skill để sửa tay. Mỗi lần cần, module so dấu vết (tên, kích thước,
thời điểm sửa) của các zip; nếu khác lần trước thì giải nén lại vào SKILLS_CACHE_DIR
(ngoài thư mục app) để Codex đọc được SKILL.md và references/ dưới dạng file thật.
Khi ổ mạng chưa gắn, dùng bản giải nén gần nhất và ghi cảnh báo.
"""

from __future__ import annotations

import json
import logging
import shutil
import tempfile
import threading
import time
import unicodedata
import zipfile
from pathlib import Path

from backend.config import LASA_SKILLS_ROOT, SKILLS_CACHE_DIR

log = logging.getLogger(__name__)

_STAMP = ".source.json"
_CHECK_EVERY = 60  # giây; tránh stat ổ SMB ở mỗi request
_lock = threading.Lock()
_last_check = 0.0
_last_status: dict = {}


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s).casefold()


def _resolve(path: Path) -> Path:
    """Dò từng cấp thư mục không phân biệt NFC/NFD (tên trên ổ SMB macOS thường là NFD)."""
    if path.exists():
        return path
    cur = Path(path.anchor)
    for part in path.parts[1:]:
        nxt = cur / part
        if not nxt.exists() and cur.is_dir():
            try:
                nxt = next((e for e in cur.iterdir() if _nfc(e.name) == _nfc(part)), nxt)
            except OSError:
                pass
        cur = nxt
    return cur


def _zip_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.zip") if not p.name.startswith(("._", "~$")))


def _signature(zips: list[Path], root: Path) -> list[list]:
    return [[str(z.relative_to(root)), z.stat().st_size, int(z.stat().st_mtime)] for z in zips]


def _extract_all(zips: list[Path], dest: Path) -> dict[str, str]:
    """Giải nén mọi thư mục cấp 1 có SKILL.md. Trùng tên: ưu tiên zip mang đúng tên skill."""
    owner: dict[str, str] = {}
    # zip đúng tên skill được xử lý trước để thắng khi một bộ zip khác chứa cùng skill
    ordered = sorted(zips, key=lambda z: (0 if z.stem.casefold().replace("_", "-") in _tops(z) else 1, str(z)))
    for z in ordered:
        with zipfile.ZipFile(z) as zf:
            names = [n for n in zf.namelist() if not n.startswith("__MACOSX/") and "/._" not in n]
            tops = {n.split("/", 1)[0] for n in names if n.count("/") == 1 and n.endswith("/SKILL.md")}
            for top in sorted(tops):
                if top in owner:
                    continue
                owner[top] = z.name
                for n in names:
                    if n.startswith(top + "/") and not n.endswith("/"):
                        target = dest / n
                        if not target.resolve().is_relative_to(dest.resolve()):
                            continue  # chặn đường dẫn thoát khỏi thư mục đích
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(zf.read(n))
    return owner


def _tops(z: Path) -> set[str]:
    try:
        with zipfile.ZipFile(z) as zf:
            return {n.split("/", 1)[0].casefold() for n in zf.namelist() if "/" in n}
    except zipfile.BadZipFile:
        return set()


def sync_skills(force: bool = False) -> Path:
    """Bảo đảm SKILLS_CACHE_DIR khớp các zip trên ổ mạng; trả về thư mục chứa <skill-id>/SKILL.md."""
    global _last_check, _last_status
    with _lock:
        if not force and time.time() - _last_check < _CHECK_EVERY and SKILLS_CACHE_DIR.exists():
            return SKILLS_CACHE_DIR
        _last_check = time.time()
        root = _resolve(LASA_SKILLS_ROOT)
        if not root.is_dir():
            _last_status = {"ok": False, "source": str(LASA_SKILLS_ROOT), "error": "Chưa gắn ổ Dữ liệu chung, dùng bản giải nén gần nhất."}
            log.warning("Không thấy nguồn skill %s; dùng cache %s", LASA_SKILLS_ROOT, SKILLS_CACHE_DIR)
            return SKILLS_CACHE_DIR
        try:
            zips = _zip_files(root)
            sig = _signature(zips, root)
            stamp = SKILLS_CACHE_DIR / _STAMP
            if not force and stamp.exists():
                try:
                    if json.loads(stamp.read_text(encoding="utf-8")).get("signature") == sig:
                        _last_status = {"ok": True, "source": str(root), "skills": len(sig), "changed": False}
                        return SKILLS_CACHE_DIR
                except (OSError, ValueError):
                    pass
            # Nguồn đang được copy dở (Finder tạo trước file 0 byte) hoặc rỗng: giữ bản giải nén đang dùng.
            if not zips or any(z.stat().st_size == 0 for z in zips):
                _last_status = {"ok": False, "source": str(root),
                                "error": "Nguồn skill chưa đủ (đang copy hoặc trống), dùng bản giải nén gần nhất."}
                log.warning("Nguồn skill %s chưa đủ (%d zip); giữ cache %s", root, len(zips), SKILLS_CACHE_DIR)
                return SKILLS_CACHE_DIR
            SKILLS_CACHE_DIR.parent.mkdir(parents=True, exist_ok=True)
            tmp = Path(tempfile.mkdtemp(prefix="skills-", dir=SKILLS_CACHE_DIR.parent))
            try:
                owner = _extract_all(zips, tmp)
            except Exception:
                shutil.rmtree(tmp, ignore_errors=True)
                raise
            current = len([d for d in SKILLS_CACHE_DIR.iterdir() if (d / "SKILL.md").exists()]) if SKILLS_CACHE_DIR.is_dir() else 0
            if not force and len(owner) < current:
                shutil.rmtree(tmp, ignore_errors=True)
                _last_status = {"ok": False, "source": str(root),
                                "error": f"Nguồn chỉ có {len(owner)}/{current} skill (có thể đang copy), dùng bản giải nén gần nhất."}
                log.warning("Nguồn skill %s chỉ có %d/%d skill; giữ cache", root, len(owner), current)
                return SKILLS_CACHE_DIR
            (tmp / _STAMP).write_text(
                json.dumps({"source": str(root), "synced_at": time.strftime("%Y-%m-%d %H:%M:%S"), "signature": sig, "skills": owner}, ensure_ascii=False, indent=1),
                encoding="utf-8",
            )
            (tmp / "KHONG_SUA_TAY.txt").write_text(
                f"Thư mục tự sinh từ {root}. Sửa skill trên ổ Dữ liệu chung; mọi thay đổi ở đây sẽ bị ghi đè.\n",
                encoding="utf-8",
            )
            for f in tmp.rglob("*"):
                if f.is_file():
                    f.chmod(0o444)  # chỉ đọc: nhắc sửa trên ổ Dữ liệu chung, không sửa ở đây
            old = SKILLS_CACHE_DIR.with_name(SKILLS_CACHE_DIR.name + ".old")
            shutil.rmtree(old, ignore_errors=True)
            if SKILLS_CACHE_DIR.exists():
                SKILLS_CACHE_DIR.rename(old)
            tmp.rename(SKILLS_CACHE_DIR)
            shutil.rmtree(old, ignore_errors=True)
            _last_status = {"ok": True, "source": str(root), "skills": len(owner), "changed": True}
            log.info("Đã đồng bộ %d skill từ %s", len(owner), root)
        except Exception as exc:  # ổ mạng rớt giữa chừng, zip hỏng...
            _last_status = {"ok": False, "source": str(root), "error": f"Lỗi đồng bộ skill: {exc}"}
            log.exception("Lỗi đồng bộ skill từ %s", root)
        return SKILLS_CACHE_DIR


def skills_status() -> dict:
    return dict(_last_status)
