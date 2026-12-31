#!/usr/bin/env python3
"""LASAAI — Lên đơn bán Mẫu tiêu chuẩn trên AMIS CRM bằng phiên riêng của nhân sự (chạy ngầm).

  preview  Điền thử toàn bộ form rồi đọc lại; mọi lệnh ghi lên AMIS bị chặn, không tạo đơn.
  save     Lưu đúng bản đã điền thử mà sale đã xem ở lượt trước, mở lại kiểm tra, xuất PDF.
  orders   Xem đơn gần đây của một khách (đối chiếu trùng, hoặc khi kết quả lưu chưa rõ).
  pdf      Xuất lại phiếu của đơn đã lưu.

`save` tự từ chối khi: bản điền thử vừa tạo trong chính lượt chat này (sale chưa xem), đã lưu rồi,
form điền lại khác bản đã duyệt, hoặc khách có đơn trùng mới chưa báo cho sale.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

# KHÓA THAO TÁC THẬT cho mọi skill (user đang test thủ công). Chỉ đổi thành False khi user yêu cầu mở.
# Cố ý không đọc từ biến môi trường, để Codex không tự mở được bằng tham số lệnh.
LIVE_LOCKED = True
LOCK_MESSAGE = ("App đang khóa thao tác thật: không điền form, không lưu đơn, không tạo vận đơn, không ghi bảng, không in phiếu. "
                "Chỉ soạn thông tin để sale tự nhập, không tìm cách khác để thao tác")

BASE = "https://amisapp.misa.vn/crm/sale-order"
LAYOUT_ID = "37"  # Mẫu tiêu chuẩn
LAYOUT_NAME = "Mẫu tiêu chuẩn"
VN = timezone(timedelta(hours=7))
WAREHOUSES = {
    "HCM": ("LASA HỒ CHÍ MINH", "HCM - Kho HCM"),
    "HN": ("LASA HÀ NỘI", "HN - Kho HN"),
    "KA": ("LASA KỲ ANH", "KA - Kho Kỳ Anh"),
}
KHO_GIAO = "Kho chủ động SẮP XẾP GIAO HÀNG"
KHACH_LAY = "Khách TỰ SẮP XẾP lấy hàng"
DELIVERY_METHODS = [KHO_GIAO, KHACH_LAY, "Giao qua CHÀNH XE", "Giao qua dịch vụ THỨ 3 (GHN-VTP-AHA...)"]
DELIVERY_THRESHOLD = 4_000_000
TEMPLATES = {False: "PGH KO CÓ ĐƠN GIÁ", True: "PGH CÓ ĐƠN GIÁ"}
TEXT_FIELDS = {"receiver": "ShippingContactIDText", "phone": "Phone", "address": "ShippingAddress",
               "note_sale": "CustomField1", "note_accounting": "CustomField3"}
SAVE_URL = re.compile(r"/api/business/SaleOrder/?$", re.I)  # AMIS lưu đơn bằng POST vào đúng địa chỉ này
WRITE_PATH = re.compile(r"(save|insert|update|delete|create|submit|send|import)", re.I)


class OrderError(Exception):
    def __init__(self, message: str, **extra):
        super().__init__(message)
        self.extra = extra


def check_lock(cmd: str) -> None:
    """Đang khóa thì chỉ còn lệnh đọc danh sách đơn."""
    if LIVE_LOCKED and cmd != "orders":
        raise OrderError(LOCK_MESSAGE, locked=True)


def is_write(method: str, url: str) -> bool:
    """Lệnh có thể ghi dữ liệu lên AMIS (tạo, sửa, xóa); tra cứu bằng POST thì không tính."""
    path = url.split("?")[0]
    if method == "GET" or "misa.vn" not in path or re.search(r"/(grid|paging)$", path, re.I):
        return False
    return (method in ("PUT", "PATCH", "DELETE") or bool(re.search(r"/api/business/\w+(/\d+)?/?$", path))
            or "/delivery/bill" in path.lower()  # tạo vận đơn
            or bool(WRITE_PATH.search("/".join(path.rsplit("/", 2)[-2:]))))


# ── Phần tính toán, không cần trình duyệt ───────────────────────────────────
def norm(text) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(text or ""))).strip().casefold()


def money(text) -> float:
    """'1.780.650,5' -> 1780650.5; ô trống -> 0."""
    s = re.sub(r"[^\d,\-]", "", str(text or "")).replace(",", ".")
    return float(s) if re.search(r"\d", s) else 0.0


def vn_number(value: float) -> str:
    return f"{value:.4f}".rstrip("0").rstrip(".").replace(".", ",")


def default_deadline(now: datetime) -> str:
    """Đơn buổi sáng giao chiều cùng ngày; đơn buổi chiều giao hôm sau."""
    return (now if now.hour < 12 else now + timedelta(days=1)).strftime("%d/%m/%Y")


def default_delivery(total: float) -> str:
    return KHO_GIAO if total >= DELIVERY_THRESHOLD else KHACH_LAY


def check_order(raw: dict, extra: tuple = ()) -> dict:
    """Chuẩn hóa dữ liệu Codex gửi; thiếu/sai thì báo rõ, không tự đoán."""
    if not isinstance(raw, dict):
        raise OrderError("Dữ liệu đơn phải là một object JSON")
    known = {"customer_code", "warehouse", "items", "deadline", "delivery_method", *TEXT_FIELDS, *extra}
    if set(raw) - known:
        raise OrderError(f"Trường không hỗ trợ: {', '.join(sorted(set(raw) - known))}. Chỉ nhận: {', '.join(sorted(known))}")
    order = {k: v for k, v in raw.items() if v not in (None, "")}
    if not str(order.get("customer_code") or "").strip():
        raise OrderError("Thiếu customer_code (mã khách trên CRM, tra bằng crm_lookup.py customer)")
    order["customer_code"] = str(order["customer_code"]).strip()
    order["warehouse"] = str(order.get("warehouse") or "").strip().upper()
    if order["warehouse"] not in WAREHOUSES:
        raise OrderError("warehouse phải là HCM, HN hoặc KA")
    if not isinstance(order.get("items"), list) or not order["items"]:
        raise OrderError("Thiếu items")
    items, seen = [], set()
    for it in order["items"]:
        code = str((it or {}).get("code") or "").strip()
        if not code:
            raise OrderError("Có dòng hàng thiếu code (mã CRM theo từng size)")
        if set(it) - {"code", "quantity", "price_after_tax"}:
            raise OrderError(f"{code}: mỗi dòng chỉ nhận code, quantity, price_after_tax")
        if code in seen:
            raise OrderError(f"Mã {code} bị lặp, gộp thành một dòng")
        seen.add(code)
        try:
            qty = float(it.get("quantity"))
            price = None if it.get("price_after_tax") in (None, "") else float(it["price_after_tax"])
        except (TypeError, ValueError):
            raise OrderError(f"{code}: số lượng/đơn giá phải là số")
        if not qty > 0 or (price is not None and not price > 0):
            raise OrderError(f"{code}: số lượng/đơn giá phải lớn hơn 0")
        items.append({"code": code, "quantity": qty, **({"price_after_tax": price} if price else {})})
    order["items"] = items
    if order.get("deadline"):
        try:
            datetime.strptime(order["deadline"], "%d/%m/%Y")
        except (TypeError, ValueError):
            raise OrderError("deadline phải dạng DD/MM/YYYY")
    if order.get("delivery_method") and order["delivery_method"] not in DELIVERY_METHODS:
        raise OrderError("delivery_method phải là một trong: " + " | ".join(DELIVERY_METHODS))
    return order


def fingerprint(form: dict) -> str:
    """Dấu của nội dung sale duyệt. Tồn kho và công nợ thay đổi liên tục nên không tính."""
    keep = {k: form.get(k) for k in ("customer", "warehouse", "unit", "order_date", "deadline", "delivery_method",
                                     *TEXT_FIELDS, "total")}
    keep["lines"] = [[ln[k] for k in ("code", "stock", "quantity", "price_after_tax", "total")] for ln in form["lines"]]
    return hashlib.sha256(json.dumps(keep, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def check_form(order: dict, form: dict) -> list[str]:
    """So form đọc lại với yêu cầu. Trả các điểm lệch."""
    unit, stock = WAREHOUSES[order["warehouse"]]
    bad = []
    if norm(form["warehouse"]) != norm(order["warehouse"]):
        bad.append(f"Xuất kho đang là '{form['warehouse']}'")
    if norm(form["unit"]) != norm(unit):
        bad.append(f"Đơn vị đang là '{form['unit']}', cần '{unit}'")
    want = {i["code"]: i for i in order["items"]}
    got = [ln["code"] for ln in form["lines"]]
    if sorted(got) != sorted(want):
        bad.append(f"Dòng hàng trên form {got} khác yêu cầu {list(want)}")
    for ln in form["lines"]:
        it = want.get(ln["code"])
        if not it:
            continue
        if abs(ln["quantity"] - it["quantity"]) > 1e-6:
            bad.append(f"{ln['code']}: SL trên form {ln['quantity']}, cần {it['quantity']}")
        if norm(ln["stock"]) not in (norm(stock), norm(order["warehouse"])):
            bad.append(f"{ln['code']}: Kho đang là '{ln['stock']}', cần '{stock}'")
        if it.get("price_after_tax") and abs(ln["price_after_tax"] - it["price_after_tax"]) > 1:
            bad.append(f"{ln['code']}: đơn giá trên form {ln['price_after_tax']:.0f}, cần {it['price_after_tax']:.0f}")
    if abs(sum(ln["total"] for ln in form["lines"]) - form["total"]) > 1:
        bad.append("Tổng các dòng khác giá trị đơn hàng")
    if form["deadline"] != order["deadline"]:
        bad.append(f"Hạn giao đang là '{form['deadline']}'")
    if norm(form["delivery_method"]) != norm(order["delivery_method"]):
        bad.append(f"Phương thức giao đang là '{form['delivery_method']}'")
    for key in TEXT_FIELDS:
        if order.get(key) and norm(form[key]) != norm(order[key]):
            bad.append(f"{key} trên form là '{form[key]}'")
    return bad


def same_orders(orders: list[dict], customer: str, total: float, day: str) -> list[dict]:
    """Đơn cùng khách, cùng ngày, cùng giá trị: có thể là đơn trùng."""
    return [o for o in orders if norm(o["customer"]) == norm(customer) and o["date"] == day and abs(o["total"] - total) <= 1]


def check_saved(form: dict, saved: dict) -> list[str]:
    bad = []
    if norm(saved["customer"]) != norm(form["customer"]):
        bad.append(f"Khách trên đơn đã lưu: {saved['customer']}")
    if abs(saved["total"] - form["total"]) > 1:
        bad.append(f"Tổng trên đơn đã lưu: {saved['total']:.0f}, bản đã duyệt: {form['total']:.0f}")
    if norm(saved["warehouse"]) != norm(form["warehouse"]) or norm(saved["unit"]) != norm(form["unit"]):
        bad.append(f"Xuất kho/Đơn vị trên đơn đã lưu: {saved['warehouse']} / {saved['unit']}")
    if saved["deadline"] != form["deadline"]:
        bad.append(f"Hạn giao trên đơn đã lưu: {saved['deadline']}")
    key = lambda lines: sorted((ln["code"], round(ln["quantity"], 4), round(ln["price_after_tax"])) for ln in lines)
    if key(saved["lines"]) != key(form["lines"]):
        bad.append("Dòng hàng trên đơn đã lưu khác bản đã duyệt")
    return bad


def pdf_name(saved: dict, short_name: str, with_price: bool) -> str:
    day = datetime.strptime(saved["date"], "%d/%m/%Y").strftime("%Y.%m%d")
    number = saved["number"].lstrip("0") or saved["number"]
    name = re.sub(r'[\\/:*?"<>|]+', " ", short_name or saved["customer"])
    name = re.sub(r"\s+", " ", name).strip(" .").upper()
    return f"{day} - XHĐ - {number} - {name}{' - CG' if with_price else ''}.pdf"


def free_path(path: Path) -> Path:
    n = 2
    out = path
    while out.exists():
        out = path.with_name(f"{path.stem} ({n}){path.suffix}")
        n += 1
    return out


# ── Bản điền thử đã trình sale ───────────────────────────────────────────────
def _record_file(state_dir: str, preview_id: str) -> Path:
    if not re.fullmatch(r"[0-9a-f]{12}", preview_id or ""):
        raise OrderError("preview_id không hợp lệ")
    return Path(state_dir) / f"{preview_id}.json"


def write_record(state_dir: str, rec: dict) -> None:
    f = _record_file(state_dir, rec["preview_id"])
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(f)


def load_approved(state_dir: str, preview_id: str, profile: str, now: float) -> dict:
    """Chỉ trả bản điền thử được phép lưu."""
    try:
        rec = json.loads(_record_file(state_dir, preview_id).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise OrderError("Không có bản điền thử này, chạy preview lại rồi trình sale")
    if rec["profile"] != Path(profile).name:
        raise OrderError("Bản điền thử thuộc phiên CRM của nhân sự khác")
    if rec.get("saved"):
        raise OrderError(f"Bản này đã lưu thành đơn {rec['saved'].get('number')}, không lưu lại", already_saved=rec["saved"])
    if rec.get("save_started"):
        raise OrderError("Lần lưu trước chưa rõ kết quả. Chạy `orders` và đối chiếu, không lưu lại khi chưa hỏi sale", saved="unclear")
    try:
        turn_at = float(os.environ.get("LASAAI_TURN_AT") or 0)
    except ValueError:
        turn_at = 0
    if not turn_at or rec["created_at"] >= turn_at:
        raise OrderError("Sale chưa xem bản điền thử này. Trình bảng kiểm tra và chờ sale xác nhận ở lượt chat sau")
    if datetime.fromtimestamp(now, VN).strftime("%d/%m/%Y") != rec["form"]["order_date"]:
        raise OrderError("Bản điền thử của ngày khác, chạy preview lại")
    return rec


# ── Trình duyệt ──────────────────────────────────────────────────────────────
@contextmanager
def crm_page(profile: str):
    """Mở profile của nhân sự (xếp hàng cùng khóa với crm_lookup.py). page.gate['open']=False thì chặn mọi lệnh ghi."""
    from playwright.sync_api import sync_playwright
    if not Path(profile).is_dir():
        raise OrderError("Chưa có phiên AMIS CRM của nhân sự", need_login=True)
    lock_fh = None
    try:
        import fcntl
        lock_fh = open(os.path.join(profile, ".crm_lookup.lock"), "w")
        fcntl.flock(lock_fh, fcntl.LOCK_EX)
    except (ImportError, OSError):
        pass
    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                user_data_dir=profile, headless=True, viewport={"width": 1500, "height": 1000},
                args=["--disable-blink-features=AutomationControlled"])
            try:
                page = ctx.pages[0] if ctx.pages else ctx.new_page()
                page.set_default_timeout(12000)
                gate = {"open": False}

                def guard(route):
                    if (LIVE_LOCKED or not gate["open"]) and is_write(route.request.method, route.request.url):
                        return route.abort()
                    return route.continue_()

                ctx.route("**/*", guard)
                yield page, gate
            finally:
                ctx.close()
    finally:
        if lock_fh:
            lock_fh.close()


def _goto(page, url: str, ready) -> None:
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    try:
        ready().wait_for(state="attached", timeout=25000)
    except Exception:
        u = page.url.lower()
        if "amisapp.misa.vn/crm" not in u or "login" in u:
            raise OrderError("Phiên AMIS CRM đã hết hạn. Sale bấm 'Quản lý phiên CRM' để kết nối lại", need_login=True)
        raise OrderError("AMIS CRM tải chậm, chưa mở được trang. Chạy lại lệnh")


def _pick(page, key: str, search: str, match: str) -> None:
    """Chọn trong ô select2: gõ `search`, bấm lựa chọn có chứa đúng `match`."""
    page.locator(f"select[key={key}] + .select2").click()
    page.wait_for_timeout(500)
    if search:
        page.keyboard.type(search, delay=25)
    token = re.compile(rf"(?<![\w]){re.escape(match)}(?![\w])", re.I)
    opt = page.locator(".select2-results__option").filter(has_text=token)
    try:
        opt.first.wait_for(timeout=12000)
    except Exception:
        page.keyboard.press("Escape")
        raise OrderError(f"AMIS không có lựa chọn '{match}'")
    if opt.count() > 1:
        raise OrderError(f"'{match}' khớp nhiều lựa chọn: " + " | ".join(t.replace("\n", ", ")[:120] for t in opt.all_inner_texts()[:5]))
    opt.first.click()


def _fill(page, pld: str, value: str) -> None:
    box = page.locator(f"[data-pld={pld}]").first
    box.click()
    box.fill("")
    box.press_sequentially(value, delay=15)
    box.press("Tab")
    page.wait_for_timeout(200)


def _row(page, code: str):
    exact = re.compile(rf"^\s*{re.escape(code)}\s*$")
    return page.locator(".table-product .wrap-row", has=page.locator(".input-sticky-ProductID div.text-input", has_text=exact)).first


def _commit(page) -> None:
    page.get_by_text("Thông tin hàng hóa", exact=True).first.click()
    page.wait_for_timeout(500)


def _type_cell(page, code: str, field: str, value: float) -> None:
    cell = _row(page, code).locator(f".input-sticky-{field} .wrap-input").first
    box = page.locator(f".table-product input[data-pld={field}]")
    cell.scroll_into_view_if_needed()
    for click in (cell.click, cell.dblclick, lambda: cell.locator("span").first.dblclick()):
        click()
        try:
            box.first.wait_for(state="visible", timeout=1500)
            break
        except Exception:
            continue
    else:
        raise OrderError(f"{code}: không mở được ô {field} để nhập")
    box.first.click()
    page.keyboard.press("ControlOrMeta+A")
    page.keyboard.type(vn_number(value), delay=30)
    page.keyboard.press("Tab")
    page.wait_for_timeout(700)
    _commit(page)


def _popup_text(page) -> str:
    """Nội dung hộp thoại AMIS đang mở (nếu có)."""
    texts = [b.inner_text() for b in page.locator("mat-dialog-container, .jconfirm-box").all() if b.is_visible()]
    return re.sub(r"\s+", " ", " | ".join(texts)).strip()[:500]


_FORM_JS = r"""() => {
  const val = k => { const e = document.querySelector(`[data-pld=${k}]`); return e ? (e.value || '').trim() : ''; };
  const sel = k => (document.querySelector(`select[key=${k}] + .select2 .select2-selection__rendered`)?.innerText || '').replace('×', '').trim();
  const cell = (r, f) => { const c = r.querySelector(`.input-sticky-${f}`); if (!c) return '';
    const s = c.querySelector('select'); if (s) return s.selectedOptions[0]?.text.trim() || '';
    const i = c.querySelector('input[type=text]'); if (i) return i.value.trim(); return c.innerText.trim(); };
  const lines = [...document.querySelectorAll('.table-product .wrap-row')].map(r => Object.fromEntries(
    ['ProductID', 'Description', 'StockID', 'StockQuantityDetail', 'UnitID', 'Amount', 'PriceAfterTax', 'Price', 'TaxPercentID', 'Tax', 'Total', 'Discount']
      .map(f => [f, cell(r, f)]))).filter(l => l.ProductID);
  const missing = [...document.querySelectorAll('.ng-invalid[required]')].map(e =>
    e.querySelector('[data-display]')?.dataset.display || (e.className.match(/query-ng-field-(\w+)/) || [])[1]).filter(Boolean);
  return { val: Object.fromEntries(['CustomField4', 'SaleOrderDate', 'DeadlineDate', 'SaleOrderAmount', 'ShippingContactIDText', 'Phone',
    'ShippingAddress', 'CustomField1', 'CustomField3'].map(k => [k, val(k)])),
    sel: Object.fromEntries(['AccountID', 'OrganizationUnitID', 'CustomField13'].map(k => [k, sel(k)])),
    lines, missing: [...new Set(missing)], debt: (document.body.innerText.match(/Công nợ hiện tại:\s*([\d.,-]+)/) || [])[1] || '' };
}"""


def read_form(page) -> dict:
    raw = page.evaluate(_FORM_JS)
    v, s = raw["val"], raw["sel"]
    return {
        "customer": s["AccountID"], "warehouse": v["CustomField4"], "unit": s["OrganizationUnitID"],
        "order_date": v["SaleOrderDate"], "deadline": v["DeadlineDate"], "delivery_method": s["CustomField13"],
        **{k: v[f] for k, f in TEXT_FIELDS.items()},
        "lines": [{"code": ln["ProductID"], "name": ln["Description"], "stock": ln["StockID"],
                   "available": money(ln["StockQuantityDetail"]), "unit": ln["UnitID"], "quantity": money(ln["Amount"]),
                   "price_after_tax": money(ln["PriceAfterTax"]), "price_before_tax": money(ln["Price"]),
                   "vat": ln["TaxPercentID"], "discount": money(ln["Discount"]), "total": money(ln["Total"])} for ln in raw["lines"]],
        "total": money(v["SaleOrderAmount"]), "current_debt": money(raw["debt"]), "missing_required": raw["missing"],
    }


def fill_form(page, order: dict, layout: str = LAYOUT_NAME, delivery: str = "", address=None) -> tuple[dict, dict]:
    """Điền form Thêm đơn hàng (chưa Lưu). Trả (order đã đủ mặc định, form đọc lại)."""
    order = dict(order)
    unit, stock = WAREHOUSES[order["warehouse"]]
    _goto(page, f"{BASE}/add", lambda: page.locator("select[key=AccountID]"))
    page.wait_for_timeout(4000)
    if layout != LAYOUT_NAME and not page.get_by_text(layout, exact=True).first.is_visible():
        page.get_by_text(LAYOUT_NAME, exact=True).first.click()
        page.wait_for_timeout(800)
        page.get_by_text(layout, exact=True).last.click()
        page.wait_for_timeout(3500)
    if not page.get_by_text(layout, exact=True).first.is_visible():
        raise OrderError(f"Form đang mở không phải {layout}")
    _pick(page, "AccountID", order["customer_code"], order["customer_code"])
    page.wait_for_timeout(2500)  # AMIS tự điền người nhận, địa chỉ và đặt lại Đơn vị theo khách
    _fill(page, "CustomField4", order["warehouse"])
    # Đơn vị phải chọn trước hàng hóa: AMIS áp chính sách giá theo Đơn vị
    page.locator("select[key=OrganizationUnitID] + .select2").click()
    page.wait_for_timeout(600)
    nodes = page.locator(".each-node")
    nodes.get_by_text(re.compile(rf"^\s*{re.escape(unit)}\s*$", re.I)).last.click()
    try:
        nodes.first.wait_for(state="hidden", timeout=2500)
    except Exception:
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)

    page.get_by_text("Chọn hàng hóa", exact=True).last.click()
    dlg = page.locator("mat-dialog-container").last
    box = dlg.get_by_placeholder("Tìm kiếm hàng hóa")
    box.wait_for()
    page.wait_for_timeout(1500)
    missing = []
    for it in order["items"]:
        code = it["code"]
        try:
            with page.expect_response(lambda r: "productLedger/Paging" in r.url and code in (r.request.post_data or ""), timeout=12000):
                box.fill(code)
                box.press("Enter")
            row = dlg.locator("tr", has=page.get_by_text(code, exact=True)).first
            row.wait_for(timeout=4000)
            page.wait_for_timeout(400)
            row.locator("td").first.click()
            page.wait_for_timeout(300)
        except Exception:
            missing.append(code)
    if missing:
        raise OrderError("Không tìm thấy mã trên CRM: " + ", ".join(missing) + ". Kiểm tra lại mã bằng crm_lookup.py product", not_found=missing)
    dlg.get_by_role("button", name="Chọn", exact=True).click()
    for it in order["items"]:
        try:
            _row(page, it["code"]).wait_for(timeout=10000)
        except Exception:
            raise OrderError(f"AMIS chưa thêm được dòng {it['code']}")
    page.wait_for_timeout(2500)  # chờ AMIS áp chính sách giá

    for it in order["items"]:
        cell = _row(page, it["code"]).locator(".input-sticky-StockID .wrap-input").first
        cell.scroll_into_view_if_needed()
        cell.click()
        opt = page.locator(".select2-results__option").filter(has_text=re.compile(rf"^\s*{re.escape(stock)}\s*$"))
        try:
            opt.first.wait_for(timeout=4000)
        except Exception:
            cell.click()
            opt.first.wait_for(timeout=6000)
        opt.first.click()
        page.wait_for_timeout(900)
        _commit(page)
        _type_cell(page, it["code"], "Amount", it["quantity"])
    page.wait_for_timeout(1200)
    crm_prices = {ln["code"]: ln["price_after_tax"] for ln in read_form(page)["lines"]}
    for it in order["items"]:
        if it.get("price_after_tax") and abs(crm_prices.get(it["code"], 0) - it["price_after_tax"]) > 1:
            _type_cell(page, it["code"], "PriceAfterTax", it["price_after_tax"])

    order["deadline"] = order.get("deadline") or default_deadline(datetime.now(VN))
    _fill(page, "DeadlineDate", order["deadline"])
    if address:
        address(page, order)  # chọn tỉnh/phường làm AMIS ghi đè ô địa chỉ, nên làm trước khi điền địa chỉ
    for key, pld in TEXT_FIELDS.items():
        if order.get(key):
            _fill(page, pld, str(order[key]))
    order["delivery_method"] = order.get("delivery_method") or delivery or default_delivery(read_form(page)["total"])
    _pick(page, "CustomField13", "", order["delivery_method"])
    page.wait_for_timeout(500)
    _commit(page)
    popup = _popup_text(page)
    if popup:
        raise OrderError(f"AMIS đang hỏi, chưa xử lý được: {popup}")
    form = read_form(page)
    for ln in form["lines"]:
        ln["crm_price_after_tax"] = crm_prices.get(ln["code"])
    return order, form


def _vn_date(iso) -> str:
    return "/".join(reversed(str(iso or "")[:10].split("-"))) if iso else ""


def find_orders(page, keyword: str) -> list[dict]:
    """20 đơn mới nhất khớp từ khóa trong Danh sách đơn hàng."""
    box = lambda: page.locator("input.crm-ai-search-input").first
    with page.expect_response(lambda r: r.url.split("?")[0].endswith("/SaleOrder/Grid"), timeout=40000):
        _goto(page, f"{BASE}/list", box)
    page.wait_for_timeout(500)
    box().click()
    box().fill(keyword)
    with page.expect_response(lambda r: r.url.split("?")[0].endswith("/SaleOrder/Grid") and
                              json.dumps(keyword, ensure_ascii=False) in (r.request.post_data or ""), timeout=15000) as info:
        box().press("Enter")
    data = info.value.json()
    if not data.get("Success"):
        raise OrderError("AMIS chưa trả danh sách đơn hàng")
    return [{"id": str(o["ID"]), "number": o.get("SaleOrderNo"), "customer": o.get("AccountIDText") or "",
             "date": _vn_date(o.get("SaleOrderDate")), "total": float(o.get("SaleOrderAmount") or 0),
             "unit": o.get("OrganizationUnitIDText"), "status": o.get("RevenueStatusIDText"), "owner": o.get("OwnerIDText")}
            for o in data.get("Data") or []]


def read_order(page, order_id: str, layout_id: str = LAYOUT_ID) -> dict:
    """Mở đơn đã lưu, đọc dữ liệu AMIS trả về."""
    with page.expect_response(lambda r: "/SaleOrder/DataSubPaging" in r.url, timeout=40000) as lines_info:
        with page.expect_response(lambda r: "/SaleOrder/FormDataNew/" in r.url, timeout=40000) as head_info:
            _goto(page, f"{BASE}/view-new/{order_id}/{layout_id}", lambda: page.get_by_role("button", name="In", exact=True))
    head = head_info.value.json()["Data"]["CurrentData"]
    body = lines_info.value.json()
    lines = [{"code": ln.get("ProductIDText"), "name": ln.get("Description"), "stock": ln.get("StockIDText"), "unit": ln.get("UnitIDText"),
              "quantity": float(ln.get("Amount") or 0), "price_after_tax": float(ln.get("PriceAfterTax") or 0),
              "total": float(ln.get("Total") or 0)} for ln in body.get("Data") or [] if ln.get("ProductIDText")]
    return {"id": str(order_id), "number": str(head.get("SaleOrderNo") or ""), "customer": head.get("AccountIDText") or "",
            "date": _vn_date(head.get("SaleOrderDate")), "deadline": _vn_date(head.get("DeadlineDate")),
            "warehouse": head.get("CustomField4") or "", "unit": head.get("OrganizationUnitIDText") or "",
            "delivery_method": head.get("CustomField13Text") or head.get("CustomField13IDText") or head.get("CustomField13"),
            "layout_id": str(head.get("FormLayoutID") or ""), "owner": head.get("OwnerIDText"),
            "order_code": head.get("CustomField2") or "", "tracking": head.get("DeliveryOrderNumber") or "",
            "ship_status": head.get("DeliveryPartnerStatusIDText"), "province": head.get("ShippingProvinceIDText") or "",
            "ward": head.get("ShippingWardIDText") or "", "street": head.get("ShippingStreet") or "",
            "receiver": head.get("ShippingContactIDText"), "phone": head.get("Phone"), "address": head.get("ShippingAddress"),
            "status": head.get("RevenueStatusIDText"), "total": float(head.get("SaleOrderAmount") or 0), "lines": lines,
            "url": f"{BASE}/view-new/{order_id}/{layout_id}"}


def export_pdf(page, saved: dict, out_dir: str, short_name: str, with_price: bool = False) -> dict:
    """In đơn đang mở theo mẫu PGH, lấy đúng file PDF AMIS tạo."""
    page.wait_for_timeout(1200)
    page.evaluate("() => { window.print = () => {} }")
    page.get_by_role("button", name="In", exact=True).click()
    item = page.locator(".item-template", has=page.locator(".template-name", has_text=re.compile(
        r"^\s*" + r"\s+".join(map(re.escape, TEMPLATES[with_price].split())) + r"\s*$"))).first
    item.wait_for()
    page.wait_for_timeout(500)
    item.hover()
    got = {}

    def keep(route):  # trình duyệt mở PDF rồi bỏ nội dung, nên giữ lại ngay lúc tải
        resp = route.fetch()
        got["data"] = resp.body()
        route.fulfill(response=resp, body=got["data"])

    page.route(re.compile(r"/doctemplate/download/file"), keep)
    item.locator(".icon-print").click()
    end = time.time() + 45
    while "data" not in got and time.time() < end:
        page.wait_for_timeout(300)
    data = got.get("data") or b""
    if not data.startswith(b"%PDF"):
        raise OrderError("AMIS không trả file PDF")
    folder = Path(out_dir)
    folder.mkdir(parents=True, exist_ok=True)
    path = free_path(folder / pdf_name(saved, short_name, with_price))
    path.write_bytes(data)
    return {"file": str(path), "pdf_check": check_pdf(path, saved)}


def check_pdf(path: Path, saved: dict) -> str:
    """Đối chiếu số đơn, mã/tên hàng và số lượng trong PDF với đơn trên CRM."""
    try:
        try:
            from pypdf import PdfReader
            text = norm(" ".join(pg.extract_text() or "" for pg in PdfReader(str(path)).pages))
        except ImportError:  # máy Mac: PDFKit có sẵn
            import Quartz
            text = norm(Quartz.PDFDocument.alloc().initWithURL_(Quartz.NSURL.fileURLWithPath_(str(path))).string())
    except Exception as exc:
        return f"chưa đọc được chữ trong PDF ({exc}), mở file kiểm tra"
    flat = text.replace(" ", "")
    has = lambda s: norm(s).replace(" ", "") in flat
    bad = [what for what, ok in [(f"số đơn {saved['number']}", has(saved["number"])), ("tên khách", has(saved["customer"])),
           *((ln["code"], has(ln["code"]) or has(ln["name"])) for ln in saved["lines"])] if not ok]
    return "khớp đơn: số đơn, khách, mặt hàng" if not bad else "chưa thấy trong PDF: " + ", ".join(bad)


# ── Lệnh ─────────────────────────────────────────────────────────────────────
def cmd_preview(args) -> dict:
    raw = Path(args.order).read_text(encoding="utf-8") if args.order != "-" else sys.stdin.read()
    try:
        order = check_order(json.loads(raw))
    except ValueError as exc:
        raise OrderError(f"JSON sai: {exc}")
    with crm_page(args.profile) as (page, _):
        order, form = fill_form(page, order)
        bad = check_form(order, form)
        if bad:
            raise OrderError("Form điền chưa đúng yêu cầu: " + "; ".join(bad), form=form)
        dup = same_orders(find_orders(page, order["customer_code"]), form["customer"], form["total"], form["order_date"])
    notes, can_save = form_notes(order, form, dup)
    out = {"ok": True, "saved": False, "form": form, "need_attention": notes, "can_save": can_save}
    if can_save:
        rec = {"preview_id": fingerprint(form), "profile": Path(args.profile).name, "created_at": time.time(), "order": order,
               "form": form, "duplicates": [o["number"] for o in dup]}
        out["preview_id"] = new_record(args.state_dir, rec)
    return out


def form_notes(order: dict, form: dict, dup: list[dict]) -> tuple[list[str], bool]:
    """Điểm sale cần xem và form đã đủ để lưu chưa."""
    notes = [f"{ln['code']}: CRM chưa có giá, hỏi sale đơn giá" for ln in form["lines"] if not ln["price_after_tax"]]
    notes += [f"{ln['code']}: giá chốt {ln['price_after_tax']:.0f} khác giá CRM {ln['crm_price_after_tax'] or 0:.0f} (đã gồm VAT), cần sale xác nhận"
              for ln in form["lines"] if abs(ln["price_after_tax"] - (ln["crm_price_after_tax"] or 0)) > 1]
    notes += [f"{ln['code']}: cần {ln['quantity']:g}, tồn kho {order['warehouse']} trên form {ln['available']:g}"
              for ln in form["lines"] if ln["available"] < ln["quantity"]]
    notes += [f"Trường bắt buộc còn trống: {m}" for m in form["missing_required"]]
    notes += [f"Có thể trùng đơn {o['number']} ({o['status']}, {o['owner']}): cùng khách, cùng ngày, cùng giá trị" for o in dup]
    return notes, not form["missing_required"] and all(ln["price_after_tax"] for ln in form["lines"])


def new_record(state_dir: str, rec: dict) -> str:
    old = _record_file(state_dir, rec["preview_id"])
    if old.exists():
        prev = json.loads(old.read_text(encoding="utf-8"))
        if prev.get("saved") or prev.get("save_started"):
            # Đơn y hệt đã lưu trong ngày: phải có mã mới để sale xác nhận tạo thêm đơn
            rec["preview_id"] = hashlib.sha256(f"{rec['preview_id']}{rec['created_at']}".encode()).hexdigest()[:12]
    write_record(state_dir, rec)
    return rec["preview_id"]


def submit_order(page, gate, state_dir: str, rec: dict, fill=fill_form) -> dict:
    """Điền lại, so với bản sale duyệt, bấm Lưu và tìm đúng đơn vừa sinh. Chưa chắc chắn thì báo lỗi, không lưu lại."""
    form = rec["form"]
    code = rec["order"]["customer_code"]
    before = find_orders(page, code)
    new_dup = [o for o in same_orders(before, form["customer"], form["total"], form["order_date"]) if o["number"] not in rec["duplicates"]]
    if new_dup:
        raise OrderError("Khách vừa có đơn cùng ngày, cùng giá trị. Báo sale; sale vẫn muốn tạo thêm thì chạy preview lại", duplicates=new_dup)
    order, now_form = fill(page, rec["order"])
    bad = check_form(order, now_form)
    if bad or fingerprint(now_form) != fingerprint(form):
        diff = [f"{k}: {form.get(k)} → {now_form.get(k)}" for k in form if k not in ("lines", "current_debt") and form.get(k) != now_form.get(k)]
        diff += [f"{a['code']}: giá {a['price_after_tax']:.0f} → {b['price_after_tax']:.0f}" for a, b in zip(form["lines"], now_form["lines"])
                 if a["price_after_tax"] != b["price_after_tax"]]
        raise OrderError("Dữ liệu trên CRM đã khác bản sale duyệt, chưa lưu. Chạy preview lại và trình sale", changes=bad + diff)

    rec["save_started"] = time.time()
    write_record(state_dir, rec)
    posts, replies = [], []
    page.on("request", lambda r: posts.append(r.url) if r.method == "POST" and SAVE_URL.search(r.url.split("?")[0]) else None)
    page.on("response", lambda r: replies.append(r) if r.request.method == "POST" and SAVE_URL.search(r.url.split("?")[0]) else None)
    gate["open"] = True
    page.get_by_role("button", name="Lưu", exact=True).click()
    end = time.time() + 30
    while time.time() < end and not replies:
        page.wait_for_timeout(400)
        if not posts and _popup_text(page):
            break
    still_form = "/sale-order/add" in page.url
    dialog = _popup_text(page) if still_form else ""
    errors = page.evaluate("() => [...document.querySelectorAll('.error, .toast-message, .ngx-toastr')].filter(e => e.offsetParent)"
                           ".map(e => e.innerText.trim()).filter(Boolean).slice(0, 5)") if still_form else []
    reply = {}
    if replies:
        try:
            reply = replies[0].json()
        except Exception:
            pass
    page.wait_for_timeout(1500)
    gate["open"] = False
    refused = isinstance(reply, dict) and reply.get("Success") is False
    if not posts or refused:
        # Chắc chắn chưa có đơn: AMIS chưa nhận lệnh lưu hoặc đã từ chối
        rec.pop("save_started")
        write_record(state_dir, rec)
        why = json.dumps({k: v for k, v in reply.items() if v and k != "Data"}, ensure_ascii=False)[:500] if refused else ""
        raise OrderError("AMIS chưa lưu đơn: " + (dialog or why or "; ".join(errors) or "form không cho lưu"), dialog=dialog, form_errors=errors)

    # Tìm đúng đơn vừa sinh: đơn chưa có trước khi lưu, cùng khách, ngày, giá trị
    known = {o["id"] for o in before}
    found = []
    for _ in range(4):
        found = [o for o in same_orders(find_orders(page, code), form["customer"], form["total"], form["order_date"]) if o["id"] not in known]
        if found:
            break
        page.wait_for_timeout(3000)
    if len(found) != 1:
        raise OrderError("Chưa xác minh được đơn vừa lưu. KHÔNG lưu lại; báo sale kiểm tra danh sách đơn hàng trên CRM", saved="unclear",
                         candidates=found, dialog=dialog, form_errors=errors)
    rec["saved"] = found[0]
    write_record(state_dir, rec)
    return found[0]


def cmd_save(args) -> dict:
    rec = load_approved(args.state_dir, args.preview_id, args.profile, time.time())
    with crm_page(args.profile) as (page, gate):
        found = submit_order(page, gate, args.state_dir, rec)
        out = {"ok": True, "saved": True, "order": found}
        try:
            saved = read_order(page, found["id"])
            out.update(order=saved, differences=check_saved(rec["form"], saved))
            out.update(export_pdf(page, saved, args.out_dir, args.short_name))
        except Exception as exc:  # đơn đã có trên CRM, chỉ thiếu bước sau
            out["pdf_error"] = f"Đơn đã lưu nhưng chưa xong bước kiểm tra/xuất PDF: {str(exc)[:300]}. Chạy lệnh pdf với --order-id {found['id']}"
    return out


def cmd_orders(args) -> dict:
    with crm_page(args.profile) as (page, _):
        return {"ok": True, "orders": find_orders(page, args.query)}


def cmd_pdf(args) -> dict:
    with crm_page(args.profile) as (page, _):
        saved = read_order(page, args.order_id)
        return {"ok": True, "order": saved, **export_pdf(page, saved, args.out_dir, args.short_name, args.with_price)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Lên đơn bán Mẫu tiêu chuẩn trên AMIS CRM")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = {name: sub.add_parser(name) for name in ("preview", "save", "orders", "pdf")}
    for s in sp.values():
        s.add_argument("--profile", required=True)
    for name in ("preview", "save"):
        sp[name].add_argument("--state-dir", required=True)
    sp["preview"].add_argument("--order", required=True, help="File JSON của đơn, hoặc - để đọc stdin")
    sp["save"].add_argument("--preview-id", required=True)
    sp["orders"].add_argument("--query", required=True, help="Mã khách, tên khách hoặc số đơn")
    sp["pdf"].add_argument("--order-id", required=True)
    sp["pdf"].add_argument("--with-price", action="store_true")
    for name in ("save", "pdf"):
        sp[name].add_argument("--out-dir", required=True)
        sp[name].add_argument("--short-name", default="", help="Tên khách rút gọn trong tên file, vd VĨNH MỘC")
    args = ap.parse_args()
    try:
        check_lock(args.cmd)
        res = {"preview": cmd_preview, "save": cmd_save, "orders": cmd_orders, "pdf": cmd_pdf}[args.cmd](args)
    except OrderError as exc:
        res = {"ok": False, "saved": False, "error": str(exc), **exc.extra}
    except Exception as exc:
        res = {"ok": False, "error": f"Lỗi khi thao tác AMIS CRM: {str(exc)[:500]}"}
        if args.cmd == "save":
            res["saved"] = "unclear"
            res["error"] += ". Chạy `orders` đối chiếu trước, không lưu lại ngay"
    print(json.dumps(res, ensure_ascii=False, indent=1))
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
