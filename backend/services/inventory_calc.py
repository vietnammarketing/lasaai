"""Tính sẵn bảng giao ngay theo SKILL.md lasa-kiem-tra-ton-kho-va-hang-nk (mục 2.3 và công thức mục 4).

Chỉ làm phần tính toán cố định từ số CRM đã tra; mọi chỗ cần phán đoán (mã mới, quy đổi size,
ảnh khách, hồ sơ lô) vẫn do Codex làm theo skill. Nếu bất kỳ dòng nào không chắc chắn
(không tách được dòng hàng, không khớp đúng một mã, kho chưa tra được) thì trả None để Codex tự tính.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Optional

HCM = "HCM - Kho HCM"
HN = "HN - Kho HN"

# "- Jogger BESTRUN S3 – size 39 – 50 đôi" | "Jogger BESTRUN S3 size 39: 50 đôi" | "... size 39 x 50 đôi"
_LINE = re.compile(
    r"^\s*(?:[-•*+]|\d+[.)])?\s*(?P<name>.+?)\s*[–—\-,:]?\s*size\s*(?P<size>[0-9]{2,3})\s*[–—\-,:x×]*\s*(?P<qty>\d[\d.]*)\s*đôi\b",
    re.I,
)
_PRIO = re.compile(r"(?:kho\s+)?ưu\s*tiên\s*(?:kho\s*)?[:\-]?\s*(?P<wh>HCM|HN|Hà\s*Nội|Hồ\s*Chí\s*Minh|Sài\s*Gòn)", re.I)


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def _num(v: str) -> int:
    t = re.sub(r"[^\d\-]", "", (v or "").split(",")[0])
    return int(t) if t not in ("", "-") else 0


def parse_lines(request: str) -> Optional[list[dict]]:
    lines = []
    for raw in _nfc(request).splitlines():
        if re.search(r"\bsize\b", raw, re.I) and re.search(r"\bđôi\b", raw, re.I):
            m = _LINE.match(raw)
            if not m:
                return None  # có dòng hàng nhưng không tách chắc chắn được -> để Codex làm
            lines.append({"name": m["name"].strip(" –—-:"), "size": m["size"], "need": _num(m["qty"])})
    return lines or None


def parse_priority(request: str) -> Optional[str]:
    m = _PRIO.search(_nfc(request))
    if not m:
        return None
    w = m["wh"].upper()
    return "HN" if w.startswith(("HN", "HÀ")) else "HCM"


def _tokens(name: str) -> list[str]:
    toks = re.findall(r"[A-Za-z0-9]+", _nfc(name).upper())
    return [t for t in toks if t not in {"JOGGER", "SAFETY", "GIAY", "GIÀY"} and len(t) >= 2]


def _match_code(line: dict, rows_by_code: dict[str, list[str]]) -> Optional[str]:
    toks = _tokens(line["name"])
    hits = []
    for code, row in rows_by_code.items():
        if not re.search(rf"(?:^|[_\-]){line['size']}$", code):
            continue
        hay = (code + " " + " ".join(row[1:2])).upper()
        if all(t in hay for t in toks):
            hits.append(code)
    return hits[0] if len(hits) == 1 else None


def compute(request: str, crm_lookup: Optional[dict]) -> Optional[dict]:
    if not crm_lookup or not crm_lookup.get("ok"):
        return None
    lines = parse_lines(request)
    if not lines:
        return None
    # Gom số "SL có thể đặt" (cột cuối) theo mã của từng kho từ mọi nhóm đã tra
    wh_rows: dict[str, dict[str, list[str]]] = {HCM: {}, HN: {}}
    names: dict[str, list[str]] = {}
    for inv in crm_lookup.get("inventory") or []:
        if set(inv.get("warehouse_errors") or []) & {HCM, HN}:
            return None  # kho chưa tra được: không tự tính
        for wh in (HCM, HN, "Tất cả kho"):
            for r in (inv.get("by_warehouse") or {}).get(wh) or []:
                if r:
                    names.setdefault(r[0], r)
                    if wh in wh_rows:
                        wh_rows[wh][r[0]] = r
    if not names:
        return None
    prio = parse_priority(request)
    rows, alloc = [], []
    for ln in lines:
        code = _match_code(ln, names)
        if not code:
            return None  # không khớp đúng một mã: mục 1 cần phán đoán -> để Codex làm
        if code not in wh_rows[HCM] or code not in wh_rows[HN]:
            return None  # không thấy mã trong bảng của kho: chưa chắc là 0 -> để Codex tra theo skill
        hcm = _num(wh_rows[HCM][code][-1])
        hn = _num(wh_rows[HN][code][-1])
        short = max(0, ln["need"] - hcm - hn)  # Thiếu = MAX(0, SL ĐẶT − HCM − HN)
        rows.append({"ten_sp": f"{ln['name']} size {ln['size']}", "ma": code, "sl_dat": ln["need"],
                     "hcm": hcm, "hn": hn, "thieu": short})
        if prio:  # mục 2.3: lấy kho ưu tiên tối đa, bù phần còn thiếu từ kho còn lại
            p_av, o_av = (hn, hcm) if prio == "HN" else (hcm, hn)
            take_p = min(ln["need"], max(p_av, 0))
            take_o = min(ln["need"] - take_p, max(o_av, 0))
            alloc.append({"ten_sp": rows[-1]["ten_sp"], "lay_kho_uu_tien": take_p, "lay_kho_con_lai": take_o})
    tot = {k: sum(r[k] for r in rows) for k in ("sl_dat", "hcm", "hn", "thieu")}
    return {
        "kho_uu_tien": prio,
        "dong": rows,
        "tong": tot,
        "giao_ngay": tot["sl_dat"] - tot["thieu"],  # Giao ngay = Tổng SL ĐẶT − Tổng Thiếu
        "phan_bo": alloc or None,
        "kho_uu_tien_du_don": bool(prio) and all(a["lay_kho_con_lai"] == 0 and a["lay_kho_uu_tien"] == r["sl_dat"]
                                               for a, r in zip(alloc, rows)),
    }
