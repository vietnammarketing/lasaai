#!/usr/bin/env python3
"""Tra số lượng theo size trong hồ sơ lô nhập khẩu (PI) trên ổ Dữ liệu chung.

Dùng:
  python3 pi_lookup.py --brand JOGGER --lot 156 158 159 [--model BESTRUN] [--color BLK] [--year 2026]

Tìm thư mục <06. GIAY TO NHAP KHAU>/<hãng>/<HÃNG năm>/<số lô>/, đọc PI*.pdf bằng PDFKit
(Quartz, có sẵn trên macOS) và trả JSON: số PO, ngày, nơi giao ghi trên PI, các nhóm hàng
(tên mẫu, màu, số lượng từng size) và danh sách chứng từ khác trong thư mục lô.
Hiện đọc được mẫu PI của Cortina (Safety Jogger). PDF khác mẫu trả groups rỗng kèm ghi chú.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

def _env_root() -> str:
    """LASA_DATA_ROOT từ môi trường, không có thì đọc AI/.env (Codex gọi script không kèm biến này)."""
    if os.environ.get("LASA_DATA_ROOT"):
        return os.environ["LASA_DATA_ROOT"]
    env_file = Path(__file__).resolve().parents[2] / ".env"
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("LASA_DATA_ROOT="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return str(Path(__file__).resolve().parents[2] / "DATA_AI")


DATA_ROOT = Path(_env_root())
IMPORT_DIR_NAME = "06. GIAY TO NHAP KHAU"

ROW_RE = re.compile(r"^1(\d\d)\s+([\d.]+)$")  # "139 888" -> size 39, 888 đôi
PREPACK_RE = re.compile(r"^S(\d{2})\d{2}[A-Z]{3}$")  # S3901QWH
LABEL_RE = re.compile(r"^[A-Z][A-Z0-9 +\-/]{2,30}$")
NOT_LABEL = {
    "VIETNAM", "LASA SAFETY.,JSC", "PRO FORMA INVOICE", "THANH SEN WARD", "HA TINH PROVINCE",
    "BLACK", "NAVY", "BLUE", "GREY", "LIGHT GREY", "WHITE", "RED", "GREEN", "YELLOW", "ORANGE", "BROWN",
    "LE THU",
}


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s).casefold()


def _child(parent: Path, pred) -> list[Path]:
    try:
        return sorted((p for p in parent.iterdir() if pred(_nfc(p.name))), key=lambda p: p.name)
    except OSError:
        return []


def find_lot_dirs(brand: str, lot: str, year: str | None) -> list[Path]:
    roots = _child(DATA_ROOT, lambda n: n.startswith(_nfc(IMPORT_DIR_NAME)[:20]))
    out: list[Path] = []
    b = _nfc(brand)
    for root in roots:
        for bdir in _child(root, lambda n: b in n):
            years = _child(bdir, lambda n: (year in n) if year else re.search(r"20\d\d", n) is not None)
            for ydir in sorted(years, key=lambda p: p.name, reverse=True):
                out += _child(ydir, lambda n: n == _nfc(lot) or re.match(rf"0*{re.escape(lot)}\b", n) is not None)
    return out


def _lines(page):
    """Các dòng chữ kèm vị trí. Tự nhận trang xoay: trục dòng là trục mà các ô cùng hàng chung toạ độ."""
    sel = page.selectionForRect_(page.boundsForBox_(0))
    items = []
    for ln in sel.selectionsByLine() or []:
        t = str(ln.string() or "").strip()
        if t:
            b = ln.boundsForPage_(page)
            items.append((t, b.origin.x, b.origin.y, b.size.width, b.size.height))
    return items


def parse_pi(pdf: Path) -> dict:
    import Quartz  # PDFKit qua PyObjC (Python Homebrew trên máy này đã có)

    doc = Quartz.PDFDocument.alloc().initWithURL_(Quartz.NSURL.fileURLWithPath_(str(pdf)))
    if doc is None:
        return {"file": str(pdf), "error": "Không mở được PDF"}
    text0 = str(doc.pageAtIndex_(0).string() or "")
    po = re.search(r"^(PO\s*\d+[^\n]*)$", text0, re.M)
    date = re.search(r"^(\d{2}/\d{2}/\d{2})$", text0, re.M)
    po_text = po.group(1).strip() if po else ""
    up = po_text.upper()
    dest = "HCM" if "HCM" in up else ("HN" if re.search(r"\bHN\b|HA NOI|HÀ NỘI", up) else None)

    groups: list[dict] = []
    for pi in range(doc.pageCount()):
        items = _lines(doc.pageAtIndex_(pi))
        rows = [i for i in items if ROW_RE.match(i[0])]
        if not rows:
            continue
        # Trục hàng: nếu các dòng size có x khác nhau còn chung y (trang xoay) -> dùng x.
        xs = {round(r[1]) for r in rows}
        rotated = len(xs) > len({round(r[2]) for r in rows})
        pos = (lambda i: i[1]) if rotated else (lambda i: -i[2])
        font = (lambda i: i[3]) if rotated else (lambda i: i[4])
        row_font = sorted(font(r) for r in rows)[len(rows) // 2]
        tol = row_font * 0.6

        def same_row(i, r):
            return abs(pos(i) - pos(r)) < tol

        page_rows = []
        for r in sorted(rows, key=pos):
            size, qty = ROW_RE.match(r[0]).groups()
            cells = [i[0] for i in items if same_row(i, r) and i is not r]
            color = next((c for c in cells if re.fullmatch(r"[A-Z]{3}(/[A-Z]{3})*", c)), None)
            prepack = next((c for c in cells if PREPACK_RE.match(c)), None)
            page_rows.append({"p": pos(r), "size": int(size), "qty": int(qty.replace(".", "")), "color": color, "prepack": prepack})

        labels = [
            (pos(i), i[0]) for i in items
            if font(i) < row_font * 0.85 and LABEL_RE.match(i[0]) and i[0].upper() not in NOT_LABEL
            and not re.fullmatch(r"[A-Z]{3}(/[A-Z]{3})*", i[0])
        ]

        # Cắt nhóm: đổi màu, hoặc size không tăng (bắt đầu một mẫu mới).
        pg_groups: list[dict] = []
        for r in page_rows:
            g = pg_groups[-1] if pg_groups else None
            if g is None or r["color"] != g["color"] or r["size"] < g["rows"][-1]["size"]:
                g = {"color": r["color"], "rows": [], "start": r["p"], "end": r["p"], "page": pi + 1, "labels": []}
                pg_groups.append(g)
            g["rows"].append({"size": r["size"], "qty": r["qty"]})
            g["end"] = r["p"]
        # Gán tên mẫu: nằm trong khoảng hàng của nhóm; còn lại gán cho nhóm gần nhất chưa có tên.
        rest = []
        for lp, lt in labels:
            g = next((g for g in pg_groups if g["start"] - tol <= lp <= g["end"] + tol), None)
            (g["labels"].append(lt) if g else rest.append((lp, lt)))
        for lp, lt in rest:
            cands = [g for g in pg_groups if not g["labels"]] or pg_groups
            min(cands, key=lambda g: min(abs(lp - g["start"]), abs(lp - g["end"])))["labels"].append(lt)
        # Nhóm đầu trang không tên, cùng màu với nhóm cuối trang trước và size tăng tiếp -> nối vào.
        if pg_groups and groups and not pg_groups[0]["labels"]:
            prev, first = groups[-1], pg_groups[0]
            if prev["color"] == first["color"] and first["rows"][0]["size"] > prev["rows"][-1]["size"]:
                prev["rows"] += first["rows"]
                pg_groups = pg_groups[1:]
        groups += pg_groups

    out_groups = []
    for g in groups:
        by_size: dict[int, int] = {}
        for r in g["rows"]:
            by_size[r["size"]] = by_size.get(r["size"], 0) + r["qty"]
        out_groups.append({
            "model": " / ".join(g["labels"]) or None,
            "color": g["color"],
            "page": g["page"],
            "by_size": {str(k): v for k, v in sorted(by_size.items())},
            "total": sum(by_size.values()),
        })
    res = {"file": str(pdf), "pi": re.sub(r"\D", "", pdf.stem.split("_")[0]) or pdf.stem, "po": po_text,
           "po_date": date.group(1) if date else None, "destination_on_pi": dest, "groups": out_groups}
    if not out_groups:
        res["note"] = "Chưa đọc được bảng size theo mẫu PI Cortina; mở file để đọc trực tiếp."
    return res


def lookup(brand: str, lots: list[str], model: str | None, color: str | None, year: str | None) -> dict:
    result = {"ok": True, "brand": brand, "lots": []}
    for lot in lots:
        dirs = find_lot_dirs(brand, lot, year)
        if not dirs:
            result["lots"].append({"lot": lot, "found": False, "note": "Không thấy thư mục lô trên ổ Dữ liệu chung"})
            continue
        d = dirs[0]
        files = sorted(p.name for p in d.iterdir() if p.is_file() and not p.name.startswith((".", "~$")) and p.name != "Thumbs.db")
        pis = [d / f for f in files if f.upper().startswith("PI") and f.lower().endswith(".pdf")]
        parsed = []
        for pdf in pis:
            try:
                info = parse_pi(pdf)
            except Exception as exc:  # PDF hỏng hoặc thiếu PyObjC
                info = {"file": str(pdf), "error": str(exc)}
            if model or color:
                m, c = (model or "").upper(), (color or "").upper()
                info["groups"] = [g for g in info.get("groups", [])
                                  if (not m or m in (g["model"] or "").upper()) and (not c or c in (g["color"] or ""))]
                if not info["groups"]:
                    info["note"] = f"PI không có nhóm khớp mẫu={model or '*'} màu={color or '*'}"
            parsed.append(info)
        result["lots"].append({
            "lot": lot, "found": True, "folder": str(d), "files": files,
            "has_customs_docs": any(re.search(r"CNHQ|TOKHAI|TỜ KHAI|TO KHAI", unicodedata.normalize("NFC", f).upper()) for f in files),
            "pi": parsed,
        })
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description="Tra số lượng theo size trong PI của lô nhập khẩu")
    ap.add_argument("--brand", required=True, help="Tên thư mục hãng, vd JOGGER")
    ap.add_argument("--lot", nargs="+", required=True, help="Số lô, vd 156 158 159")
    ap.add_argument("--model", help="Lọc theo tên mẫu in trên PI, vd BESTRUN")
    ap.add_argument("--color", help="Lọc theo mã màu trên PI, vd BLK")
    ap.add_argument("--year", help="Năm, vd 2026 (mặc định: tìm năm mới nhất có lô)")
    a = ap.parse_args()
    print(json.dumps(lookup(a.brand, a.lot, a.model, a.color, a.year), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.exit(main())
