"""LASAAI Backend — Natural Language Parser (Codex CLI -> Regex)"""

import asyncio
import json
import os
import re
import uuid

from backend.config import AI_PROVIDER, CODEX_BIN, CODEX_SCHEMA_FILE, DATA_DIR

AI_SYSTEM_PROMPT = """Bạn là trợ lý phân tích yêu cầu báo giá của hệ thống LASAAI.

Nhiệm vụ: Phân tích tin nhắn của nhân viên kinh doanh và trích xuất JSON theo đúng cấu trúc.

Quy tắc BẮT BUỘC:
- search_query: CHỈ điền tên quốc gia/khu vực bằng tiếng Việt đầy đủ, viết thường (TUYỆT ĐỐI KHÔNG kèm chữ "esim", số ngày hay dung lượng). Ví dụ: "nhật bản", "hàn quốc", "thái lan", "châu âu", "singapore", "trung quốc", "đài loan", "mỹ", "úc".
  Nếu viết tắt hoặc tiếng Anh, đổi sang tiếng Việt: japan/nhật→"nhật bản", korea/hàn→"hàn quốc", thailand/thái→"thái lan", USA→"mỹ".
- days: Số ngày sử dụng (integer). Trích xuất từ "5 ngày", "1ngày", "gói 7 ngày", v.v. null nếu không có.
- data_gb: Dung lượng data dạng chuỗi số ("10", "2", "3") hoặc "unlimited" nếu không giới hạn. null nếu không có.
- customer: Tên khách hàng, giữ nguyên chữ hoa/thường gốc. Chỉ bỏ từ xưng hô (anh/chị/em/bạn) khi đứng trước tên riêng khác (vd: "anh Lê Văn Ngọc" → "Lê Văn Ngọc"); nếu tên chỉ có 1 từ như "Em", "K" thì giữ nguyên. Mặc định "Khách hàng".
- quantity: Số lượng cần mua, mặc định 1.
- action: "quote_and_send" nếu có yêu cầu gửi Zalo, "quote" nếu chỉ tạo báo giá, "chat" nếu chỉ hỏi chuyện chung.
- zalo_contact: Tên liên hệ/nhóm Zalo cần gửi, giữ NGUYÊN VĂN như người dùng gõ, KỂ CẢ từ xưng hô (vd: "gửi cho anh Kiên qua zalo" → "anh Kiên", "gửi cho Em ở zalo" → "Em"). Tên này được so khớp chính xác với danh bạ. null nếu không gửi Zalo.
- zalo_message: CHỈ điền nếu người dùng yêu cầu rõ nội dung lời nhắn cụ thể, còn lại BẮT BUỘC để chuỗi rỗng "".
- ai_note: Ghi chú ngắn nếu có yêu cầu đặc biệt (vd: "cần hỗ trợ hotspot", "ưu tiên 5G"), để "" nếu không có."""

def normalize_parsed_request(result: dict) -> dict:
    result.setdefault("action", "quote")
    result.setdefault("search_query", "")
    result.setdefault("days", None)
    result.setdefault("data_gb", None)
    result.setdefault("customer", "Khách hàng")
    result.setdefault("quantity", 1)
    result.setdefault("ai_note", "")
    result.setdefault("zalo_contact", None)
    result.setdefault("zalo_message", "")

    sq = str(result.get("search_query") or "").strip().lower()
    sq = re.sub(r"^(?:tạo\s+)?(?:báo\s+giá\s+|bg\s+)?(?:esim\s+|sim\s+)?", "", sq)
    sq = re.sub(r"\b(?:unlimited|không giới hạn|\d+\s*ngày|\d+\s*gb)\b.*$", "", sq).strip(" ,.-")
    result["search_query"] = sq

    honorific_re = r"^(?:anh|chị|chi|em|bạn|ban|cô|co|chú|chu|bác|bac|dì|di|thầy|thay)\s+"
    if result.get("zalo_contact"):
        zc = str(result["zalo_contact"]).strip()
        result["zalo_contact"] = zc or None

    if result.get("customer") and result["customer"] != "Khách hàng":
        cust = str(result["customer"]).strip()
        cust = re.sub(honorific_re, "", cust, flags=re.IGNORECASE).strip()
        result["customer"] = cust or "Khách hàng"

    if result["zalo_contact"] and result["customer"] == "Khách hàng":
        result["customer"] = result["zalo_contact"]

    if result["zalo_contact"] and result["action"] == "quote":
        result["action"] = "quote_and_send"

    zm = str(result.get("zalo_message") or "").strip()
    if "{" in zm and "}" in zm:
        zm = ""
    result["zalo_message"] = zm

    dg = result.get("data_gb")
    if dg is not None:
        dg_str = str(dg).strip().lower()
        if "unlimited" in dg_str or "không giới hạn" in dg_str:
            result["data_gb"] = "unlimited"
        else:
            m_gb = re.search(r"(\d+)", dg_str)
            result["data_gb"] = int(m_gb.group(1)) if m_gb else None

    if result.get("days") is not None:
        try:
            result["days"] = int(result["days"])
        except (ValueError, TypeError):
            result["days"] = None

    return result


async def _parse_with_codex(message: str) -> dict:
    if not os.path.exists(CODEX_BIN):
        raise FileNotFoundError(f"Không tìm thấy codex CLI tại {CODEX_BIN}")

    out_file = DATA_DIR / f"codex_parse_{uuid.uuid4().hex[:8]}.json"
    full_prompt = f"{AI_SYSTEM_PROMPT}\n\nYêu cầu của nhân viên kinh doanh:\n{message}"

    cmd = [
        CODEX_BIN, "exec",
        "--skip-git-repo-check",
        "--ephemeral",
        "-s", "read-only",
        "-C", "/tmp",
        "-c", 'model_reasoning_effort="low"',
        "--output-schema", str(CODEX_SCHEMA_FILE),
        "-o", str(out_file),
        full_prompt,
    ]

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _, stderr = await asyncio.wait_for(proc.communicate(), timeout=35.0)

        if proc.returncode != 0 or not out_file.exists():
            err_msg = stderr.decode("utf-8", errors="ignore").strip()
            raise RuntimeError(f"Codex CLI exit {proc.returncode}: {err_msg[:200]}")

        raw = out_file.read_text(encoding="utf-8").strip()
        result = normalize_parsed_request(json.loads(raw))
        result["_engine"] = "Codex CLI"
        return result
    finally:
        if out_file.exists():
            try:
                out_file.unlink()
            except OSError:
                pass


def parse_user_request_fallback(message: str) -> dict:
    msg = message.lower()
    original_msg = message

    result = {
        "action": "quote",
        "search_query": "",
        "days": None,
        "data_gb": None,
        "customer": "Khách hàng",
        "quantity": 1,
        "ai_note": "",
        "zalo_contact": None,
        "zalo_message": "",
    }

    countries = {
        "nhật bản": "nhật bản", "nhat ban": "nhật bản", "japan": "nhật bản", "nhật": "nhật bản",
        "hàn quốc": "hàn quốc", "han quoc": "hàn quốc", "korea": "hàn quốc", "hàn": "hàn quốc",
        "thái lan": "thái lan", "thai lan": "thái lan", "thailand": "thái lan", "thái": "thái lan",
        "trung quốc": "trung quốc", "china": "trung quốc",
        "đài loan": "đài loan", "taiwan": "đài loan",
        "châu âu": "châu âu", "europe": "châu âu",
        "mỹ": "mỹ", "usa": "mỹ", "america": "mỹ",
        "singapore": "singapore",
    }

    for keyword, search in countries.items():
        if keyword in msg:
            result["search_query"] = search
            break

    if not result["search_query"]:
        m = re.search(r"(?:báo giá|esim|bg)\s+(.+?)(?:,|\n|\d+\s*ngày|$)", msg)
        if m:
            result["search_query"] = m.group(1).strip()

    m = re.search(r"(\d+)\s*ngày", msg)
    if m:
        result["days"] = int(m.group(1))

    m = re.search(r"(\d+)\s*gb", msg)
    if m:
        result["data_gb"] = int(m.group(1))

    if "unlimited" in msg or "không giới hạn" in msg:
        result["data_gb"] = "unlimited"

    m = re.search(r"(\d+)\s*(?:cái|sim|esim|gói)", msg)
    if m:
        result["quantity"] = int(m.group(1))

    m = re.search(r"(?:cho|gửi|khách)\s+(.+?)(?:\.|,|\n|$)", msg)
    if m:
        start, end = m.start(1), m.end(1)
        result["customer"] = original_msg[start:end].strip()

    zalo_contact = None
    if "zalo" in msg:
        patterns = [
            r"(?:gửi|gởi)\s+(?:cho)\s+(.+?)\s+(?:qua|ở|trên|lên)\s+zalo",
            r"(?:gửi|gởi)\s+(?:qua|ở|trên)\s+zalo\s+(?:cho\s+)?(.+?)(?:\.|,|\n|$)",
            r"(?:gửi|gởi)\s+(?:báo giá|bg|file)?\s*(?:đó|này)?\s*(?:cho)\s+(.+?)(?:\s+(?:qua|ở|trên)\s+zalo)",
            r"(?:gửi|gởi)\s+zalo\s+(?:cho\s+)?(.+?)(?:\.|,|\n|$)",
        ]
        for pat in patterns:
            m = re.search(pat, msg)
            if m:
                start, end = m.start(1), m.end(1)
                zalo_contact = original_msg[start:end].strip()
                break

    if zalo_contact:
        # Giữ nguyên xưng hô: tên phải khớp chính xác với danh bạ Zalo
        for cleanup in [r"\s*(?:qua|ở|trên|lên)\s+zalo\s*$", r"\s*zalo\s*$", r"\s*(?:ở|qua|trên)\s*$"]:
            zalo_contact = re.sub(cleanup, "", zalo_contact, flags=re.IGNORECASE).strip()
        if zalo_contact:
            result["zalo_contact"] = zalo_contact
            result["customer"] = zalo_contact
            result["action"] = "quote_and_send"

    result["_engine"] = "Regex"
    return result


async def parse_user_request(message: str) -> dict:
    if AI_PROVIDER == "codex":
        try:
            return await _parse_with_codex(message)
        except Exception as e:
            print(f"⚠️ Codex CLI error: {e} → chuyển sang Regex")

    return parse_user_request_fallback(message)
