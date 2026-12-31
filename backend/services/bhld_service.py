"""LASAAI — Báo giá BHLĐ: chạy skill lasa-bao-gia bằng Codex CLI theo từng job.

Một job = một phiên Codex. Khi Codex cần hỏi lại (status need_info), người dùng trả lời
và job chạy tiếp bằng `codex exec resume <thread_id>`, giữ nguyên ngữ cảnh.
Các job chạy lần lượt (một khóa chung) để hai báo giá không lấy trùng số.
"""

import asyncio
import json
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
import uuid
from pathlib import Path
from typing import Optional

from backend.config import (
    BHLD_CODEX_BIN,
    BHLD_CODEX_CONFIG,
    BHLD_FILE_ROOTS,
    BHLD_JOBS_FILE,
    BHLD_MODEL,
    BHLD_REASONING,
    BHLD_SANDBOX,
    BHLD_SCHEMA_FILE,
    BHLD_TIMEOUT,
    BHLD_WORKDIR,
    BHLD_WRITABLE_DIRS,
    ROOT_DIR,
    drive_path,
    resolve_lasa_paths,
)
from backend.services.crm_session_service import get_crm_status
from backend.scripts.crm_lookup import batch_lookup_crm
from backend.scripts.crm_sale_order import LIVE_LOCKED

CRM_LOOKUP_SCRIPT = ROOT_DIR / "backend" / "scripts" / "crm_lookup.py"
CRM_ORDER_SCRIPT = ROOT_DIR / "backend" / "scripts" / "crm_sale_order.py"
CRM_VTP_SCRIPT = ROOT_DIR / "backend" / "scripts" / "crm_vtp_order.py"

ACTIVE_STATUSES = {"queued", "running"}
# Lịch sử tách theo từng tài khoản và từng skill, không đẩy mất của nhau
HISTORY_SHOWN = 50
MAX_JOBS_KEPT = 200
MAX_PROGRESS = 40
CANCEL_WORDS = {"huy", "hủy", "dung", "dừng", "stop", "cancel"}
# Đặt cuối phần quy tắc của mọi skill khi LIVE_LOCKED: được đọc và tạo file, không thao tác trên hệ thống thật
LOCK_RULE = """- ĐANG KHÓA THAO TÁC THẬT, ưu tiên hơn mọi bước trong skill và mọi xác nhận của người dùng: chỉ được tra cứu (đọc) và tạo file trong dữ liệu chung. Tuyệt đối không mở form thêm/sửa, không điền, không bấm Lưu/Lưu nháp/Gửi/Duyệt/Xóa trên AMIS (CRM, Quy trình, Chấm công...), Viettel Post, Google Sheets, Zalo, Facebook hay hệ thống khác, kể cả để thử, kể cả bằng script tự viết. Tới bước đó thì trình đủ nội dung để người dùng tự nhập, nói rõ app chưa thực hiện, không báo là đã làm.
"""
EXPORT_SIGNALS = {"__EXPORT__": False, "__EXPORT_PDF__": True}  # Codex báo: chỉ duyệt/xuất bảng hiện tại
EXPORT_RULE = """
Xuất file: app LASAAI thay bạn làm bước tạo file của skill (cấp số, đổ mẫu Excel, xuất PDF, lưu, kiểm tra). Bạn không tự ghi file, không chạy script xuất.
- Khi tới bước tạo file theo skill (người dùng yêu cầu hoặc xác nhận xuất) và đã đủ dữ liệu: điền quote_payload_json đầy đủ và đặt suggested_reply="__EXPORT_PDF__" nếu cần cả PDF, hoặc "__EXPORT__" nếu chỉ cần Excel. "message" vẫn là câu trả lời của bạn; app sẽ ghi thêm số báo giá và file đã lưu.
- Tìm ảnh sản phẩm vẫn là việc của bạn, làm trước khi gửi lệnh xuất, cho từng dòng hàng theo skill: thư mục ảnh LASA, rồi thư mục ảnh của hãng trong dữ liệu chung (tìm theo tên mẫu), rồi ảnh trong PDF/Excel gốc của NCC hoặc hãng. Mở xem để chắc đúng mã, màu. Ghi đường dẫn đầy đủ vào image_path và nguồn vào image_source. App chỉ nhận tệp .jpg/.png: định dạng khác hoặc ảnh trong PDF thì trích, đổi sang .jpg/.png và lưu ở thư mục làm việc tạm. Thật sự không có ảnh đúng thì để image_path trống, vẫn xuất, và nói rõ trong message một câu: mã nào thiếu ảnh, đã tìm ở đâu (thư mục không tồn tại thì nêu tên thư mục).
- Câu yêu cầu xuất file (vd "xuất excel luôn") đồng thời là duyệt bảng sau khi áp dụng các thay đổi trong cùng câu, như ChatGPT: xuất luôn nếu không còn thiếu dữ liệu bắt buộc, không hỏi duyệt lại.
- Mỗi lần xuất đều phải điền quote_payload_json đầy đủ theo bảng mới nhất, vì app không giữ dữ liệu của lượt trước. Nếu người dùng chỉ duyệt/xuất đúng bảng đã trình (không thay đổi gì): dùng lại dữ liệu đã tra, không tra lại, không trình lại bảng, message chỉ một câu ngắn.
- Gợi ý chat tiếp: ở mọi câu trả lời, suggested_reply chứa một câu ngắn viết theo lời của sale, là bước hợp lý nhất sale sẽ gõ tiếp (app hiện mờ trong ô chat, sale bấm Tab để dùng). Đang hỏi thì gợi ý câu trả lời mẫu, chỗ sale phải điền để trong <...>, ví dụ "Số lượng <SL> đôi, giao tại <địa chỉ>". Đã đủ dữ liệu và chưa có file thì gợi ý xuất file, ví dụ "Xuất Excel". Không tự điền số liệu sale chưa cung cấp.
- Khi xuất file, đặt tín hiệu ở đầu rồi tới câu gợi ý cho bước sau, ví dụ "__EXPORT__ Soạn tin nhắn gửi khách kèm báo giá". Không gợi ý xuất lại cùng báo giá vì mỗi lần xuất là một số mới. Không để lộ tín hiệu trong message."""

_jobs: dict[str, dict] = {}
_procs: dict[str, subprocess.Popen] = {}
_run_lock = asyncio.Lock()
_save_lock = threading.Lock()


# ── Lưu trạng thái ──────────────────────────────────────────────────────────
def _load_jobs() -> None:
    if not BHLD_JOBS_FILE.exists():
        return
    try:
        data = json.loads(BHLD_JOBS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    for job in data:
        # Server khởi động lại giữa chừng: tiến trình Codex cũ đã mất
        if job.get("status") in ACTIVE_STATUSES:
            job["status"] = "error"
            job["error"] = "Server khởi động lại khi đang chạy. Gửi lại câu trả lời để chạy tiếp."
            if len(job.get("inputs") or []) > len(job.get("turns") or []):
                job.setdefault("turns", []).append({"status": "error", "result": job.get("result"), "error": job["error"],
                                                    "duration_seconds": 0, "at": job.get("updated_at") or time.time()})
        _jobs[job["id"]] = job


def _save_jobs() -> None:
    with _save_lock:
        kept: dict = {}
        for j in sorted(_jobs.values(), key=lambda j: j["created_at"], reverse=True):
            mine = kept.setdefault((j.get("owner_id"), j.get("skill_id") or DEFAULT_SKILL_ID), [])
            if len(mine) < MAX_JOBS_KEPT or j.get("status") in ACTIVE_STATUSES:
                mine.append(j)
        jobs = sorted((j for mine in kept.values() for j in mine), key=lambda j: j["created_at"])
        tmp = BHLD_JOBS_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(jobs, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, BHLD_JOBS_FILE)


_load_jobs()


def public_job(job: dict) -> dict:
    out = {k: v for k, v in job.items() if not k.startswith("_")}
    now = time.time()
    created_at = float(job.get("created_at") or now)
    status = job.get("status")
    active_acc = float(job.get("active_seconds") or 0.0)
    wait_acc = float(job.get("waiting_seconds") or 0.0)

    if status == "running" and job.get("started_at"):
        active_live = active_acc + max(0.0, now - float(job["started_at"]))
    else:
        active_live = active_acc

    if status == "need_info" and job.get("wait_started_at"):
        wait_live = wait_acc + max(0.0, now - float(job["wait_started_at"]))
    else:
        wait_live = wait_acc

    end_ref = float(job.get("finished_at") or job.get("updated_at") or now) if status in ("done", "cancelled", "error") else now
    total_live = max(active_live + wait_live, max(0.0, end_ref - created_at))

    out["active_completed_seconds"] = round(active_acc, 1)
    out["waiting_completed_seconds"] = round(wait_acc, 1)
    out["active_seconds"] = round(active_live, 1)
    out["waiting_seconds"] = round(wait_live, 1)
    out["total_seconds"] = round(total_live, 1)
    return out


def get_job(job_id: str) -> Optional[dict]:
    return _jobs.get(job_id)


def list_jobs_for_user(user: dict) -> list[dict]:
    """Ban giám đốc & Quản lý xem toàn bộ lịch sử BHLĐ; nhân viên xem báo giá của chính mình."""
    is_mgr = user.get("role") in ("admin", "manager")
    uid = user.get("id")
    items = sorted(_jobs.values(), key=lambda j: j.get("created_at", 0), reverse=True)
    if not is_mgr:
        items = [j for j in items if j.get("owner_id") == uid]
    return [public_job(j) for j in items[:50]]


def _add_input(job: dict, text: str, attachments: Optional[list[str]] = None) -> None:
    """Ghi lại nguyên văn câu sale gõ; inputs[i] ứng với turns[i]."""
    inputs = job.setdefault("inputs", [])
    # Phiên tạo trước khi có tính năng này: câu đầu là request, các câu sau không còn nguyên văn
    while len(inputs) < len(job.get("turns") or []):
        inputs.append({"text": None if inputs else job.get("request"), "files": []})
    inputs.append({"text": text, "files": [re.sub(r"^[0-9a-f]{8}_", "", Path(p).name) for p in attachments or []]})


def _history_item(job: dict) -> dict:
    """Một phiên chat đầy đủ: từng câu sale gõ và kết quả của lượt đó."""
    turns = job.get("turns") or []
    inputs = list(job.get("inputs") or [])
    active = job.get("status") in ACTIVE_STATUSES
    n = max(1, len(turns) + (1 if active else 0))  # phiên rất cũ không có turns vẫn hiện kết quả cuối
    while len(inputs) < n:
        inputs.append({"text": None if inputs else job.get("request"), "files": []})
    current = public_job(job)
    for k in ("inputs", "turns", "crm_lookup", "pi_lookup", "handover", "request", "attachments", "crm_profile_dir"):
        current.pop(k, None)
    items, ran = [], 0.0
    for i in range(n):
        if i == n - 1:
            snap = current
        else:
            t = turns[i]
            ran += float(t.get("duration_seconds") or 0)
            snap = {"id": job["id"], "skill_id": job.get("skill_id"), "status": t.get("status"), "result": t.get("result"),
                    "error": t.get("error"), "progress": [], "created_at": job["created_at"], "updated_at": t.get("at"),
                    "finished_at": t.get("at"), "active_seconds": round(ran, 1), "active_completed_seconds": round(ran, 1)}
        items.append({"text": inputs[i].get("text"), "files": inputs[i].get("files") or [], "job": snap})
    return {"job_id": job["id"], "skill_id": job.get("skill_id") or DEFAULT_SKILL_ID, "created_at": job["created_at"],
            "updated_at": job.get("updated_at") or job["created_at"], "items": items}


def chat_history(user: dict, since: float = 0) -> dict:
    """Lịch sử chat của chính tài khoản này, dùng chung cho mọi máy. since: chỉ lấy phiên đổi sau mốc đó."""
    mine = sorted((j for j in _jobs.values() if j.get("owner_id") == user.get("id")),
                  key=lambda j: j["created_at"], reverse=True)
    by_skill: dict = {}
    for j in mine:
        if not j.get("hidden"):
            by_skill.setdefault(j.get("skill_id") or DEFAULT_SKILL_ID, []).append(j)
    shown = [j for jobs in by_skill.values() for j in jobs[:HISTORY_SHOWN]]
    return {
        "sessions": [_history_item(j) for j in shown
                     if float(j.get("updated_at") or j["created_at"]) > since or j.get("status") in ACTIVE_STATUSES],
        "hidden": [j["id"] for j in mine if j.get("hidden")],
        "cursor": max([since, *(float(j.get("updated_at") or j["created_at"]) for j in shown)]),
    }


def hide_job(job: dict) -> None:
    """Sale xóa phiên khỏi lịch sử: ẩn trên mọi máy, dữ liệu và file báo giá vẫn còn."""
    job["hidden"] = True
    _save_jobs()


def codex_available() -> bool:
    return Path(BHLD_CODEX_BIN).exists()


# ── Danh mục Skill chính thức BP Kinh doanh ──
# Nguồn duy nhất: zip trên ổ Dữ liệu chung (LASA_SKILLS_ROOT), giải nén tự động ra cache ngoài app.
from backend.services.skill_source import sync_skills
DEFAULT_SKILL_ID = "lasa-bao-gia-khach-truc-tiep"

COMMERCIAL = "lasa-bao-gia-khach-thuong-mai"
RETAIL = "lasa-bao-gia-khach-le"
BUSINESS_SKILL_META: list[dict] = [
    {
        "id": "lasa-bao-gia-khach-truc-tiep",
        "title": "Báo giá Khách trực tiếp (SDTT)",
        "category": "1. Báo giá",
        "icon": "🏢",
    },
    {
        "id": "lasa-bao-gia-khach-thuong-mai",
        "title": "Báo giá Thương mại (TM)",
        "category": "1. Báo giá",
        "icon": "🤝",
    },
    {
        "id": "lasa-bao-gia-khach-le",
        "title": "Báo giá Khách lẻ (Zalo)",
        "category": "1. Báo giá",
        "icon": "🛍️",
    },
    {
        "id": "lasa-len-don-ban-tieu-chuan",
        "title": "Lên đơn bán tiêu chuẩn",
        "category": "2. Đơn hàng",
        "icon": "🧾",
    },
    {
        "id": "lap-hdnt-lasa",
        "title": "Hợp đồng nguyên tắc (HĐNT)",
        "category": "3. Hợp đồng",
        "icon": "📑",
    },
    {
        "id": "lap-hop-dong-mua-ban-lasa",
        "title": "Hợp đồng mua bán (HĐMB)",
        "category": "3. Hợp đồng",
        "icon": "📝",
    },
    {
        "id": "lasa-doi-chieu-cong-no",
        "title": "Đối chiếu công nợ",
        "category": "4. Công nợ",
        "icon": "💰",
    },
    {
        "id": "lasa-len-don-ban-vtp",
        "title": "Lên đơn bán VTP",
        "category": "2. Đơn hàng",
        "icon": "🚚",
    },
    {
        "id": "lasa-len-don-vtp-khach-tao",
        "title": "Đơn VTP khách tạo",
        "category": "2. Đơn hàng",
        "icon": "📦",
    },
    {
        "id": "lasa-kiem-tra-ton-kho-va-hang-nk",
        "title": "Kiểm tra tồn kho và hàng NK",
        "category": "5. Kho hàng",
        "icon": "🏭",
    },
    {
        "id": "lasa-tao-khach-hang-moi-crm",
        "title": "Tạo khách hàng mới CRM",
        "category": "6. Khách hàng",
        "icon": "👤",
    },
]


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    meta: dict[str, str] = {}
    body = text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            fm = text[3:end].strip()
            body = text[end + 4 :].strip()
            for line in fm.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body


def list_business_skills() -> list[dict]:
    """Trả về danh sách các skill BP Kinh doanh đang có trên ổ Dữ liệu chung."""
    out: list[dict] = []
    skills_dir = sync_skills()
    for item in BUSINESS_SKILL_META:
        sdir = skills_dir / item["id"]
        sfile = sdir / "SKILL.md"
        if not sfile.exists():
            continue
        meta, _ = _parse_frontmatter(sfile.read_text(encoding="utf-8", errors="replace"))
        refs = sorted(str(p.relative_to(sdir)) for p in (sdir / "references").glob("*") if p.is_file()) if (sdir / "references").exists() else []
        assets = sorted(str(p.relative_to(sdir)) for p in (sdir / "assets").glob("*") if p.is_file()) if (sdir / "assets").exists() else []
        out.append(
            {
                "id": item["id"],
                "title": item["title"],
                "category": item["category"],
                "icon": item["icon"],
                "description": meta.get("description", ""),
                "references": refs,
                "assets": assets,
            }
        )
    return out


def _read_skill(skill_id: Optional[str] = None) -> tuple[str, str, list[str], list[str]]:
    """Đọc SKILL.md + danh sách references/assets của skill được chọn."""
    sid = (skill_id or "").strip() or DEFAULT_SKILL_ID
    if sid not in {item["id"] for item in BUSINESS_SKILL_META}:
        raise ValueError("Kỹ năng không tồn tại")
    sdir = sync_skills() / sid
    sfile = sdir / "SKILL.md"
    if not sfile.exists():
        raise ValueError(f"Thiếu skill {sid} trong ổ Dữ liệu chung (0. Các kỹ năng AI)")
    text = sfile.read_text(encoding="utf-8", errors="replace")
    _, body = _parse_frontmatter(text)
    refs: list[str] = []
    if (sdir / "references").exists():
        for rp in sorted((sdir / "references").glob("*")):
            if rp.is_file():
                refs.append(str(rp))
    assets: list[str] = []
    if (sdir / "assets").exists():
        for ap in sorted((sdir / "assets").glob("*")):
            if ap.is_file():
                assets.append(str(ap))
    return body, str(sdir), refs, assets


def _handover_block(handover: dict) -> str:
    labels = [
        ("crm_status", "Hồ sơ CRM"),
        ("customer", "Khách hàng (mã KH / MST / tên)"),
        ("customer_group", "Nhóm khách"),
        ("price_type", "Loại giá"),
        ("output", "Đầu ra"),
        ("quoter", "Người báo giá"),
    ]
    lines = []
    for key, label in labels:
        value = (handover.get(key) or "").strip()
        lines.append(f"- {label}: {value or '(chưa bàn giao)'}")
    return "\n".join(lines)


def _attachments_block(attachments: list[str]) -> str:
    if not attachments:
        return ""
    lines = "\n".join(f"- {p}" for p in attachments)
    return f"""
Tệp đính kèm để đối chiếu dữ liệu theo kỹ năng đã chọn:
{lines}
"""


def _extract_crm_queries(request: str, handover: dict, prod_limit: int = 5) -> tuple[list[str], list[str]]:
    """Rút gọn từ khóa Khách hàng & Sản phẩm để backend tra trước AMIS CRM chạy ngầm."""
    text = request or ""
    cust_queries: list[str] = []
    ho_cust = (handover.get("customer") or "").strip()
    if ho_cust:
        cust_queries.append(ho_cust)
    else:
        # Tìm mã KH (KH003567) hoặc MST 10 số
        for m in re.findall(r"\bKH\d{4,8}\b", text, flags=re.IGNORECASE):
            cust_queries.append(m.upper())
        for m in re.findall(r"\b\d{10}(?:-\d{3})?\b", text):
            cust_queries.append(m)
        # Tìm tên sau "khách sử dụng trực tiếp:", "khách hàng:", "khách:"... trên cùng một dòng
        km = re.search(
            r"(?:khách(?:[ \t]+(?:hàng|sử[ \t]*dụng[ \t]*trực[ \t]*tiếp|trực[ \t]*tiếp|thương[ \t]*mại|lẻ))?)[ \t]*[:\-][ \t]*([^\n,|;]{2,60})",
            text,
            flags=re.IGNORECASE,
        )
        if km:
            cand_k = km.group(1).strip(" -:,.")
            if len(cand_k) >= 2 and not re.match(r"^(?:đã\s*có|chưa\s*có|có\s*rồi)", cand_k, flags=re.IGNORECASE):
                cust_queries.append(cand_k)
        # Tìm tên sau "công ty ..."
        cm = re.search(
            r"(?:công\s*ty(?:\s+(?:tnhh|cp|cổ\s*phần|tm|dv|điện|xây\s*dựng|thương\s*mại)){0,3})\s+([A-Za-zÀ-ỹ0-9& ]{2,40})",
            text,
            flags=re.IGNORECASE,
        )
        if cm:
            cand = re.split(
                r"\b(?:với|giá|tên|địa\s*chỉ|lấy|xuất|báo\s*giá|gồm|chưa|cho|và|:|,|\.)",
                cm.group(1),
                maxsplit=1,
                flags=re.IGNORECASE,
            )[0].strip(" -:,.")
            if len(cand) >= 2:
                cust_queries.append(cand)

    # Có mục "Hàng hóa:" theo mẫu prompt thì chỉ tìm mã hàng trong mục đó, để tên khách,
    # địa chỉ, người nhận (WANT WANT, VIETNAM, CHEN...) không bị tra như sản phẩm.
    hm = re.search(r"^[ \t]*-?[ \t]*hàng[ \t]*hóa[ \t]*:(.*?)(?=^[ \t]*-[ \t]*[^\n+:]{2,40}:|\Z)",
                   text, flags=re.IGNORECASE | re.MULTILINE | re.DOTALL)
    if hm and hm.group(1).strip():
        text = hm.group(1)
    prod_queries: list[str] = re.findall(r"\b[A-Za-z]+\s+[A-Za-z]\d{2,4}\b", text)
    prod_queries += re.findall(r"(?:mã\s+|\+\s*)(\d{5,8})\b", text, re.I)
    # 1. Mã hàng dạng SJ-BESTRUN-42, 3M-H700-W, JG_DK_018...
    for code in re.findall(r"\b[A-Za-z0-9]{2,}(?:[-_][A-Za-z0-9]{2,})+\b", text):
        if not re.match(r"^\d{2}\.\d{2}\.\d{4}$", code):
            prod_queries.append(code)
    # 2. Tên dòng sản phẩm phổ biến trong BHLĐ / sau hãng hoặc loại hàng
    for m in re.finditer(
        r"(?:jogger|safety\s+jogger|sami|3m|adela|cov|king|hans|usafety|ziben|panggrim|kcept|zboot)\s+([A-Za-z0-9-]{2,20})",
        text,
        flags=re.IGNORECASE,
    ):
        prod_queries.append(m.group(1).strip())
    # 3. Tên mã/dòng viết HOA (vd: MULTITASK, SUPERPRO, DAKAR, BESTRUN, CADOR, H700, SK201)
    for tok in re.findall(r"\b[A-Z][A-Z0-9-]{3,18}\b", text):
        if tok not in ("TNHH", "LASA", "AMIS", "EXCEL", "NHAP", "KSDTT", "KTMBH", "BHLD", "CÔNG", "CHƯA"):
            prod_queries.append(tok)
    for m in re.finditer(r"(?:giá\s+(?:cho\s+)?)([A-Za-zÀ-ỹ0-9-]{3,20})\s+(?:là|=|\d)", text, flags=re.IGNORECASE):
        w = m.group(1).strip()
        if w.lower() not in ("bán", "lẻ", "thương", "mại", "chưa", "gồm", "vat", "tổng", "nhập"):
            prod_queries.append(w)

    # Khử trùng lặp giữ thứ tự, giới hạn tối đa 2 KH + 5 SP để tra nhanh
    def dedup(items: list[str], limit: int) -> list[str]:
        seen: set[str] = set()
        out: list[str] = []
        for x in items:
            k = x.strip().lower()
            if k and k not in seen:
                seen.add(k)
                out.append(x.strip())
                if len(out) >= limit:
                    break
        return out

    return dedup(cust_queries, 2), dedup(prod_queries, prod_limit)


def _crm_data_block(crm_data: Optional[dict]) -> str:
    if not crm_data:
        return ""
    if not crm_data.get("ok"):
        return f"\nKết quả tra cứu AMIS CRM tự động: KHÔNG THÀNH CÔNG ({crm_data.get('error', '')}).\n"
    slim = {
        "checked_at": crm_data.get("checked_at"),
        "customers": [
            {"query": c.get("query"), "rows": (c.get("rows") or [])[:8], **({"error": c["error"]} if c.get("error") else {})}
            for c in (crm_data.get("customers") or [])
        ],
        "products": [
            {"query": p.get("query"), "rows": (p.get("rows") or [])[:60], **({"error": p["error"]} if p.get("error") else {})}
            for p in (crm_data.get("products") or [])
        ],
        "inventory": [
            {
                "query": inv.get("query"),
                "checked_at": inv.get("checked_at"),
                "headers": inv.get("headers"),
                "by_warehouse": inv.get("by_warehouse"),
                **{k: inv[k] for k in ("other_warehouses", "unlocated", "warehouse_errors") if inv.get(k)},
            }
            for inv in (crm_data.get("inventory") or [])
        ],
        **({"process": crm_data["process"]} if crm_data.get("process") else {}),
    }
    return f"""
<du_lieu_amis_crm>
Dữ liệu đã được hệ thống LASAAI tra cứu TRỰC TIẾP từ AMIS CRM bằng phiên riêng của nhân sự (KHÔNG cần tự mở lại trình duyệt; hãy dùng trực tiếp dữ liệu dưới đây — cột Khách hàng gồm: [Mã KH, Loại KH, Tên KH, MST, ĐT, Email, Lĩnh vực, Địa chỉ hóa đơn, Tỉnh/TP, ...]; cột Sản phẩm gồm: [Mã SP, Tên SP, Hãng, ĐVT, Giá bán lẻ CRM gồm VAT, Thuế suất VAT]; cột Tồn kho (`inventory.by_warehouse`) gồm: [Mã hàng hóa, Tên hàng hóa, Loại hàng hóa, Đơn vị tính, Số lượng tồn, SL đã đặt chưa giao, SL có thể đặt]):
{json.dumps(slim, ensure_ascii=False, indent=1)}
</du_lieu_amis_crm>
"""


def _is_quote(job):
    return (job.get("skill_id") or DEFAULT_SKILL_ID).startswith("lasa-bao-gia-")


def _codex_only(job):
    """Codex làm toàn bộ như trên ChatGPT, nhận nguyên văn lời sale; app không tra trước."""
    return _is_quote(job) or job.get("skill_id") in (ORDER, VTP_ORDER)


def _skill_rules(skill_id, paths):
    if not skill_id.startswith("lasa-bao-gia-"):
        return "Chỉ thực hiện nghiệp vụ của kỹ năng đã chọn. Trả các trường không áp dụng dưới dạng null hoặc danh sách rỗng theo schema."
    return _codex_quote_rules(skill_id, paths)


def _codex_quote_rules(skill_id, paths):
    price_type = "commercial" if skill_id == COMMERCIAL else "retail"
    price_rule = ("Mọi dòng điền approved_sell_price_ex_vat = giá thương mại đã duyệt, trước VAT, chưa làm tròn (nguồn ghi gồm VAT thì chia 1 + VAT), "
                  "crm_retail_price_inc_vat để null, giá mua đã xác minh điền ở buy_price_*." if skill_id == COMMERCIAL
                  else "Giá bán lẻ CRM điền crm_retail_price_inc_vat. Mã chưa có giá bán lẻ CRM: để null và điền giá mua chưa VAT đã xác minh ở buy_price_ex_vat, app nhân hệ số theo mẫu. "
                       "Giá bán riêng đã duyệt điền approved_sell_price_ex_vat (trước VAT). Khách không cho tên thì để customer.name trống." if skill_id == RETAIL
                  else "Giá riêng: price_type commercial + approved_sell_price_ex_vat.")
    round_rule = ("trên 100.000 đ tròn nghìn, từ 10.000 đến 100.000 đ tròn trăm, dưới 10.000 đ tròn chục); thành tiền, VAT và tổng tính từ giá đã làm tròn đó.")
    round_rule = ("Báo nhanh trong chat dùng giá đã gồm VAT, giữ đúng giá CRM, không làm tròn theo mẫu. Chỉ khi lập file mới dùng giá trước VAT làm tròn theo mẫu (" + round_rule
                  + " Nếu tổng trong file khác số đã báo trong chat thì nêu chênh lệch trong message." if skill_id == RETAIL
                  else "Làm tròn giá (thay cho câu \"dùng cách làm tròn của mẫu ngay trong bản sơ bộ\" trong tài liệu skill): báo giá trong chat LUÔN dùng đúng giá gốc trước VAT của nguồn, "
                       "không làm tròn nghìn/trăm/chục, kể cả khi dự kiến lập file; chỉ bỏ phần lẻ dưới 1 đồng; thành tiền, VAT và tổng tính từ giá gốc đó. "
                       "Khi xuất file, mặc định app làm tròn đơn giá trước VAT theo mẫu (" + round_rule
                       + " Nếu làm tròn đổi số tiền thì nêu trong message một câu: đơn giá gốc → đơn giá trong file, tổng trong file và phần chênh so với tổng đã báo. "
                       "Người dùng yêu cầu giữ nguyên giá/không làm tròn (ở bất kỳ lượt nào, chưa đổi ý) thì thêm \"keep_exact_price\": true ở cấp ngoài cùng của quote_payload_json: file in đúng giá gốc, "
                       "không nói là mẫu bắt buộc làm tròn. Không ai yêu cầu thì không thêm trường này.")
    return f"""
- Tệp/thư mục thật trong dữ liệu chung: mẫu báo giá `{paths['template_file']}`, hướng dẫn điền mẫu `{paths['guide_file']}`, bảng giá thương mại `{paths['commercial_dir']}`, quy định giá bán lẻ `{paths['retail_rule_file']}`, tổng hợp báo giá NCC `{paths['ncc_dir']}`, báo giá gốc NCC `{paths['ncc_raw_dir']}`, ảnh LASA `{paths['images_dir']}`, ảnh Safety Jogger `{paths['jogger_images_dir']}`, danh bạ Kinh doanh `{paths['contacts_file']}`, thư mục báo giá tháng `{paths['quotes_month_dir']}`.
{EXPORT_RULE}
- quote_payload_json là chuỗi JSON để app đổ vào mẫu (thay ví dụ bằng dữ liệu đã xác minh): `{{"is_draft": true, "export_pdf": true, "price_type": "{price_type}", "payment_term": "3.1", "delivery_term": "5.1", "customer": {{"name": "...", "address": "...", "tax_code": "...", "contact": "...", "phone": "...", "email": "..."}}, "sales": {{"name": "...", "phone": "...", "email": "..."}}, "items": [{{"code": "...", "description": "...", "unit": "Đôi", "quantity": 5, "vat_rate": 0.08, "crm_retail_price_inc_vat": null, "approved_sell_price_ex_vat": null, "buy_price_inc_vat": null, "buy_price_ex_vat": null, "price_source": "...", "price_note": "...", "stock_note": "...", "delivery_note": "", "status_text": "...", "image_path": "/đường/dẫn/ảnh.jpg", "image_source": "..."}}]}}`. {price_rule} VAT dạng tỷ lệ (0.08). Các Size cùng mã, cùng giá, VAT và điều kiện giao gộp một item như file mẫu: description dòng 1 tên hàng, dòng sau `Size 40/2;Size 41/2` (Size/SL), quantity tổng, code dạng `JG_BR_S3_40 / _41`. is_draft=false chỉ khi người dùng yêu cầu bản chính thức.
- {round_rule}
- Các trường lines/totals/customer điền khớp payload khi có; questions/warnings/pending điền nếu có, files=[] và quote_number=null."""


def _message_rule(skill_id: str) -> str:
    if LIVE_LOCKED and skill_id in (ORDER, VTP_ORDER):
        return ('"message" là nguyên văn câu trả lời của bạn theo skill (Markdown), viết gọn như ChatGPT: dòng tiêu đề in đậm (khách, mã KH), bảng hàng '
                '(mã, tên và size, SL, tồn kho xuất, đơn giá gồm VAT, thành tiền), dòng tổng, rồi mỗi ý một dòng ngắn cho các ô cần nhập trên đơn'
                + (', phần vận đơn và dòng ghi bảng hàng lẻ' if skill_id == VTP_ORDER else '') +
                '; điểm cần sale quyết định nêu ngay dưới bảng. Gọi sale là "anh/chị". Câu cuối nói rõ đây là bản soạn, đơn chưa được tạo, sale tự nhập trên AMIS. '
                'Không hỏi xác nhận lưu. quote_number để null, lines để [], totals để null.')
    if skill_id == ORDER:
        return ('"message" là nguyên văn câu trả lời của bạn theo skill (Markdown), viết gọn như ChatGPT. Trước khi lưu: dòng tiêu đề in đậm '
                '(khách, mã KH), bảng hàng (mã, tên và size, SL, tồn kho xuất, đơn giá gồm VAT, thành tiền), dòng tổng, rồi mỗi ý một dòng ngắn: '
                'Xuất kho và Đơn vị, hạn giao, phương thức giao, người nhận, SĐT, địa chỉ; điểm cần sale quyết định (thiếu tồn, giá lệch, nghi trùng đơn) '
                'nêu ngay dưới bảng; câu cuối hỏi xác nhận lưu. Gọi sale là "anh/chị". Sau khi lưu: số đơn, trạng thái thực tế trên CRM, tổng, tên phiếu PDF, rồi câu hỏi gửi phiếu theo mục 5. '
                'Không viết preview_id, đường dẫn hay tên lệnh vào message. quote_number để null, lines để [], totals để null.')
    if skill_id == VTP_ORDER:
        return ('"message" là nguyên văn câu trả lời của bạn theo skill (Markdown), viết gọn như ChatGPT. Trước khi lưu: dòng tiêu đề in đậm '
                '(khách, mã KH), bảng hàng (mã, tên và size, SL, tồn kho xuất, đơn giá gồm VAT, thành tiền), dòng tổng, rồi mỗi ý một dòng ngắn: '
                'Xuất kho và Đơn vị, hạn giao, người nhận, SĐT, địa chỉ; vận đơn (gói, trọng lượng, dịch vụ, bên trả cước, thu hộ nếu có, cước nếu đã có); '
                'điểm cần sale quyết định nêu ngay dưới bảng; câu cuối hỏi xác nhận lên đơn và tạo vận đơn. Gọi sale là "anh/chị". '
                'Sau khi lưu: số đơn bán, mã vận đơn, cước, bên trả cước, tab và dòng trong bảng hàng lẻ; dừng giữa chừng thì ghi bước cuối đã xác minh và phần còn lại. '
                'Không viết preview_id, đường dẫn hay tên lệnh vào message. quote_number để null, lines để [], totals để null.')
    if skill_id == INVENTORY:
        return '"message" là toàn bộ kết quả theo mục 4 của skill.'
    if skill_id == DEBT:
        return '"message" là nguyên văn câu trả lời cuối của bạn theo skill, như khi chạy skill trực tiếp trên Codex.'
    if skill_id == RETAIL:
        return ('"message" là nguyên văn câu trả lời của bạn theo skill (Markdown), viết gọn như ChatGPT: dòng tiêu đề in đậm, bảng sơ bộ ngắn '
                'cho nhân sự, một câu tổng đã gồm VAT và phí giao, câu hỏi thực sự cần để chốt (nếu có), rồi đoạn tin nhắn Zalo gửi khách đặt trong '
                'khối ``` để sale bấm sao chép (không Markdown bên trong). Ghi chú nội bộ cho nhân sự (giá mua, nguồn, tồn từng kho, lợi nhuận, phần chưa '
                'xác minh) đặt ngắn gọn trong "warnings", không viết vào message. Khách lẻ thường không cần file: chỉ gợi ý xuất file khi người dùng đã nhắc tới file.')
    if skill_id.startswith("lasa-bao-gia-"):
        return ('"message" là nguyên văn câu trả lời của bạn theo skill (Markdown), viết gọn như ChatGPT: dòng tiêu đề in đậm '
                '(khách, mã KH nếu có), bảng hàng, một câu VAT và tổng; chỉ thêm một câu cho điều Kinh doanh cần biết ngay '
                '(thiếu hàng, giao không kịp) và câu hỏi thực sự cần để chốt. Ghi chú nội bộ cho nhân sự theo skill (tồn từng kho, '
                'điều khoản đề xuất, nguồn/ngày giá, giá vốn, phần chưa xác minh) đặt ngắn gọn trong "warnings", không viết vào message.')
    return '"message" là một câu kết quả rõ ràng.'


def _sale_text(text: str, attachments: Optional[list[str]] = None) -> str:
    """Nguyên văn khung chat của sale; chỉ nối đường dẫn khi có tệp đính kèm."""
    return text + ("\n\n" + "\n".join(attachments) if attachments else "")


def _developer_instructions(job: dict) -> str:
    """Skill và môi trường app, nạp một lần khi mở phiên Codex (không trộn vào lời sale)."""
    return _first_prompt(job)


def _first_prompt(job: dict) -> str:
    today = time.strftime("%d/%m/%Y")
    skill_id = job.get("skill_id") or DEFAULT_SKILL_ID
    skill_body, skill_dir, skill_refs, skill_assets = _read_skill(skill_id)
    refs_text = (
        "\n- **Tài liệu tham chiếu đi kèm skill (ĐỌC KHI CẦN):**\n"
        + "\n".join(f"  + `{p}`" for p in skill_refs)
        if skill_refs
        else ""
    )
    assets_text = (
        "\n- **Tệp mẫu/assets đi kèm skill:**\n"
        + "\n".join(f"  + `{p}`" for p in skill_assets)
        if skill_assets
        else ""
    )
    owner_name = job.get("owner_name") or "(chưa rõ)"
    owner_dept = job.get("owner_department") or "Kinh doanh"
    owner_crm = job.get("owner_crm_account") or "(chưa cấu hình)"
    crm_connected = job.get("crm_connected", False)
    crm_profile_dir = job.get("crm_profile_dir") or ""
    paths = resolve_lasa_paths()
    lasa_root = paths["root"]
    mode_label = (
        f"Phương án 2 — {'Ổ mạng' if lasa_root.startswith('/Volumes/') else 'Bản sao cục bộ của ổ Dữ liệu chung'} `{lasa_root}`"
        if paths["mode"] == "PA2_VOLUME"
        else f"Phương án 1 — Thư mục cục bộ `DATA_AI` ({lasa_root})"
    )
    mount_warn = (
        ""
        if paths["ai_dir_exists"]
        else f"\n⚠️ LƯU Ý: Đường dẫn `{paths['ai_dir']}` hiện chưa truy cập được (có thể ổ mạng chưa mount). Nếu không đọc được file mẫu/bảng giá thì ghi vào `pending`."
    )
    crm_block = _crm_data_block(job.get("crm_lookup"))
    ref_text = ""
    for ref in skill_refs:
        try:
            ref_text += "\n" + Path(ref).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            pass
    drives = list(dict.fromkeys(re.findall(r"`((?:[A-Za-z]:|\\\\[^\\`]+)\\[^`]*)`", skill_body + ref_text)))
    drive_text = (
        f"\n- Ổ Windows/máy chủ trong skill là thư mục con của `{lasa_root}` (LASA_DATA_ROOT). Tạo thư mục con nếu chưa có:\n"
        + "\n".join(f"  + `{d}` → `{drive_path(d)}`" for d in drives)
        if drives else ""
    )
    crm_status_text = (
        f"ĐÃ ĐĂNG NHẬP ({owner_crm}) — tự tra AMIS bằng phiên này theo hướng dẫn bên dưới."
        if crm_connected and (skill_id == DEBT or _codex_only(job))
        else f"ĐÃ ĐĂNG NHẬP ({owner_crm}) — dữ liệu tra cứu trực tiếp nằm trong thẻ <du_lieu_amis_crm> bên dưới."
        if crm_connected and job.get("crm_lookup", {}).get("ok")
        else (
            f"ĐÃ ĐĂNG NHẬP tại {crm_profile_dir} nhưng tra tự động chưa ra kết quả ({job.get('crm_lookup', {}).get('error', '')})."
            if crm_connected
            else "HẾT HẠN / CHƯA ĐĂNG NHẬP — không tra được AMIS; nói rõ cho người dùng bấm 'Quản lý phiên CRM' để kết nối lại rồi chạy lại." if _codex_only(job)
            else "CHƯA ĐĂNG NHẬP (nếu cần tra AMIS CRM thì ghi 'AMIS CRM' vào pending và làm tiếp phần còn lại bằng dữ liệu trong thư mục dữ liệu LASA)."
        )
    )
    crm_tool_hint = (
        f"""
- **Công cụ tra cứu AMIS CRM chạy ngầm (khi cần tra thêm khách hàng, mã hàng hoặc tồn kho theo kho HCM/HN/KA mà `<du_lieu_amis_crm>` chưa có):**
  + Tra tồn kho (`SL có thể đặt` theo từng kho): `"{sys.executable}" "{CRM_LOOKUP_SCRIPT}" inventory --profile "{crm_profile_dir}" --query "<MÃ_HÀNG>"`
  + Tra hàng hóa: `"{sys.executable}" "{CRM_LOOKUP_SCRIPT}" product --profile "{crm_profile_dir}" --query "<MÃ_HOẶC_TÊN>"`
  + Tra khách hàng: `"{sys.executable}" "{CRM_LOOKUP_SCRIPT}" customer --profile "{crm_profile_dir}" --query "<TÊN_KH_HOẶC_MST>"`
  *(Ưu tiên dùng công cụ CLI trên thay vì mở trình duyệt desktop để chạy ngầm ổn định và chính xác. Chạy thẳng, không đọc mã nguồn crm_lookup.py. Chạy lần lượt từng lệnh, không chạy song song vì dùng chung một phiên trình duyệt. `ok=false` là chưa tra được, không phải không có dữ liệu: chạy lại lệnh đó.)*"""
        if crm_profile_dir and (crm_connected or _codex_only(job))
        else ""
    )
    if skill_id == DEBT:
        crm_tool_hint = _debt_rules(crm_profile_dir if crm_connected else "")
    if LIVE_LOCKED and skill_id in (ORDER, VTP_ORDER):
        crm_tool_hint += _locked_order_rules()
    elif skill_id == ORDER:
        crm_tool_hint += _order_rules(crm_profile_dir)
    elif skill_id == VTP_ORDER:
        crm_tool_hint += _vtp_rules(crm_profile_dir)
    if skill_id == INVENTORY:
        crm_tool_hint = _inventory_rules(crm_profile_dir)
        crm_block += _pi_data_block(job.get("pi_lookup")) + _calc_block(job)
    sale_block = "" if _codex_only(job) else f"""
Thông tin Kinh doanh bàn giao:
{_handover_block(job["handover"])}
{_attachments_block(job.get("attachments") or [])}
Yêu cầu:
{job["request"]}
"""
    suggest_rule = "" if _codex_only(job) else "- Đặt suggested_reply là null khi còn câu hỏi hoặc đang chờ xác nhận.\n"
    if _codex_only(job):
        owner_name = (job.get("handover") or {}).get("quoter") or owner_name
    return f"""Bạn là trợ lý nghiệp vụ Kinh doanh của LASA, chạy trong app LASAAI. Làm đúng 100% quy trình của skill `{skill_id}` dưới đây.

<quy_trinh skill="{skill_id}" dir="{skill_dir}">
{skill_body}
</quy_trinh>
{refs_text}{assets_text}

Môi trường dữ liệu LASA đang kết nối ({mode_label}):{mount_warn}
- Thư mục gốc dữ liệu chung: `{lasa_root}`{drive_text}
{_skill_rules(skill_id, paths)}
- Nhân sự đang thao tác: {owner_name} (Phòng {owner_dept})
- Tài khoản AMIS CRM của nhân sự: {owner_crm}
- Trạng thái phiên AMIS CRM: {crm_status_text}{crm_tool_hint}
{crm_block}
Quy tắc khi chạy trong app:
- Hôm nay là {today}. Thư mục làm việc tạm: {BHLD_WORKDIR}
- Nếu yêu cầu quá sơ sài (thiếu dữ liệu cốt lõi theo quy trình skill) thì trả status "need_info", gom gọn câu hỏi vào "questions".
- Không gửi báo giá/hợp đồng cho khách, không bấm Lưu trên CRM khi người dùng chưa xác nhận.
- Không đọc được nguồn nào thì ghi nguồn đó vào "pending", làm tiếp phần còn lại bằng nguồn đọc được.
- "files" là đường dẫn đầy đủ của các file Excel/Word/PDF đã lưu. {_message_rule(skill_id)}
{suggest_rule}- Số tiền là số VND, không định dạng. Thiếu thì để null.
- Người dùng gõ HỦY hoặc DỪNG thì dừng ngay, trả status "cancelled" và nói đã làm tới đâu.
{LOCK_RULE if LIVE_LOCKED else ""}{sale_block}"""


def _reply_prompt(
    text: str,
    attachments: Optional[list[str]] = None,
    crm_data: Optional[dict] = None,
) -> str:
    att_block = _attachments_block(attachments or [])
    crm_block = _crm_data_block(crm_data)
    return f"""Người dùng trả lời:
{text}
{att_block}{crm_block}
{LOCK_RULE if LIVE_LOCKED else ""}Tiếp tục đúng kỹ năng đã chọn, trả JSON theo schema hiện tại."""


# ── Chạy Codex ──────────────────────────────────────────────────────────────
def _config_args() -> list[str]:
    args = [
        "-c", f"sandbox_mode={BHLD_SANDBOX}",
        "-c", f"model_reasoning_effort={BHLD_REASONING}",
    ]
    if BHLD_WRITABLE_DIRS:
        args += ["-c", f"sandbox_workspace_write.writable_roots={json.dumps(BHLD_WRITABLE_DIRS)}"]
    if BHLD_MODEL:
        args += ["-c", f"model={BHLD_MODEL}"]
    for item in BHLD_CODEX_CONFIG:
        args += ["-c", item]
    return args


def _build_cmd(job: dict, out_file: Path) -> list[str]:
    schema = ROOT_DIR / "quote_schema.json" if _is_quote(job) else BHLD_SCHEMA_FILE
    common = [
        "--skip-git-repo-check",
        "--json",
        "--output-schema", str(schema),
        "-o", str(out_file),
        *_config_args(),
    ]
    if job.get("thread_id"):
        return [BHLD_CODEX_BIN, "exec", "resume", *common, job["thread_id"], "-"]
    if _codex_only(job):
        # Chuỗi JSON (giữ Unicode) cũng là chuỗi TOML hợp lệ
        common += ["-c", "developer_instructions=" + json.dumps(_developer_instructions(job), ensure_ascii=False)]
    return [BHLD_CODEX_BIN, "exec", *common, "-C", str(BHLD_WORKDIR), "-"]


def _describe_event(event: dict) -> Optional[str]:
    """Rút một dòng tiến độ ngắn từ sự kiện JSON của codex exec."""
    item = event.get("item") or {}
    kind = item.get("type")
    if event.get("type") != "item.completed" or not kind:
        return None
    if kind == "command_execution":
        cmd = str(item.get("command", "")).strip().replace("\n", " ")
        return f"⚙️ {cmd[:140]}"
    if kind == "file_change":
        paths = [c.get("path", "") for c in item.get("changes", [])]
        return f"📝 Ghi file: {', '.join(Path(p).name for p in paths)[:140]}"
    if kind == "mcp_tool_call":
        return f"🌐 {item.get('server', '')}.{item.get('tool', '')}"
    if kind == "web_search":
        return f"🔎 {str(item.get('query', ''))[:140]}"
    if kind == "reasoning":
        text = str(item.get("text", "")).strip().splitlines()
        return f"💭 {text[0].strip('*')[:140]}" if text else None
    return None


def _run_codex_profile_locked(job: dict, prompt: str) -> dict:
    """Codex tự mở profile AMIS của nhân sự: giữ khóa profile để backend không mở cùng lúc."""
    from backend.services.crm_session_service import get_profile_lock

    owner_id = int(job.get("owner_id") or 0)
    lk = get_profile_lock(owner_id) if owner_id > 0 and job.get("crm_connected") else None
    got = bool(lk and lk.acquire(timeout=60))
    try:
        return _run_codex_blocking(job, prompt)
    finally:
        if got:
            lk.release()


def _run_codex_blocking(job: dict, prompt: str) -> dict:
    out_file = BHLD_WORKDIR / f".result_{job['id']}_{uuid.uuid4().hex[:6]}.json"
    cmd = _build_cmd(job, out_file)
    stderr_tail: list[str] = []
    proc = subprocess.Popen(
        cmd,
        cwd=str(BHLD_WORKDIR),
        # Mốc lượt chat: crm_sale_order.py chỉ lưu đơn mà sale đã xem ở lượt trước
        env={**os.environ, "LASAAI_TURN_AT": str(job.get("started_at") or "")},
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    _procs[job["id"]] = proc

    def drain_stderr():
        for line in proc.stderr:
            stderr_tail.append(line.rstrip())
            del stderr_tail[:-20]

    threading.Thread(target=drain_stderr, daemon=True).start()
    timed_out = threading.Event()

    def on_timeout():
        timed_out.set()
        proc.kill()

    killer = threading.Timer(BHLD_TIMEOUT, on_timeout)
    killer.start()
    try:
        proc.stdin.write(prompt)
        proc.stdin.close()
        stdout_errors: list[str] = []
        for line in proc.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            etype = event.get("type")
            if etype == "thread.started" and event.get("thread_id"):
                job["thread_id"] = event["thread_id"]
            elif etype == "error" and event.get("message"):
                stdout_errors.append(str(event["message"]))
            elif etype == "turn.failed":
                msg = (event.get("error") or {}).get("message")
                if msg:
                    stdout_errors.append(str(msg))
            step = _describe_event(event)
            if step:
                job["progress"] = (job.get("progress", []) + [step])[-MAX_PROGRESS:]
                job["updated_at"] = time.time()
        proc.wait()
    finally:
        killer.cancel()
        _procs.pop(job["id"], None)

    try:
        if job.get("_cancel"):
            return {"status": "cancelled", "message": "Đã dừng theo yêu cầu."}
        if proc.returncode != 0 or not out_file.exists():
            detail = (
                " | ".join(dict.fromkeys(stdout_errors[-2:]))
                or " | ".join(stderr_tail[-3:])
                or f"mã thoát {proc.returncode}"
            )
            if timed_out.is_set():
                detail = f"quá {BHLD_TIMEOUT // 60} phút"
            raise RuntimeError(f"Codex CLI lỗi: {detail[:400]}")
        return _strip_codex_citations(json.loads(out_file.read_text(encoding="utf-8")))
    finally:
        try:
            out_file.unlink()
        except OSError:
            pass


_CITATION_RE = re.compile(r"\s*:codex-file-citation\{[^}]*\}")


def _strip_codex_citations(obj):
    """Loại bỏ thẻ kỹ thuật `:codex-file-citation{...}` do Codex CLI tự gắn để giao diện sạch."""
    if isinstance(obj, str):
        return _CITATION_RE.sub("", obj).strip()
    if isinstance(obj, list):
        return [_strip_codex_citations(item) for item in obj]
    if isinstance(obj, dict):
        return {k: _strip_codex_citations(v) for k, v in obj.items()}
    return obj


def _locked_batch_lookup(owner_id: int, profile_dir: str, c_qs: list[str], p_qs: list[str], warehouse: Optional[str] = None, locate_others: bool = False, process_qs: Optional[list[str]] = None, inventory_all: bool = False) -> dict:
    from backend.services.crm_session_service import get_profile_lock, mark_crm_session_expired

    lk = get_profile_lock(owner_id)
    if not lk.acquire(timeout=15):
        return {"ok": False, "error": "Phiên AMIS CRM đang bận làm mới, bỏ qua tra tự động lượt này."}
    try:
        res = batch_lookup_crm(profile_dir, c_qs, p_qs, inventory_queries=list(p_qs) if inventory_all else None,
                               warehouse=warehouse, locate_others=locate_others, process_queries=process_qs)
    finally:
        lk.release()
    if res.get("need_login"):
        mark_crm_session_expired(owner_id)
    return res


INVENTORY = "lasa-kiem-tra-ton-kho-va-hang-nk"
DEBT = "lasa-doi-chieu-cong-no"
ORDER = "lasa-len-don-ban-tieu-chuan"
VTP_ORDER = "lasa-len-don-ban-vtp"
ORDER_STATE_DIR = BHLD_WORKDIR / "don_ban_dien_thu"


def _locked_order_rules() -> str:
    """Khi khóa: Codex chỉ tra cứu và soạn đơn, sale tự nhập trên AMIS."""
    return """
- Lên đơn đang ở chế độ soạn thử: chỉ dùng crm_lookup.py ở trên để tra mã khách, mã hàng từng size, giá và tồn kho xuất. Từ đó soạn đủ các ô theo skill để sale tự nhập. Dữ liệu nào chưa đọc được thì ghi chưa kiểm tra, không đoán. Không chạy crm_sale_order.py hay crm_vtp_order.py.
- Gợi ý chat tiếp: suggested_reply là câu trả lời mẫu cho điều đang hỏi, chỗ phải điền để trong <...>; không còn gì để hỏi thì để null. Không gợi ý "Lưu đơn"."""


def _order_rules(crm_profile_dir: str) -> str:
    """Chỉ đường cho môi trường app; nghiệp vụ theo nguyên văn SKILL.md."""
    if not crm_profile_dir:
        return ""
    py = f'"{sys.executable}" "{CRM_ORDER_SCRIPT}"'
    prof = f'--profile "{crm_profile_dir}"'
    out = drive_path("E:\\DU LIEU ĐAT HANG\\08. PHIẾU XUẤT HÀNG & ĐNTT")
    return f"""
- **Công cụ lên đơn (thao tác đúng form Mẫu tiêu chuẩn trên AMIS bằng phiên của nhân sự, chạy ngầm). Dùng công cụ này cho mục 2, 3, 4 của skill, không tự viết script mở form đơn hàng, không đọc mã nguồn. Mỗi lệnh có thể chạy 30-90 giây, chờ chạy xong, không chạy song song:**
  + Điền thử, KHÔNG tạo đơn: `{py} preview {prof} --state-dir "{ORDER_STATE_DIR}" --order - <<'JSON'` rồi JSON `{{"customer_code": "KH...", "warehouse": "HCM|HN|KA", "items": [{{"code": "<mã CRM đúng size>", "quantity": 5}}]}}`. Chỉ thêm khi sale có nói: `price_after_tax` ở từng dòng (giá đã chốt, gồm VAT), `deadline` (DD/MM/YYYY), `delivery_method` ("Kho chủ động SẮP XẾP GIAO HÀNG", "Khách TỰ SẮP XẾP lấy hàng", "Giao qua CHÀNH XE", "Giao qua dịch vụ THỨ 3 (GHN-VTP-AHA...)"), `receiver`, `phone`, `address`, `note_sale`, `note_accounting`. Sale không nói thì bỏ trống: AMIS tự điền theo hồ sơ khách, giá theo chính sách CRM; hạn giao và phương thức giao công cụ tính đúng quy tắc của skill. Kết quả là những gì đang hiện trên form (`form`), điểm cần chú ý (`need_attention`) và `preview_id`.
  + Lưu đơn: `{py} save {prof} --state-dir "{ORDER_STATE_DIR}" --preview-id <preview_id> --out-dir "{out}" --short-name "<TÊN KHÁCH NGẮN>"`. Công cụ điền lại, so với bản sale đã xem, bấm Lưu, mở lại đơn đối chiếu, xuất phiếu PGH KO CÓ ĐƠN GIÁ và đặt tên theo quy cách thư mục. `short-name` là tên gọi ngắn của khách như ví dụ VĨNH MỘC.
  + Đơn gần đây của khách (đối chiếu trùng, kết quả lưu chưa rõ): `{py} orders {prof} --query "<mã khách hoặc số đơn>"`
  + Xuất lại phiếu, hoặc bản có giá (thêm `--with-price`): `{py} pdf {prof} --order-id <id đơn> --out-dir "{out}" --short-name "<TÊN KHÁCH NGẮN>"`
- Trình tự bắt buộc: (1) đủ khách, kho, hàng thì tra mã khách và mã từng size bằng crm_lookup.py rồi chạy preview, trình bảng kiểm tra và hỏi xác nhận; thiếu hoặc có nhiều bản ghi phù hợp thì hỏi (status "need_info"), không tự chọn. (2) Chỉ chạy save khi sale xác nhận lưu ở lượt chat sau, với preview_id của đúng bảng vừa trình. Sale sửa bất kỳ điểm nào thì preview lại và trình lại. Yêu cầu ban đầu có chữ "lên đơn" hay "lưu luôn" chưa phải là xác nhận bảng.
- Lệnh save trả `saved: "unclear"` hoặc bị ngắt giữa chừng: chạy orders để đối chiếu, báo đúng tình trạng, không lưu lại khi sale chưa quyết định. `saved: true` là đơn đã có trên CRM, tuyệt đối không tạo lại dù bước PDF lỗi (chạy lệnh pdf). `differences` khác rỗng thì báo sale.
- "files" là `file` mà lệnh save/pdf trả về. `pdf_check` không ghi "khớp đơn" thì mở PDF kiểm tra.
- App chưa có kết nối Zalo: khi sale yêu cầu gửi, chuẩn bị đúng phiếu, ghi rõ nhóm nhận và lời nhắn theo mục 5 để sale tự gửi, không báo là đã gửi.
- Mục 6 (đặt bổ sung trên AMIS Quy trình), chỉ khi sale yêu cầu: chạy ngầm bằng `{sys.executable}` + Playwright `p.chromium.launch_persistent_context("{crm_profile_dir}", headless=True)`. Trình nội dung và chờ sale xác nhận ở lượt sau rồi mới bấm Lưu nháp hoặc Gửi.
- Gợi ý chat tiếp: suggested_reply là một câu ngắn theo lời của sale cho bước kế tiếp, app hiện mờ để sale bấm Tab. Vừa trình bảng: "Lưu đơn". Đang hỏi: câu trả lời mẫu, chỗ phải điền để trong <...>. Đã lưu: ví dụ "Xuất thêm bản có giá". Không tự điền số liệu sale chưa cung cấp."""


def _vtp_rules(crm_profile_dir: str) -> str:
    """Chỉ đường cho môi trường app; nghiệp vụ theo nguyên văn SKILL.md."""
    if not crm_profile_dir:
        return ""
    py = f'"{sys.executable}" "{CRM_VTP_SCRIPT}"'
    prof = f'--profile "{crm_profile_dir}"'
    state = f'--state-dir "{ORDER_STATE_DIR}"'
    return f"""
- **Công cụ lên đơn VTP (thao tác đúng MẪU ĐƠN HÀNG VTP, trang Giao hàng trên AMIS và bảng hàng lẻ, chạy ngầm). Dùng công cụ này cho mục 1 đến 4 của skill, không tự viết script, không đọc mã nguồn. Mỗi lệnh có thể chạy 1-4 phút, chờ chạy xong, không chạy song song, không ngắt giữa chừng:**
  + Đơn mới, điền thử, KHÔNG tạo gì: `{py} preview {prof} {state} --order - <<'JSON'` rồi JSON `{{"customer_code": "KH...", "warehouse": "HCM|HN", "items": [{{"code": "<mã CRM đúng size>", "quantity": 2}}], "payer": "sender|receiver"}}`. `payer` là bên trả cước (sender = đầu gửi, receiver = đầu nhận), chỉ điền khi sale đã nói. Chỉ thêm khi sale có nói: `price_after_tax` ở từng dòng (giá đã chốt, gồm VAT), `deadline` (DD/MM/YYYY), `receiver`, `phone`, `note_sale`, `note_accounting`, `cod` (tiền thu hộ). Địa chỉ: `address` (đầy đủ) kèm `province` (tên tỉnh như trên CRM, vd "Hồ Chí Minh"), `ward` (vd "Phường Tây Thạnh"), `street` (số nhà, đường) theo địa chỉ sale đưa hoặc địa chỉ CRM đã điền; không tự đoán phường/xã. Đơn có hàng không phải giày: hỏi sale rồi điền `package` ("DƯỚI 10 KG" hoặc "TRÊN 10 KG") và `weight_g`. Kết quả gồm `form`, `shipment` (gói, trọng lượng, dịch vụ), `need_attention`, `sheet.sale_names` và `preview_id` khi đủ điều kiện lưu.
  + Đơn VTP đã lưu sẵn, làm tiếp phần còn thiếu: tìm id bằng `{py} orders {prof} --query "<số đơn hoặc mã khách>"`, rồi `{py} attach {prof} {state} --order-id <id> --payer <sender|receiver>` (thêm `--package`, `--weight-g`, `--cod` khi cần). Trả cước Viettel Post và `preview_id`.
  + Làm thật, một lệnh cho cả 4 bước (lưu đơn, tạo vận đơn, chép mã vào MÃ ĐƠN HÀNG, ghi bảng hàng lẻ): `{py} save {prof} {state} --preview-id <preview_id> --item-text "<tên hàng kèm size/số lượng, vd Giày CADOR S3 MID size 42/1 + 43/2>" --sale-name "<tên nhân viên đang thao tác, đúng cách ghi trong sale_names>"`.
- Trình tự bắt buộc: (1) đủ khách, kho, hàng thì tra mã khách và mã từng size bằng crm_lookup.py rồi preview, trình bảng kiểm tra và hỏi xác nhận; thiếu, có nhiều bản ghi phù hợp hoặc `need_attention` cần sale trả lời thì hỏi (status "need_info"), không tự chọn. Hỏi gộp bên trả cước trong cùng lượt. (2) Chỉ chạy save khi sale xác nhận ở lượt chat sau, với preview_id của đúng bảng vừa trình. Sale sửa bất kỳ điểm nào thì preview lại và trình lại. Yêu cầu ban đầu có chữ "lên đơn" hay "lưu luôn" chưa phải là xác nhận bảng. Vận đơn là lệnh thật gửi Viettel Post.
- Lệnh save dừng giữa chừng (`steps`): báo đúng bước đã xong và nguyên nhân. Sửa được nguyên nhân thì chạy lại đúng lệnh save đó, công cụ tự làm tiếp, không tạo lại đơn hay vận đơn. `saved` hoặc `shipment` là "unclear": không chạy lại, báo sale kiểm tra trên CRM/Viettel Post. Chỉ thêm `--retry-shipment` khi sale xác nhận ở lượt sau rằng lần trước chưa tạo vận đơn.
- `sheet.differences` khác rỗng thì báo sale, không tự sửa dòng người khác đã ghi. Không tự mở hay sửa bảng Google bằng cách khác. "files" để [].
- Gợi ý chat tiếp: suggested_reply là một câu ngắn theo lời của sale cho bước kế tiếp, app hiện mờ để sale bấm Tab. Vừa trình bảng: "Lên đơn và tạo vận đơn". Đang hỏi: câu trả lời mẫu, chỗ phải điền để trong <...>. Không tự điền số liệu sale chưa cung cấp."""


def _debt_rules(crm_profile_dir: str) -> str:
    """Chỉ chỉ đường cho môi trường app (phiên AMIS, Python, nơi lưu); nghiệp vụ theo nguyên văn SKILL.md."""
    py = sys.executable
    login = (f"""
- AMIS CRM: mở các link trong skill bằng phiên đã đăng nhập của nhân sự, chạy ngầm:
  `{py}` + Playwright `p.chromium.launch_persistent_context("{crm_profile_dir}", headless=True, viewport={{"width": 1366, "height": 860}})`.
  Không mở trình duyệt desktop, không đăng nhập lại, không bấm Lưu hay sửa dữ liệu CRM. Bị chuyển về trang đăng nhập thì ghi "AMIS CRM" vào pending."""
             if crm_profile_dir else "")
    return f"""{login}
- Python có openpyxl: `{py}`. Tệp mẫu là assets của skill ở trên.
- SKILL.md đã có nguyên văn ở trên, không mở lại; không đọc tài liệu plugin hay dò thêm ổ mạng."""
PI_SCRIPT = ROOT_DIR / "backend" / "scripts" / "pi_lookup.py"
_BRANDS = [
    (r"jogger|bestrun|balto|batto|dakar|cador|nordic|pacco|aura|x1100|rena", "JOGGER"),
    (r"ziben|worket", "ZIBEN"),
    (r"\bhans\b", "HANS"),
    (r"bullard", "BULLARD"),
    (r"honeywell|kings?\b", "HONEYWELL"),
]


def _skill_aliases() -> list[tuple[list[str], str]]:
    """Đọc bảng "Tên thường ghi → Mã hoặc tên để tra" ở mục 1 của SKILL.md (bản chuẩn trên ổ mạng)."""
    try:
        text = (sync_skills() / INVENTORY / "SKILL.md").read_text(encoding="utf-8")
    except OSError:
        return []
    out = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 2 or cells[0].startswith(("Tên thường ghi", "---")) or not line.lstrip().startswith("|"):
            continue
        left, right = cells
        m = re.search(r"Tra thẳng\s+(\S+)", right) or re.search(r"`([^`]+)`", right)
        query = m.group(1) if m else re.sub(r"^(?:Jogger|Worket|Ziben)\s+", "", right.split(".")[0])
        query = query.replace("…", "").strip(" .,")
        names = [n.strip() for n in re.split(r"\s+hoặc\s+", left) if n.strip()]
        if query and names:
            out.append((names, query))
    return out


def _apply_aliases(text: str, p_qs: list[str]) -> list[str]:
    low = unicodedata.normalize("NFC", text or "").casefold()
    hits = [q for names, q in _skill_aliases() if any(unicodedata.normalize("NFC", n).casefold() in low for n in names)]
    return list(dict.fromkeys([*hits, *p_qs]))


def _extract_lot_query(text: str) -> Optional[dict]:
    """Lấy số lô (156, PO158...) và hãng từ yêu cầu để backend đọc PI trước cho Codex."""
    lots: list[str] = []
    for line in (text or "").splitlines():
        if re.search(r"\b(?:lô|lo|PO|PI)\b|\bPO\s*\d", line, re.I):
            for m in re.finditer(r"(?<![\d.])(\d{3})(?![\d.])(?!\s*(?:đôi|đ\b|cái|chiếc|bộ))", line, re.I):
                lots.append(m.group(1))
    lots = list(dict.fromkeys(lots))[:6]
    if not lots:
        return None
    low = (text or "").lower()
    brand = next((b for pat, b in _BRANDS if re.search(pat, low)), "")
    models = [t for t in re.findall(r"\b[A-Z][A-Z0-9]{3,}\b", text or "") if t not in ("LASA", "AMIS", "HCM", "BLK")]
    return {"brand": brand, "lots": lots, "models": models}


def _run_pi_lookup_blocking(q: dict) -> dict:
    cmd = [sys.executable, "-I", str(PI_SCRIPT), "--brand", q["brand"], "--lot", *q["lots"]]
    env = dict(os.environ, LASA_DATA_ROOT=resolve_lasa_paths()["root"])
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=90, env=env)
        res = json.loads(out.stdout) if out.returncode == 0 else {"ok": False, "error": (out.stderr or "")[-400:]}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc)}
    return res  # giữ đủ mọi nhóm hàng trên PI để xác minh mã, phiên bản theo mục 3.2


async def _run_pi_prelookup(job: dict, text: str) -> Optional[dict]:
    if job.get("skill_id") != INVENTORY:
        return None
    q = _extract_lot_query(text)
    if not q:
        return None
    if not Path(resolve_lasa_paths()["root"]).exists():
        res = {"ok": False, "error": f"Chưa truy cập được thư mục dữ liệu ({resolve_lasa_paths()['root']}), chưa đọc được PI."}
        job["pi_lookup"] = res
        job["progress"] = (job.get("progress") or []) + ["⚠️ Chưa gắn ổ Dữ liệu chung, bỏ qua bước đọc PI."]
        return res
    job["progress"] = (job.get("progress") or []) + [f"📄 Đang đọc PI lô {', '.join(q['lots'])} trên ổ Dữ liệu chung..."]
    res = await asyncio.to_thread(_run_pi_lookup_blocking, q)
    job["pi_lookup"] = res
    found = [l["lot"] for l in res.get("lots", []) if l.get("found")]
    job["progress"] = job["progress"] + [
        f"✅ Đã đọc PI lô {', '.join(found)}." if found else f"⚠️ Không tìm thấy thư mục lô {', '.join(q['lots'])}."
    ]
    job["updated_at"] = time.time()
    return res


def _pi_data_block(pi: Optional[dict]) -> str:
    if not pi:
        return ""
    if not pi.get("ok"):
        return f"\nĐọc PI tự động KHÔNG THÀNH CÔNG ({pi.get('error', '')}). Dùng công cụ pi_lookup.py nếu cần.\n"
    return f"""
<du_lieu_lo_nhap_khau>
Backend đã đọc PI trong thư mục lô trên ổ Dữ liệu chung bằng `pi_lookup.py` (by_size = số đôi theo size EU, "model" = tên mẫu in trên PI, gán cho nhóm size theo vị trí nhãn trên trang, "color" = mã màu trên PI, "destination_on_pi" lấy từ dòng PO, "files" = mọi chứng từ trong thư mục lô). Dùng dữ liệu này cho các cột Đang về; chỉ mở lại file khi cần xác minh thêm theo mục 3.2 (phiên bản, packing list, chứng từ nhập kho) hoặc khi có "note"/"error".
{json.dumps(pi, ensure_ascii=False, indent=1)}
</du_lieu_lo_nhap_khau>
"""


def _calc_block(job: dict) -> str:
    from backend.services.inventory_calc import compute
    calc = compute(job.get("request", ""), job.get("crm_lookup"))
    job["inventory_calc"] = calc
    if not calc:
        return ""
    return f"""
<bang_tinh_san>
Backend đã tính từ số "SL có thể đặt" trong <du_lieu_amis_crm> theo đúng mục 2.3 và công thức mục 4 của skill (Thiếu = MAX(0, SL ĐẶT − HCM − HN); Giao ngay = Tổng SL ĐẶT − Tổng Thiếu; phân bổ: lấy kho ưu tiên tối đa bằng số cần và số có thể đặt, bù phần còn thiếu từ kho còn lại). "ma" là mã CRM duy nhất khớp mẫu và size của dòng. Dùng nguyên các số này cho cột Tên SP, SL ĐẶT, HCM, HN, Thiếu, dòng Tổng, số giao ngay và phương án lấy hàng; chỉ tính lại dòng nào có mã không đúng mẫu, màu, phiên bản hoặc size khách cần theo mục 1.
{json.dumps(calc, ensure_ascii=False, indent=1)}
</bang_tinh_san>
"""


def _inventory_rules(crm_profile_dir: str) -> str:
    """Chỉ là hướng dẫn dùng dữ liệu backend đã tra sẵn để làm nhanh các bước của skill; quy trình vẫn theo <quy_trinh>."""
    py = sys.executable
    crm = f'{py} "{ROOT_DIR}/backend/scripts/crm_lookup.py"'
    return f"""
Dữ liệu backend đã tra sẵn theo đúng các bước của skill (dùng trước, chỉ tra lại khi thiếu):
- Mục 1–2 (SKU, tồn kho): <du_lieu_amis_crm>. Backend đã áp dụng bảng tên đã chốt ở mục 1, đọc HCM – Kho HCM và HN – Kho HN (kiểm tra tên kho, đợi kết quả sau mỗi lần đổi kho), rà Tất cả kho và mở từng kho liên quan khi Tất cả kho nhiều hơn ("other_warehouses", "unlocated"). Kho trong "warehouse_errors" là chưa tra được. Tra thêm: `{crm} inventory --profile "{crm_profile_dir}" --query "<MÃ>" --warehouse "HCM HN" --locate-others`.
- Mục 3.1 (AMIS Quy trình – LASA BP Nhập khẩu): khối "process" trong <du_lieu_amis_crm> là kết quả tìm theo số lô. Backend chỉ tìm theo số lô; tìm thêm theo tiêu đề và cách gọi nội bộ theo mục 3.1 khi cần, rồi mở chi tiết theo mục 3.2. Riêng khi "view_empty" là true và mọi lượt tìm đều không thấy (tài khoản không thấy lượt chạy nào), xử lý theo mục 4: thiếu quyền truy cập, báo phần chưa xác minh và giữ các số đã kiểm tra. Tìm thêm: `{crm} process --profile "{crm_profile_dir}" --query "<SỐ LÔ HOẶC TIÊU ĐỀ>"`.
- Mục 3.2 (chứng từ lô): <du_lieu_lo_nhap_khau> là PI đã đọc từ thư mục lô trên ổ Dữ liệu chung. Lô chưa có: `{py} "{PI_SCRIPT}" --brand <HÃNG> --lot <SỐ LÔ>`; nếu cần packing list, tờ khai hay chứng từ khác thì mở file trong "files" của lô.
- Môi trường: không cài thêm thư viện. Nội dung SKILL.md đã nằm nguyên văn trong <quy_trinh>, không mở lại file skill. PI trong <du_lieu_lo_nhap_khau> đã được mở và đọc toàn bộ (mọi nhóm mẫu, màu, size trên PI).
- Khi dữ liệu ở trên đã đủ cho từng bước thì trả kết quả ngay, không gọi thêm công cụ; chỉ tra hoặc mở file cho phần còn thiếu. Không đọc mã nguồn của pi_lookup.py, crm_lookup.py hay tài liệu plugin (pdf, spreadsheets): dữ liệu của chúng đã có ở trên.
- "message" chứa toàn bộ kết quả theo mục 4. Đặt "lines" = [] và totals đều null vì bảng đã nằm trong "message".
"""


async def _run_crm_prelookup(job: dict, text: str) -> Optional[dict]:
    from backend.services.crm_session_service import get_crm_status

    owner_id = int(job.get("owner_id") or 0)
    if owner_id > 0:
        from backend.services.crm_session_service import ensure_crm_session
        await asyncio.to_thread(ensure_crm_session, owner_id)
        live_status = get_crm_status({"id": owner_id})
        job["crm_connected"] = bool(live_status.get("connected"))
        if live_status.get("profile_dir"):
            job["crm_profile_dir"] = live_status["profile_dir"]

    if not (job.get("crm_connected") and job.get("crm_profile_dir")):
        return None
    if job.get("skill_id") == DEBT:
        return None  # Codex tự tra AMIS theo đúng các bước của skill công nợ
    c_qs, p_qs = _extract_crm_queries(text, job.get("handover") or {})
    # Nếu là lượt trả lời xác nhận đã kết nối lại CRM nhưng không nhắc lại tên KH/SP -> lấy lại từ yêu cầu gốc
    if not (c_qs or p_qs) and text != job.get("request", ""):
        if re.search(r"(?:crm|kết\s*nối|tra\s*lại|tra\s*tiếp|đăng\s*nhập)", text, flags=re.IGNORECASE):
            c_qs, p_qs = _extract_crm_queries(job.get("request", ""), job.get("handover") or {})
    inv = job.get("skill_id") == INVENTORY
    lot_q = _extract_lot_query(text) if inv else None
    if inv:
        _, p_qs = _extract_crm_queries(text, job.get("handover") or {}, prod_limit=12)
        p_qs = _apply_aliases(text, p_qs)  # Mục 1: áp dụng bảng tên đã chốt của skill
    if not (c_qs or p_qs or lot_q):
        return None
    job["progress"] = [
        f"🌐 Đang tra cứu ngầm AMIS CRM ({job.get('owner_crm_account') or job.get('owner_username')}): KH={c_qs or ['—']}, SP={p_qs or ['—']}..."
    ]
    job["updated_at"] = time.time()
    # Skill tồn kho: mục 2 đọc HCM, HN (rà Tất cả kho, mở kho liên quan khi có chênh lệch);
    # mục 3.1 tìm lượt chạy theo số lô trong AMIS Quy trình – cùng một phiên trình duyệt.
    crm_res = await asyncio.to_thread(
        _locked_batch_lookup, owner_id, job["crm_profile_dir"], c_qs, p_qs, "HCM HN" if inv else None, inv,
        (lot_q or {}).get("lots"), inv,
    )
    job["crm_lookup"] = crm_res
    if crm_res.get("ok"):
        n_c = sum(len(x.get("rows") or []) for x in (crm_res.get("customers") or []))
        n_p = sum(len(x.get("rows") or []) for x in (crm_res.get("products") or []))
        n_i = len(crm_res.get("inventory") or [])
        job["progress"] = job["progress"] + [
            f"✅ AMIS CRM trả về {n_c} dòng khách hàng, {n_p} dòng sản phẩm và {n_i} nhóm tồn kho."
        ]
    else:
        if crm_res.get("need_login"):
            job["crm_connected"] = False
        job["progress"] = job["progress"] + [
            f"⚠️ Tra AMIS CRM: {crm_res.get('error', 'không thành công')}"
        ]
    job["updated_at"] = time.time()
    return crm_res


async def _run_job(
    job: dict,
    prompt: Optional[str],
    reply_text: Optional[str] = None,
    reply_attachments: Optional[list[str]] = None,
) -> None:
    async with _run_lock:
        if job.get("_cancel"):
            job["status"] = "cancelled"
            _finish(job)
            return
        job["status"] = "running"
        now = time.time()
        if job.get("wait_started_at"):
            job["waiting_seconds"] = round(
                float(job.get("waiting_seconds") or 0.0) + max(0.0, now - float(job["wait_started_at"])),
                2,
            )
            job["wait_started_at"] = None
        job["finished_at"] = None
        job["started_at"] = now
        job["updated_at"] = now
        _save_jobs()
        try:
            job.pop("_quote_payload", None)
            codex_only = _codex_only(job)
            if prompt is None and codex_only:
                # Không tra trước: Codex tự đọc yêu cầu, tự tra AMIS bằng phiên của nhân sự như trên ChatGPT
                job["progress"] = (job.get("progress") or []) + ["Kiểm tra phiên AMIS CRM"]
                await asyncio.to_thread(_refresh_crm_status, job)
                prompt = (_sale_text(reply_text, reply_attachments) if reply_text is not None
                          else _sale_text(job["request"], job.get("attachments")))
            # Tự động tra trước AMIS CRM chạy ngầm ở CẢ lượt đầu lẫn các lượt trả lời bổ sung
            if prompt is None:
                if reply_text is not None:
                    crm_res, pi_res = await asyncio.gather(_run_crm_prelookup(job, reply_text), _run_pi_prelookup(job, reply_text))
                    prompt = _reply_prompt(reply_text, attachments=reply_attachments, crm_data=crm_res)
                    if pi_res:
                        prompt += _pi_data_block(pi_res)
                else:
                    await asyncio.gather(
                        _run_crm_prelookup(job, job.get("request", "")),
                        _run_pi_prelookup(job, job.get("request", "")),
                    )
                    prompt = _first_prompt(job)

            locked = job.get("skill_id") == DEBT or codex_only
            result = await asyncio.to_thread(_run_codex_profile_locked if locked else _run_codex_blocking, job, prompt)
            if _is_quote(job):
                await _codex_quote_result(job, result)
                return
            job["result"] = result
            job["error"] = None
            job["status"] = result.get("status") if result.get("status") in (
                "need_info", "done", "cancelled", "error"
            ) else "done"
        except Exception as e:  # noqa: BLE001 — báo mọi lỗi về app
            job["status"] = "error"
            job["error"] = str(e)
        _finish(job)


def _refresh_crm_status(job: dict) -> None:
    from backend.services.crm_session_service import ensure_crm_session, get_crm_status

    owner_id = int(job.get("owner_id") or 0)
    if owner_id > 0:
        ensure_crm_session(owner_id)
        live = get_crm_status({"id": owner_id})
        job["crm_connected"] = bool(live.get("connected"))
        if live.get("profile_dir"):
            job["crm_profile_dir"] = live["profile_dir"]


def _export_payload(raw, skill_id: Optional[str] = None) -> dict:
    """Đọc và kiểm tra dữ liệu xuất file Codex gửi; sai hoặc thiếu thì báo ValueError."""
    from backend.scripts.quote_validation import validate
    if not raw:
        raise ValueError("Thiếu quote_payload_json")
    try:
        payload = json.loads(raw)
        if skill_id == COMMERCIAL and payload.get("price_type") != "commercial":
            raise ValueError("Khách thương mại phải dùng giá thương mại đã duyệt (price_type commercial), không dùng giá bán lẻ")
        payload["allow_no_name"] = skill_id == RETAIL
        validate(payload)
    except (TypeError, KeyError, AttributeError, ArithmeticError) as exc:
        raise ValueError(f"quote_payload_json sai cấu trúc: {exc}") from exc
    payload.pop("approved", None)
    if skill_id == RETAIL:
        payload.pop("keep_exact_price", None)  # khách lẻ giữ cách làm tròn riêng
    payload["is_draft"] = payload.get("is_draft") is not False
    return payload


async def _codex_quote_result(job: dict, result: dict) -> None:
    """Giữ nguyên câu trả lời của Codex; chỉ xuất file khi Codex báo tới bước tạo file."""
    for attempt in range(2):
        signal, _, hint = str(result.get("suggested_reply") or "").strip().partition(" ")
        if signal not in EXPORT_SIGNALS:
            signal, hint = None, str(result.get("suggested_reply") or "")
        hint = hint.strip() or None
        raw = result.pop("quote_payload_json", None)
        result.update(files=[], quote_number=None, suggested_reply=hint)
        status = result.get("status") if result.get("status") in ("need_info", "done", "cancelled", "error") else "done"
        if signal not in EXPORT_SIGNALS or status != "done":
            break
        try:
            payload = _export_payload(raw, job.get("skill_id"))
        except ValueError as exc:
            if attempt or job.get("_cancel"):
                job["result"] = result
                raise ValueError(f"Chưa xuất được file: {exc}") from exc
            # Dữ liệu xuất thiếu/sai: nhờ Codex gửi lại đúng một lần
            result = await asyncio.to_thread(
                _run_codex_profile_locked, job,
                f"App chưa xuất được file vì: {exc}. Gửi lại quote_payload_json đầy đủ theo bảng mới nhất và giữ tín hiệu "
                "xuất file. Không tự điền số chưa có căn cứ; thiếu dữ liệu bắt buộc thì trả need_info và hỏi người dùng.\n"
                + EXPORT_RULE)
            continue
        payload["export_pdf"] = EXPORT_SIGNALS[signal]
        await _export_quote(job, payload, result)
        return
    job["result"] = result
    job["error"] = None
    job["status"] = status
    _finish(job)


async def _export_quote(job: dict, payload: dict, result: dict) -> None:
    """App xuất file từ dữ liệu Codex gửi, giữ nguyên câu trả lời của Codex."""
    from backend.scripts.render_quote_excel import render_quote
    try:
        output = await asyncio.to_thread(render_quote, dict(payload, approved=True), lambda: job.get("_cancel"))
        if job.get("_cancel") and not output["ok"]:
            job["status"] = "cancelled"
            _finish(job)
            return
        if not output["ok"]:
            raise ValueError(output["error"])
        done_msg = f"Đã lưu và kiểm tra báo giá số {output['quote_number']}. Excel chỉ dùng nội bộ."
        text = str(result.get("message") or "").strip()
        job["result"] = dict(result, message=f"{text}\n\n{done_msg}" if text else done_msg,
                             files=output["files"], quote_number=output["quote_number"])
        job["status"], job["error"] = "done", None
    except Exception as e:  # noqa: BLE001
        job["result"] = result
        job["status"], job["error"] = "error", str(e)
    _finish(job)


def _finish(job: dict) -> None:
    job.pop("_cancel", None)
    now = time.time()
    job["updated_at"] = now
    turn_start = float(job.get("started_at") or now)
    turn_elapsed = max(0.0, now - turn_start)
    job["active_seconds"] = round(float(job.get("active_seconds") or 0.0) + turn_elapsed, 2)
    if job["status"] == "need_info":
        job["wait_started_at"] = now
        job["finished_at"] = None
    else:
        job["wait_started_at"] = None
        job["finished_at"] = now
    job["turns"].append(
        {
            "status": job["status"],
            "result": job.get("result"),
            "error": job.get("error"),
            "duration_seconds": round(turn_elapsed, 2),
            "at": now,
        }
    )
    _save_jobs()


def _start(
    job: dict,
    prompt: Optional[str],
    reply_text: Optional[str] = None,
    reply_attachments: Optional[list[str]] = None,
) -> None:
    job["status"] = "queued"
    job["progress"] = []
    job["updated_at"] = time.time()
    _save_jobs()
    asyncio.get_running_loop().create_task(
        _run_job(job, prompt, reply_text=reply_text, reply_attachments=reply_attachments)
    )


async def create_job(
    request: str,
    handover: dict,
    owner: Optional[dict] = None,
    attachments: Optional[list[str]] = None,
    skill_id: Optional[str] = None,
) -> dict:
    BHLD_WORKDIR.mkdir(parents=True, exist_ok=True)
    now = time.time()
    clean_handover = dict(handover or {})
    crm_info = get_crm_status(owner) if owner else {}

    if owner and not (clean_handover.get("quoter") or "").strip():
        phone = (owner.get("phone") or "").strip()
        email = (owner.get("email") or "").strip()
        extra = " • ".join(x for x in (phone, email) if x)
        clean_handover["quoter"] = f"{owner.get('full_name', '')} ({extra})" if extra else owner.get("full_name", "")

    job = {
        "id": uuid.uuid4().hex[:12],
        "skill_id": (skill_id or "").strip() or DEFAULT_SKILL_ID,
        "owner_id": owner.get("id") if owner else None,
        "owner_name": owner.get("full_name", "") if owner else "",
        "owner_username": owner.get("username", "") if owner else "",
        "owner_department": owner.get("department", "") if owner else "",
        "owner_crm_account": crm_info.get("crm_account", ""),
        "crm_connected": bool(crm_info.get("connected")),
        "crm_profile_dir": crm_info.get("profile_dir", ""),
        "request": request,
        "handover": clean_handover,
        "attachments": list(attachments or []),
        "thread_id": None,
        "status": "queued",
        "result": None,
        "error": None,
        "progress": [],
        "turns": [],
        "created_at": now,
        "updated_at": now,
        "active_seconds": 0.0,
        "waiting_seconds": 0.0,
        "wait_started_at": None,
        "finished_at": None,
    }
    _jobs[job["id"]] = job
    _add_input(job, request, attachments)
    _start(job, None)
    return job


async def reply_job(job: dict, text: str, attachments: Optional[list[str]] = None) -> dict:
    if job["status"] in ACTIVE_STATUSES:
        raise ValueError("Báo giá đang chạy, chờ xong rồi trả lời.")
    if text.strip().lower().strip(".! ") in CANCEL_WORDS:
        job.pop("_quote_payload", None)
        job["status"] = "cancelled"
        _add_input(job, text)
        _finish(job)
        return job
    _add_input(job, text, attachments)
    if attachments:
        job["attachments"] = list(dict.fromkeys([*(job.get("attachments") or []), *attachments]))
    if not job.get("thread_id"):
        # Lượt đầu lỗi trước khi Codex mở phiên: chạy lại từ đầu, kèm câu trả lời
        job["request"] = f"{job['request']}\n\nBổ sung: {text}"
        _start(job, None)
    else:
        _start(job, None, reply_text=text, reply_attachments=attachments)
    return job


def cancel_job(job: dict) -> dict:
    if job["status"] not in ACTIVE_STATUSES:
        return job
    job["_cancel"] = True
    proc = _procs.get(job["id"])
    if proc and proc.poll() is None:
        proc.kill()
    return job


# ── Tải file kết quả ────────────────────────────────────────────────────────
ALLOWED_SUFFIXES = {".xlsx", ".xlsm", ".xls", ".pdf", ".docx", ".doc"}


def resolve_download(path_str: str) -> Optional[Path]:
    """Chỉ cho tải file Excel/PDF nằm trong các thư mục đã cấu hình."""
    try:
        target = Path(path_str).resolve(strict=True)
    except (OSError, RuntimeError):
        return None
    if target.suffix.lower() not in ALLOWED_SUFFIXES or not target.is_file():
        return None
    for root in BHLD_FILE_ROOTS:
        try:
            if target.is_relative_to(Path(root).resolve()):
                return target
        except (OSError, RuntimeError):
            continue
    return None
