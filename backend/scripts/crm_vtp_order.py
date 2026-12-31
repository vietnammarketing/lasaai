#!/usr/bin/env python3
"""LASAAI — Lên đơn bán MẪU ĐƠN HÀNG VTP: đơn AMIS → vận đơn Viettel Post → MÃ ĐƠN HÀNG → bảng hàng lẻ.

  preview  Điền thử đơn mới (không tạo gì), tính gói, trọng lượng, dịch vụ để trình sale.
  attach   Đơn VTP đã lưu sẵn: đọc đơn, điền thử vận đơn (có cước), để làm tiếp phần còn thiếu.
  save     Làm đúng bản sale đã duyệt ở lượt trước, lần lượt 4 bước. Chạy lại thì tự làm tiếp từ bước còn dở.
  orders   Xem đơn gần đây của khách hoặc tìm theo số đơn.

Vận đơn là lệnh thật gửi Viettel Post: chỉ gửi một lần, chưa rõ kết quả thì dừng, không gửi lại.
"""

import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crm_sale_order as so  # noqa: E402
from crm_sale_order import OrderError, VN, norm  # noqa: E402

LAYOUT_ID, LAYOUT_NAME = "145", "MẪU ĐƠN HÀNG VTP"
THIRD_PARTY = "Giao qua dịch vụ THỨ 3 (GHN-VTP-AHA...)"
UNDER, OVER = "DƯỚI 10 KG", "TRÊN 10 KG"
SERVICES = {UNDER: "Cam kết sản lượng 07", OVER: "Cam kết sản lượng 06"}
SENDERS = {(UNDER, "HN"): "Lasa HN", (UNDER, "HCM"): "LASA HCM",
           (OVER, "HN"): "KHO LASA HN (nặng)", (OVER, "HCM"): "KHO LASA HCM (nặng)"}
PAYERS = {"sender": ("Người gửi", "Đầu gửi trả phí", 1), "receiver": ("Người nhận", "Đầu nhận trả phí", 2)}
SIZE_CM = 5
EXTRA = ("payer", "package", "weight_g", "cod", "province", "ward", "street")
SHEETS = {2026: {"HN": "17PzD0JTHKqTuwGOJ75TiBu0LrdXGohfSozK5emSppsg", "HCM": "13-dUgUQhTN-p_vhAXyz4xgCDuEnXJ5Ljc33Rg3ZQzgI"}}
BILL_URL = re.compile(r"/Delivery/Bill/\d+/\d+$", re.I)


# ── Phần tính toán ───────────────────────────────────────────────────────────
def check_ship(raw: dict) -> dict:
    """Phần giao hàng trong JSON. Thiếu bên trả cước vẫn điền thử được, nhưng chưa cho lưu."""
    out = {k: raw[k] for k in EXTRA if raw.get(k) not in (None, "")}
    if out.get("payer") and out["payer"] not in PAYERS:
        raise OrderError("payer phải là sender (đầu gửi trả) hoặc receiver (đầu nhận trả)")
    if out.get("package") and out["package"] not in SERVICES:
        raise OrderError(f"package phải là {UNDER} hoặc {OVER}")
    if bool(out.get("package")) != bool(out.get("weight_g")):
        raise OrderError("package và weight_g phải đi cùng nhau (chỉ dùng cho đơn có hàng không phải giày)")
    for k in ("weight_g", "cod"):
        if k in out:
            try:
                out[k] = int(out[k])
            except (TypeError, ValueError):
                raise OrderError(f"{k} phải là số nguyên")
            if out[k] <= 0:
                raise OrderError(f"{k} phải lớn hơn 0")
    parts = [k for k in ("province", "ward", "street") if out.get(k)]
    if parts and len(parts) < 3:
        raise OrderError("Địa chỉ tách trường phải đủ province, ward, street")
    if parts and not raw.get("address"):
        raise OrderError("Có province/ward/street thì phải có address đầy đủ")
    return out


def is_shoe(line: dict) -> bool:
    # Phin lọc, nút tai trên CRM cũng tính theo đôi nên phải xem cả tên hàng
    return norm(line.get("unit")) == "đôi" and "giày" in norm(line.get("name"))


def ship_plan(ship: dict, lines: list[dict], warehouse: str) -> tuple[dict, list[str]]:
    """Gói, trọng lượng, dịch vụ, người gửi theo mục 2 của skill. Trả (kế hoạch, điểm còn thiếu)."""
    ask = []
    if warehouse not in ("HN", "HCM"):
        raise OrderError("Đơn VTP chỉ xuất kho HN hoặc HCM")
    total = sum(ln["quantity"] for ln in lines)
    pairs = sum(ln["quantity"] for ln in lines if is_shoe(ln))
    package, weight = ship.get("package"), ship.get("weight_g")
    if not package:
        if pairs == total and pairs == int(pairs):
            package, weight = (UNDER if pairs <= 2 else OVER), int(pairs) * 2000
        else:
            ask.append("Đơn có hàng không phải giày: hỏi sale gói (DƯỚI/TRÊN 10 KG) và tổng trọng lượng")
    if not ship.get("payer"):
        ask.append("Chưa rõ đầu gửi hay đầu nhận trả cước: hỏi sale")
    plan = {"package": package, "weight_g": weight, "size_cm": f"{SIZE_CM}x{SIZE_CM}x{SIZE_CM}", "service": SERVICES.get(package),
            "sender": SENDERS.get((package, warehouse)), "payer": ship.get("payer"), "cod": ship.get("cod", 0),
            "quantity": total, "pairs": pairs}
    return plan, ask


def address_notes(form: dict) -> list[str]:
    """Viettel Post dùng ô tỉnh/phường riêng, dễ lệch với dòng địa chỉ AMIS chép từ hồ sơ khách."""
    text = re.sub(r"\b(tp\.?\s*)?hcm\b", "hồ chí minh", norm(form.get("address")))
    out = [f"Thiếu {name}" for key, name in (("receiver", "người nhận"), ("phone", "SĐT người nhận"), ("address", "địa chỉ giao")) if not form.get(key)]
    if not form.get("province") or not form.get("ward"):
        out.append("Ô tỉnh/thành, phường/xã đang trống: tách từ địa chỉ đã xác nhận rồi preview lại, không tách chắc được thì hỏi sale")
        return out
    bare = lambda s: re.sub(r"^(thành phố|tỉnh|phường|xã|thị trấn|đặc khu|tp\.?|p\.|x\.)\s*", "", norm(s))
    lost = [form[k] for k in ("ward", "province") if bare(form[k]) not in text]
    if lost:
        out.append(f"Hai phiên bản địa chỉ: dòng địa chỉ '{form['address']}' không có '{', '.join(lost)}' đang ở ô tỉnh/phường. Hỏi sale địa chỉ đúng")
    return out


def bill_errors(body: dict, plan: dict, number: str) -> list[str]:
    """Soát lần cuối đúng gói tin gửi Viettel Post, lệch thì chặn lại."""
    checks = [("số đơn", body.get("SaleOrderNumber"), number), ("dịch vụ", body.get("OrderServiceText"), plan["service"]),
              ("người gửi", body.get("SenderFullname"), plan["sender"]), ("trọng lượng", body.get("ProductWeight"), plan["weight_g"]),
              ("bên trả cước", body.get("FeeOwnerID"), PAYERS[plan["payer"]][2]), ("thu hộ", body.get("MoneyCollection") or 0, plan["cod"]),
              *((n, body.get(k), SIZE_CM) for n, k in (("dài", "ProductLength"), ("rộng", "ProductWidth"), ("cao", "ProductHeight")))]
    return [f"{name} đang là {got!r}, cần {want!r}" for name, got, want in checks if norm(got) != norm(want)]


def month_tab(tabs: list[tuple[str, str]], day: datetime) -> tuple[str, str]:
    """Tab của tháng: tên tab trong bảng gõ tay nên chỉ dựa vào số tháng ở cuối."""
    hits = []
    for name, gid in tabs:
        m = re.search(r"(?<!\d)(\d{1,2})(?:\.(\d{4}))?\s*$", name)
        if m and int(m.group(1)) == day.month and (not m.group(2) or int(m.group(2)) == day.year):
            hits.append((name, gid))
    if len(hits) != 1:
        raise OrderError(f"Không xác định được tab tháng {day.month}/{day.year}: {[t[0] for t in tabs]}")
    return hits[0]


def sheet_plan(rows: list[list[str]], tracking: str, number: str) -> dict:
    """Tìm dòng trùng và dòng trống kế tiếp. rows gồm cả dòng tiêu đề; số dòng tính từ 1."""
    head = [norm(c) for c in (rows[0] if rows else [])]
    want = {1: "ngày", 2: ("mvđ", "mã vận đơn"), 4: "tên hàng", 5: ("sl", "số lượng"), 6: "sale", 7: "đơn hàng"}
    bad = [i for i, w in want.items() if len(head) <= i or not head[i].startswith(w)]
    if bad:
        raise OrderError(f"Bố cục bảng hàng lẻ đã khác skill, tiêu đề hiện tại: {rows[0] if rows else []}")
    cell = lambda r, i: (r[i] if len(r) > i else "").strip()
    same = [n for n, r in enumerate(rows, 1) if n > 1 and (cell(r, 2) == tracking or (number and norm(cell(r, 7)) == norm(number)))]
    last = max((n for n, r in enumerate(rows, 1) if any(cell(r, i) for i in (2, 4, 5, 6, 7, 8))), default=1)
    # Cột ghi chú cước: tiêu đề khác nhau giữa các bảng nên theo cách dùng thực tế, mặc định cột I như skill
    use = Counter(i for r in rows[1:] for i in range(8, len(r)) if "trả" in norm(cell(r, i)))
    return {"same": same, "row": last + 1, "fee_col": use.most_common(1)[0][0] if use else 8,
            "sales": [n for n, _ in Counter(cell(r, 6) for r in rows[1:] if cell(r, 6)).most_common(30)]}


def sheet_values(day: datetime, tracking: str, item: str, quantity: float, sale: str, number: str, payer: str, fee_col: int) -> list[str]:
    """Các ô từ cột B, đúng thứ tự trong tab."""
    row = [f"{day.day}/{day.month}/{day.year}", tracking, "Viettel", item, f"{quantity:g}", sale, number]
    row += [""] * (fee_col - 8) + [PAYERS[payer][1] if payer else ""]
    row = [re.sub(r"\s+", " ", v).strip() for v in row]
    if any(v[:1] in ("=", "+", "-", "@") for v in row):
        raise OrderError("Nội dung ghi bảng không được bắt đầu bằng = + - @")
    return row


def same_row(row: list[str], values: list[str]) -> list[str]:
    """So dòng đọc lại với nội dung đã ghi (bỏ qua cách hiển thị ngày)."""
    cells = [(row[i] if len(row) > i else "").strip() for i in range(1, 1 + len(values))]
    days = [tuple(int(x) for x in re.findall(r"\d+", v)) for v in (cells[0], values[0])]
    bad = [] if days[0] == days[1] else [f"ngày '{cells[0]}'"]
    return bad + [f"'{got}' thay vì '{want}'" for got, want in zip(cells[1:], values[1:]) if norm(got) != norm(want)]


# ── Google Sheets (bảng mở sẵn quyền sửa theo link) ──────────────────────────
def _get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=25) as r:
        return r.read().decode("utf-8")


def sheet_rows(warehouse: str, day: datetime) -> tuple[str, str, str, list[list[str]]]:
    book = SHEETS.get(day.year, {}).get(warehouse)
    if not book:
        raise OrderError(f"Skill chưa có link bảng hàng lẻ {warehouse} năm {day.year}. Xin link bảng năm mới rồi cập nhật skill")
    page = _get(f"https://docs.google.com/spreadsheets/d/{book}/htmlview")
    tabs = [(html.unescape(json.loads(f'"{n}"')), g) for n, g in re.findall(r'items\.push\(\{name: "((?:[^"\\]|\\.)*)".*?gid: "(\d+)"', page)]
    name, gid = month_tab(tabs, day)
    data = _get(f"https://docs.google.com/spreadsheets/d/{book}/export?format=csv&gid={gid}")
    return book, name.strip(), gid, list(csv.reader(io.StringIO(data)))


def paste_row(book: str, gid: str, row: int, values: list[str], above: str, dry_run: bool = False) -> list[str]:
    """Dán một dòng từ cột B. above là ô cột C ngay trên, phải khớp để chắc chắn đang đứng đúng dòng. dry_run chỉ để kiểm thử: chặn mọi lệnh gửi lên Google, trả nội dung ô đang hiện."""
    so.check_lock("sheet")
    from playwright.sync_api import sync_playwright
    end = chr(ord("B") + len(values) - 1)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        try:
            ctx = b.new_context(viewport={"width": 1500, "height": 900})
            page = ctx.new_page()
            page.goto(f"https://docs.google.com/spreadsheets/d/{book}/edit?gid={gid}#gid={gid}", wait_until="domcontentloaded", timeout=45000)
            box = page.locator("#t-name-box")
            box.wait_for(timeout=30000)
            page.wait_for_timeout(4000)

            def go(ref: str) -> str:
                box.click()
                box.fill(ref)
                box.press("Enter")
                page.wait_for_timeout(500)
                return page.locator("#t-formula-bar-input .cell-input").first.inner_text().strip()

            seen = ""
            for _ in range(8):  # bảng dài tải dần
                seen = go(f"C{row - 1}")
                if norm(seen) == norm(above):
                    break
                page.wait_for_timeout(1000)
            else:
                raise OrderError(f"Ô C{row - 1} trên bảng là '{seen[:60]}', khác dữ liệu vừa đọc '{above[:60]}'. Chưa ghi gì, chạy lại lệnh")
            busy = [f"{c}{row}" for c in "CEFGH" if go(f"{c}{row}")]
            if busy:
                raise OrderError(f"Dòng {row} vừa có người ghi ({', '.join(busy)}), chạy lại lệnh")
            if dry_run:
                ctx.route("**/*", lambda route: route.continue_() if route.request.method == "GET" else route.abort())
            go(f"B{row}:{end}{row}")
            page.evaluate("""t => { const d = new DataTransfer(); d.setData('text/plain', t);
              document.activeElement.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); }""", "\t".join(values))
            page.wait_for_timeout(1500)
            if dry_run:
                return [go(f"{chr(ord('B') + i)}{row}") for i in range(len(values))]
            page.wait_for_timeout(4000)  # chờ Google lưu; kết quả luôn được đọc lại ở add_to_sheet
            return []
        finally:
            b.close()


def add_to_sheet(saved: dict, item: str, sale: str, payer: str) -> dict:
    """Ghi dòng của đơn vào bảng hàng lẻ, không ghi trùng, đọc lại sau khi ghi."""
    day = datetime.now(VN)
    book, tab, gid, rows = sheet_rows(saved["warehouse"].strip().upper(), day)
    plan = sheet_plan(rows, saved["tracking"], saved["number"])
    values = sheet_values(day, saved["tracking"], item, sum(ln["quantity"] for ln in saved["lines"]), sale, saved["number"], payer, plan["fee_col"])
    link = f"https://docs.google.com/spreadsheets/d/{book}/edit#gid={gid}"
    if plan["same"]:
        n = plan["same"][0]
        diff = same_row(rows[n - 1], values) if len(plan["same"]) == 1 else ["mã xuất hiện ở nhiều dòng"]
        return {"done": True, "tab": tab, "rows": plan["same"], "url": link, "already": True, "differences": diff}
    paste_row(book, gid, plan["row"], values, rows[plan["row"] - 2][2])
    for _ in range(6):
        time.sleep(1.5)
        rows = sheet_rows(saved["warehouse"].strip().upper(), day)[3]
        again = sheet_plan(rows, saved["tracking"], saved["number"])["same"]
        if again:
            return {"done": True, "tab": tab, "rows": again, "url": link, "differences": same_row(rows[again[0] - 1], values)}
    raise OrderError(f"Đã dán dòng {plan['row']} tab {tab} nhưng chưa đọc lại được. Mở bảng kiểm tra, chạy lại lệnh sẽ tự dò trùng trước khi ghi", url=link)


# ── AMIS ─────────────────────────────────────────────────────────────────────
def _address(page, order: dict) -> None:
    ship = order.get("_ship") or {}
    if not ship.get("province"):
        return
    so._pick(page, "ShippingCountryID", "Việt Nam", "Việt Nam")
    page.wait_for_timeout(900)
    so._pick(page, "ShippingProvinceID", ship["province"], ship["province"])
    page.wait_for_timeout(1200)
    so._pick(page, "ShippingWardID", ship["ward"], ship["ward"])
    page.wait_for_timeout(800)
    so._fill(page, "ShippingStreet", ship["street"])


def fill_vtp(page, order: dict) -> tuple[dict, dict]:
    order, form = so.fill_form(page, order, layout=LAYOUT_NAME, delivery=THIRD_PARTY, address=_address)
    form.update(page.evaluate("""() => { const s = k => (document.querySelector(`select[key=${k}] + .select2 .select2-selection__rendered`)?.innerText || '')
      .replace('×', '').replace('- Không chọn -', '').trim();
      return { province: s('ShippingProvinceID'), ward: s('ShippingWardID'), street: document.querySelector('[data-pld=ShippingStreet]')?.value.trim() || '' }; }"""))
    return order, form


def fill_again(page, order: dict) -> tuple[dict, dict]:
    """Bản điền lại lúc lưu phải giữ đúng cả ô tỉnh/phường sale đã duyệt."""
    out, form = fill_vtp(page, order)
    lost = [k for k in ("province", "ward", "street") if norm(form[k]) != norm(order["_area"][k])]
    if lost:
        raise OrderError("Ô tỉnh/phường trên form đã khác bản sale duyệt, chưa lưu. Chạy preview lại", changes=lost)
    return out, form


def _number(page, name: str, value: int) -> None:
    box = page.locator(f"[data-pld={name}]").first
    box.click()
    page.keyboard.press("ControlOrMeta+A")
    page.keyboard.type(str(value), delay=20)
    page.keyboard.press("Tab")


def fill_bill(page, order_id: str, plan: dict) -> dict:
    """Điền trang Giao hàng của đơn đã lưu (chưa bấm Lưu), đọc lại những gì đang chọn."""
    so._goto(page, f"{so.BASE}/delivery-order/{order_id}", lambda: page.locator("[data-pld=ProductWeight]"))
    page.wait_for_timeout(2500)
    brand = page.locator(".select-brand").first
    is_vtp = lambda: "Viettel Post" in brand.inner_text() and plan["package"] in brand.inner_text()
    if not is_vtp():
        brand.click()
        page.wait_for_timeout(600)
        page.locator(".mat-menu-panel").get_by_text(plan["package"]).first.click()
        page.wait_for_timeout(2500)
    for name, value in (("ProductWeight", plan["weight_g"]), ("ProductLength", SIZE_CM), ("ProductWidth", SIZE_CM), ("ProductHeight", SIZE_CM)):
        _number(page, name, value)
    # AMIS tự đổi người gửi khi đổi gói (đơn HCM có thể thành kho HN), nên luôn kiểm sau khi chọn gói
    picked = lambda: page.locator("select[data-pld=sender] + .select2 .select2-selection__rendered").inner_text().split(" / ")[0].strip()
    if norm(picked()) != norm(plan["sender"]):
        so._pick(page, "senderID", plan["sender"], plan["sender"])
        page.wait_for_timeout(1500)
    if plan["cod"]:
        _number(page, "MoneyCollection", plan["cod"])
    card = page.locator(".card", has_text=re.compile(rf"{re.escape(plan['service'])}(?!\d)")).first
    try:
        card.wait_for(timeout=15000)
    except Exception:
        raise OrderError("Viettel Post không trả dịch vụ " + plan["service"] + ". Kiểm tra SĐT, tỉnh/phường và địa chỉ trên đơn",
                         page_message=" ".join(t.strip() for t in page.locator(".body-center [class*=error], .body-center [class*=warning]").all_inner_texts() if t.strip())[:300])
    card.click()
    page.wait_for_timeout(500)
    if plan["payer"]:
        side = page.locator(".body-center mat-radio-button", has_text=PAYERS[plan["payer"]][0]).last
        side.click()
    fee = lambda: so.money(re.sub(r"\s+", " ", (re.search(r"Tổng cước\s*([\d.,]+)", page.locator(".wrap-north").first.inner_text()) or ["", ""])[1]))
    last = -1.0
    for _ in range(12):  # cước đổi theo từng ô vừa điền, chờ đứng yên
        page.wait_for_timeout(700)
        now = fee()
        if now and now == last:
            break
        last = now
    got = {"brand_ok": is_vtp(), "sender": picked(), "service_ok": card.locator(".mat-radio-checked").count() == 1,
           "weight_g": so.money(page.locator("[data-pld=ProductWeight]").first.input_value()), "fee": fee(),
           "receiver": page.evaluate("() => [...document.querySelectorAll('.body-center input')].map(e => e.value).find(v => v.split(' / ').length >= 3) || ''")}
    payer_ok = not plan["payer"] or "mat-radio-checked" in (side.get_attribute("class") or "")
    bad = [w for w, ok in (("bên trả cước", payer_ok), ("gói", got["brand_ok"]), ("người gửi", norm(got["sender"]) == norm(plan["sender"])), ("dịch vụ", got["service_ok"]),
                           ("trọng lượng", got["weight_g"] == plan["weight_g"])) if not ok]
    if bad:
        raise OrderError("Trang Giao hàng điền chưa đúng: " + ", ".join(bad), page=got)
    return {**got, "within": (re.search(r"giao hàng:\s*([^\n]+)", card.inner_text()) or ["", ""])[1]}


def create_bill(page, gate, state_dir: str, rec: dict, saved: dict) -> dict:
    """Bước 2. Gửi Viettel Post đúng một lần; chỉ coi là xong khi đơn trên CRM đã có mã vận đơn."""
    plan = rec["plan"]
    shown = fill_bill(page, saved["id"], plan)
    sent, wrong, replies, lost = [], [], [], []

    def last_look(route):
        req = route.request
        if req.method != "POST" or not BILL_URL.search(req.url.split("?")[0]):
            return route.fallback()
        bad = bill_errors(req.post_data_json or {}, plan, saved["number"])
        if bad or sent:
            wrong.extend(bad or ["AMIS gửi lặp"])
            return route.abort()
        sent.append(time.time())
        return route.fallback()

    page.route(BILL_URL, last_look)
    page.on("requestfailed", lambda r: lost.append(r.url) if BILL_URL.search(r.url.split("?")[0]) else None)
    page.on("response", lambda r: replies.append(r) if r.request.method == "POST" and BILL_URL.search(r.url.split("?")[0]) else None)
    rec["ship_started"] = time.time()
    so.write_record(state_dir, rec)
    gate["open"] = True
    page.get_by_role("button", name="Lưu", exact=True).click()
    end = time.time() + 45
    while time.time() < end and not replies and not wrong and not lost:
        page.wait_for_timeout(400)
        if not sent and so._popup_text(page):
            break
        if not sent and time.time() > end - 35:
            break
    dialog = so._popup_text(page)
    reply = {}
    try:
        reply = replies[0].json() if replies else {}
    except Exception:
        pass
    page.wait_for_timeout(1500)
    gate["open"] = False
    refused = isinstance(reply, dict) and reply.get("Success") is False
    if not sent or refused:
        rec.pop("ship_started")
        so.write_record(state_dir, rec)
        why = "; ".join(wrong) or dialog or (json.dumps({k: reply.get(k) for k in ("UserMessage", "SystemMessage", "ValidateInfo", "Data") if reply.get(k)},
                                                        ensure_ascii=False)[:600] if refused else "trang Giao hàng không cho lưu")
        raise OrderError("Chưa tạo vận đơn: " + why, shipment="failed")
    for _ in range(4):
        now = so.read_order(page, saved["id"], LAYOUT_ID)
        if now["tracking"]:
            return {**now, "_fee": shown["fee"], "_within": shown["within"]}
        page.wait_for_timeout(3000)
    raise OrderError("Đã gửi Viettel Post nhưng đơn chưa hiện mã vận đơn. KHÔNG gửi lại; mở đơn, Xem chi tiết vận đơn để kiểm tra", shipment="unclear", dialog=dialog)


def write_code(page, gate, saved: dict) -> dict:
    """Bước 3. Chép Mã vận đơn vào MÃ ĐƠN HÀNG rồi mở lại đối chiếu."""
    if saved["order_code"] == saved["tracking"]:
        return saved
    if saved["order_code"].strip():
        raise OrderError(f"MÃ ĐƠN HÀNG đang là {saved['order_code']}, khác mã vận đơn {saved['tracking']}. Hỏi sale trước khi thay")
    so._goto(page, f"{so.BASE}/edit/{saved['id']}/{LAYOUT_ID}", lambda: page.locator("[data-pld=CustomField2]"))
    page.wait_for_timeout(4500)
    form = so.read_form(page)
    if abs(form["total"] - saved["total"]) > 1 or len(form["lines"]) != len(saved["lines"]):
        raise OrderError("Trang sửa đơn chưa tải đủ dữ liệu, chưa lưu. Chạy lại lệnh")
    so._fill(page, "CustomField2", saved["tracking"])
    replies = []
    page.on("response", lambda r: replies.append(r) if r.request.method == "POST" and so.SAVE_URL.search(r.url.split("?")[0]) else None)
    gate["open"] = True
    page.get_by_role("button", name="Lưu", exact=True).click()
    end = time.time() + 30
    while time.time() < end and not replies and not so._popup_text(page):
        page.wait_for_timeout(400)
    dialog = "" if replies else so._popup_text(page)
    page.wait_for_timeout(1500)
    gate["open"] = False
    now = so.read_order(page, saved["id"], LAYOUT_ID)
    if now["order_code"] != saved["tracking"]:
        raise OrderError("Chưa ghi được MÃ ĐƠN HÀNG" + (f": AMIS hỏi '{dialog}'" if dialog else ""))
    keep = lambda o: (round(o["total"]), sorted((ln["code"], ln["quantity"], round(ln["price_after_tax"])) for ln in o["lines"]))
    if keep(now) != keep(saved):
        raise OrderError("Đã ghi MÃ ĐƠN HÀNG nhưng giá hoặc hàng trên đơn bị đổi. Báo sale kiểm tra đơn", before=keep(saved), after=keep(now))
    return now


# ── Lệnh ─────────────────────────────────────────────────────────────────────
def load_vtp(state_dir: str, preview_id: str, profile: str, now: float) -> dict:
    """Như đơn tiêu chuẩn, nhưng đơn đã lưu thì được làm tiếp các bước sau."""
    try:
        rec = json.loads(so._record_file(state_dir, preview_id).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise OrderError("Không có bản điền thử này, chạy preview lại rồi trình sale")
    if not rec.get("plan"):
        raise OrderError("Bản điền thử này không phải đơn VTP")
    if rec.get("saved"):
        _check_turn(rec, profile)
        return rec
    return so.load_approved(state_dir, preview_id, profile, now)


def _check_turn(rec: dict, profile: str) -> None:
    if rec["profile"] != Path(profile).name:
        raise OrderError("Bản điền thử thuộc phiên CRM của nhân sự khác")
    turn_at = float(os.environ.get("LASAAI_TURN_AT") or 0)
    if not turn_at or rec["created_at"] >= turn_at:
        raise OrderError("Sale chưa xem bản điền thử này. Trình bảng kiểm tra và chờ sale xác nhận ở lượt chat sau")


def _record(args, order: dict, form: dict, plan: dict, dup: list, **more) -> str:
    seed = json.dumps([so.fingerprint(form), {k: form.get(k) for k in ("province", "ward", "street")}, plan, more.get("saved", {}).get("id")],
                      ensure_ascii=False, sort_keys=True)
    rec = {"preview_id": hashlib.sha256(seed.encode()).hexdigest()[:12], "profile": Path(args.profile).name, "created_at": time.time(),
           "order": order, "form": form, "plan": plan, "duplicates": dup, **more}
    return so.new_record(args.state_dir, rec)


def _sheet_sales(warehouse: str) -> dict:
    try:
        _, tab, _, rows = sheet_rows(warehouse, datetime.now(VN))
        return {"tab": tab, "sale_names": sheet_plan(rows, "-", "")["sales"]}
    except Exception as exc:
        return {"error": str(exc)[:200]}


def cmd_preview(args) -> dict:
    try:
        raw = json.loads(sys.stdin.read() if args.order == "-" else Path(args.order).read_text(encoding="utf-8"))
    except ValueError as exc:
        raise OrderError(f"JSON sai: {exc}")
    order = so.check_order(raw, EXTRA)
    ship = check_ship(raw)
    if order["warehouse"] == "KA":
        raise OrderError("Đơn VTP chỉ xuất kho HN hoặc HCM")
    order = {k: v for k, v in order.items() if k not in EXTRA} | {"_ship": ship}
    with so.crm_page(args.profile) as (page, _):
        order, form = fill_vtp(page, order)
        bad = so.check_form(order, form)
        if bad:
            raise OrderError("Form điền chưa đúng yêu cầu: " + "; ".join(bad), form=form)
        dup = so.same_orders(so.find_orders(page, order["customer_code"]), form["customer"], form["total"], form["order_date"])
    plan, ask = ship_plan(ship, form["lines"], order["warehouse"])
    order["_area"] = {k: form[k] for k in ("province", "ward", "street")}
    notes, can_save = so.form_notes(order, form, dup)
    where = address_notes(form)
    out = {"ok": True, "saved": False, "form": form, "shipment": plan, "need_attention": notes + ask + where, "sheet": _sheet_sales(order["warehouse"]),
           "can_save": can_save and not ask and not any(w.startswith(("Thiếu", "Ô tỉnh") if ship.get("province") else ("Thiếu", "Ô tỉnh", "Hai phiên bản")) for w in where)}
    if out["can_save"]:
        out["preview_id"] = _record(args, order, form, plan, [o["number"] for o in dup])
    return out


def cmd_attach(args) -> dict:
    ship = check_ship({"payer": args.payer, "package": args.package, "weight_g": args.weight_g, "cod": args.cod})
    with so.crm_page(args.profile) as (page, _):
        saved = so.read_order(page, args.order_id, LAYOUT_ID)
        if saved["layout_id"] != LAYOUT_ID:
            raise OrderError(f"Đơn {saved['number']} không phải {LAYOUT_NAME}")
        warehouse = saved["warehouse"].strip().upper()
        plan, ask = ship_plan(ship, saved["lines"], warehouse)
        notes, bill = [], None
        if saved["tracking"]:
            ask = []  # đã có vận đơn: chỉ còn chép mã và ghi bảng
        else:
            notes = address_notes(saved)
            if not ask:
                bill = fill_bill(page, args.order_id, plan)
    out = {"ok": True, "saved": True, "order": saved, "shipment": plan if not saved["tracking"] else None, "fee_check": bill,
           "need_attention": ask + notes, "sheet": _sheet_sales(warehouse), "can_save": not ask}
    if not ask:
        form = {**saved, "order_date": saved["date"], "note_sale": "", "note_accounting": ""}
        out["preview_id"] = _record(args, {"customer_code": ""}, form, plan, [], saved={"id": saved["id"], "number": saved["number"]})
    return out


def cmd_save(args) -> dict:
    rec = load_vtp(args.state_dir, args.preview_id, args.profile, time.time())
    if not args.item_text.strip() or not args.sale_name.strip():
        raise OrderError("Thiếu --item-text hoặc --sale-name để ghi bảng hàng lẻ")
    steps = {}
    out = {"ok": False, "saved": bool(rec.get("saved")), "steps": steps}
    step = "1. Đơn AMIS"
    try:
        with so.crm_page(args.profile) as (page, gate):
            fresh = not rec.get("saved")
            if fresh:
                so.submit_order(page, gate, args.state_dir, rec, fill=fill_again)
                out["saved"] = True
            saved = so.read_order(page, rec["saved"]["id"], LAYOUT_ID)
            out["order"] = saved
            if fresh:
                diff = so.check_saved(rec["form"], saved)
                diff += [f"{k} trên đơn đã lưu: {saved[k]}" for k in ("province", "ward", "receiver", "phone") if norm(saved[k]) != norm(rec["form"][k])]
                if diff:
                    raise OrderError("Đơn đã lưu nhưng lệch bản sale duyệt, dừng trước khi tạo vận đơn: " + "; ".join(diff))
            steps[step] = f"xong, {saved['number']}"

            step = "2. Vận đơn"
            if not saved["tracking"]:
                if rec.get("ship_started") and not args.retry_shipment:
                    raise OrderError("Lần gửi Viettel Post trước chưa rõ kết quả và đơn chưa có mã vận đơn. Hỏi sale kiểm tra trên Viettel Post trước", shipment="unclear")
                if sum(ln["quantity"] for ln in saved["lines"]) != rec["plan"]["quantity"]:
                    raise OrderError("Số lượng trên đơn đã khác bản sale duyệt, chạy attach lại")
                saved = create_bill(page, gate, args.state_dir, rec, saved)
                out["fee"], out["within"] = saved.pop("_fee"), saved.pop("_within")
                out["order"] = saved
            steps[step] = f"xong, {saved['tracking']}"

            step = "3. MÃ ĐƠN HÀNG"
            saved = write_code(page, gate, saved)
            out["order"] = saved
            steps[step] = "xong, trùng mã vận đơn"
        step = "4. Bảng hàng lẻ"
        out["sheet"] = add_to_sheet(saved, args.item_text, args.sale_name, rec["plan"]["payer"])
        steps[step] = f"xong, tab {out['sheet']['tab']} dòng {out['sheet']['rows']}"
        out["ok"] = True
    except OrderError as exc:
        steps[step] = f"DỪNG: {exc}"
        out.update(error=str(exc), **{k: v for k, v in exc.extra.items() if k != "saved" or not out["saved"]})
    except Exception as exc:
        steps[step] = f"DỪNG: {str(exc)[:300]}"
        out["error"] = f"Lỗi ở bước {step}: {str(exc)[:300]}"
        if step.startswith("1") and rec.get("save_started") and not rec.get("saved"):
            out["saved"] = "unclear"
        if step.startswith("2") and rec.get("ship_started"):
            out["shipment"] = "unclear"
    if not out["ok"] and out["saved"] is True:
        out["next"] = "Sửa nguyên nhân rồi chạy lại đúng lệnh save này: tự làm tiếp từ bước còn dở, không tạo lại đơn hay vận đơn"
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Lên đơn bán MẪU ĐƠN HÀNG VTP")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = {name: sub.add_parser(name) for name in ("preview", "attach", "save", "orders")}
    for name, s in sp.items():
        s.add_argument("--profile", required=True)
        if name != "orders":
            s.add_argument("--state-dir", required=True)
    sp["preview"].add_argument("--order", required=True, help="File JSON của đơn, hoặc - để đọc stdin")
    sp["attach"].add_argument("--order-id", required=True)
    sp["attach"].add_argument("--payer", choices=sorted(PAYERS))
    sp["attach"].add_argument("--package", choices=[UNDER, OVER])
    sp["attach"].add_argument("--weight-g", type=int)
    sp["attach"].add_argument("--cod", type=int)
    sp["save"].add_argument("--preview-id", required=True)
    sp["save"].add_argument("--item-text", required=True)
    sp["save"].add_argument("--sale-name", required=True)
    sp["save"].add_argument("--retry-shipment", action="store_true")
    sp["orders"].add_argument("--query", required=True)
    args = ap.parse_args()
    try:
        so.check_lock(args.cmd)
        res = {"preview": cmd_preview, "attach": cmd_attach, "save": cmd_save, "orders": so.cmd_orders}[args.cmd](args)
    except OrderError as exc:
        res = {"ok": False, "error": str(exc), **exc.extra}
    except Exception as exc:
        res = {"ok": False, "error": f"Lỗi khi thao tác: {str(exc)[:500]}"}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
