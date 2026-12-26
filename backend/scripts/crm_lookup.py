#!/usr/bin/env python3
"""LASAAI — Công cụ tra cứu AMIS CRM chạy ngầm (Headless) theo phiên riêng của từng nhân viên.

Hỗ trợ cả gọi CLI lẫn import trực tiếp từ `bhld_service.py`:
  python3 crm_lookup.py customer  --profile /path/to/user_X --query "A Chi Son"
  python3 crm_lookup.py product   --profile /path/to/user_X --query "JG_CO_09"
  python3 crm_lookup.py inventory --profile /path/to/user_X --query "JG_CO_09" [--warehouse "HN"]
"""

import argparse
import os
import json
import re
import sys
import time
from pathlib import Path
from typing import Optional

VIEWPORT_W = 1366
VIEWPORT_H = 860
DEFAULT_WAREHOUSES = [
    "Tất cả kho",
    "HCM - Kho HCM",
    "HN - Kho HN",
    "KA - Kho Kỳ Anh",
]


def _is_logged_in(url: str) -> bool:
    u = (url or "").lower()
    return (
        "amisapp.misa.vn/crm" in u
        and "login" not in u
        and "misaid" not in u
        and "id.misa.vn" not in u
    )


def _normalize_warehouse_list(warehouse: Optional[str]) -> list[str]:
    if not warehouse or not warehouse.strip():
        return list(DEFAULT_WAREHOUSES)
    w = warehouse.strip().lower()
    picked = ["Tất cả kho"]
    if any(k in w for k in ("hcm", "hồ chí minh", "ho chi minh", "sài gòn", "sai gon")):
        picked.append("HCM - Kho HCM")
    if any(k in w for k in ("hn", "hà nội", "ha noi")):
        picked.append("HN - Kho HN")
    if any(k in w for k in ("ka", "kỳ anh", "ky anh")):
        picked.append("KA - Kho Kỳ Anh")
    if any(k in w for k in ("tp", "hà tĩnh", "ha tinh")):
        picked.append("TP - Kho Thành phố Hà Tĩnh")
    if len(picked) == 1:
        # Không khớp tên tắt -> tra cả 3 kho chính để không sót
        return list(DEFAULT_WAREHOUSES)
    return picked


def _find_visible_table_input(page, selectors: list[str]):
    """Tìm ô tìm kiếm bảng nằm thực sự trong viewport (loại bỏ topbar y<=60 và popup ngoài màn hình)."""
    for sel in selectors:
        locs = page.locator(sel)
        try:
            cnt = locs.count()
        except Exception:
            continue
        for i in range(cnt):
            cand = locs.nth(i)
            try:
                if not cand.is_visible():
                    continue
                cls = (cand.get_attribute("class") or "").lower()
                if "misa-notify-newfeature" in cls or "disabled" in cls:
                    continue
                box = cand.bounding_box()
                if not box:
                    continue
                x, y, w, h = box.get("x", -1), box.get("y", -1), box.get("width", 0), box.get("height", 0)
                if 0 <= x < VIEWPORT_W - 20 and 60 < y < VIEWPORT_H - 20 and w >= 60 and h >= 18:
                    return cand
            except Exception:
                continue
    return None


_GRID_TEXT_JS = """() => Array.from(document.querySelectorAll('table tbody tr, [role="row"]'))
    .map(r => (r.innerText || '').trim()).filter(Boolean).join('\\n')"""
_GRID_EMPTY = "Không có bản ghi nào"


def _is_grid_response(resp, query: str) -> bool:
    """Phản hồi bảng (`.../Account/Grid`, `.../Product/Grid`) của đúng từ khóa vừa gõ."""
    try:
        if resp.request.method != "POST" or not resp.url.split("?")[0].endswith("/Grid"):
            return False
        body = (resp.request.post_data or "").casefold()
        return any(q.casefold() in body for q in (query, json.dumps(query, ensure_ascii=False)[1:-1], json.dumps(query)[1:-1]))
    except Exception:
        return False


def _run_grid_search(page, selectors: list[str], query: str) -> bool:
    """Gõ từ khóa và chờ đúng kết quả của nó. False = chưa tìm được (trang chậm, không có phản hồi)."""
    deadline = time.time() + 20
    target = None
    while time.time() < deadline:
        # Chờ cả bảng ban đầu để kết quả tải trang không đè lên kết quả tìm
        target = _find_visible_table_input(page, selectors)
        if target and page.evaluate(_GRID_TEXT_JS):
            break
        page.wait_for_timeout(200)
    if not target:
        return False
    try:
        before = page.evaluate(_GRID_TEXT_JS)
        target.click(timeout=8000)
        target.fill("")
        target.press_sequentially(query, delay=20)
        with page.expect_response(lambda r: _is_grid_response(r, query), timeout=15000) as info:
            target.press("Enter")
        if not info.value.ok:
            return False
    except Exception:
        return False
    # Có phản hồi rồi, chờ bảng vẽ xong: nội dung đổi và đứng yên (tối đa 3s nếu kết quả trùng bảng cũ)
    end = time.time() + 3
    last = None
    while time.time() < end:
        page.wait_for_timeout(300)
        cur = page.evaluate(_GRID_TEXT_JS)
        if cur and cur == last and (cur != before or _GRID_EMPTY in cur):
            break
        last = cur
    return True


def _search_on_page(page, kind: str, query: str) -> dict:
    if kind == "customer":
        selectors = [
            'input[placeholder="Tìm kiếm thông minh"]',
            'input.crm-ai-search-input',
            'input[placeholder*="khách hàng" i]',
            'input[placeholder*="Tìm kiếm" i]',
        ]
    else:
        selectors = [
            'input[placeholder*="Mã hàng hóa" i]',
            'input[placeholder*="Tên hàng hóa" i]',
            'input[placeholder*="Tìm kiếm" i]',
        ]

    # Không tìm được thì phải báo lỗi: "0 dòng" chỉ được trả khi CRM thật sự đã tìm và không có
    if not _run_grid_search(page, selectors, query):
        page.reload(wait_until="domcontentloaded", timeout=30000)
        if not _run_grid_search(page, selectors, query):
            return {"ok": False, "kind": kind, "query": query, "searched": False, "headers": [], "rows": [],
                    "error": "CRM tải chậm nên CHƯA tìm được từ khóa này. Đây không phải là không có dữ liệu, hãy chạy lại lệnh."}

    extracted = page.evaluate(
        """() => {
            const headers = Array.from(
                document.querySelectorAll('table thead th, .ms-th-title, [role="columnheader"], .grid-header-cell')
            )
                .map(el => (el.innerText || '').trim().replace(/\\s+/g, ' '))
                .filter(Boolean);
            const rows = [];
            const trs = document.querySelectorAll('table tbody tr, [role="row"]');
            for (const tr of Array.from(trs).slice(0, 15)) {
                const cells = Array.from(tr.querySelectorAll('td, [role="gridcell"]'))
                    .map(td => (td.innerText || '').trim().replace(/\\s+/g, ' '))
                    .filter(t => t !== '');
                if (cells.length >= 2) rows.push(cells);
            }
            return { url: location.href, headers, rows };
        }"""
    )

    return {
        "ok": True,
        "kind": kind,
        "query": query,
        "searched": True,
        "headers": extracted.get("headers", []),
        "rows": extracted.get("rows", []),
        **({"note": "CRM tìm theo cụm chữ liền nhau. Trước khi kết luận khách chưa có, tìm lại bằng tên riêng "
                    "(bỏ Công ty, Cổ phần, TNHH...) hoặc MST."}
           if kind == "customer" and not extracted.get("rows") else {}),
    }


def _read_inventory_dialog_table(dlg) -> tuple[list[str], list[list[str]]]:
    data = dlg.evaluate(
        """(el) => {
            const headers = Array.from(el.querySelectorAll('table thead th, .ms-th-title, [role="columnheader"]'))
                .map(th => (th.innerText || '').trim().replace(/\\s+/g, ' '))
                .filter(Boolean);
            const rows = [];
            for (const tr of Array.from(el.querySelectorAll('table tbody tr')).slice(0, 500)) {
                const cells = Array.from(tr.querySelectorAll('td'))
                    .map(td => (td.innerText || '').trim().replace(/\\s+/g, ' '))
                    .filter(t => t !== '');
                if (cells.length >= 2) rows.push(cells);
            }
            return { headers, rows };
        }"""
    )
    return data.get("headers", []), data.get("rows", [])


def _table_snapshot(dlg) -> str:
    try:
        return dlg.locator("table tbody").first.inner_text(timeout=1500)
    except Exception:
        return ""


LEDGER_API = "Stock/productLedger/Paging"


def _full_ledger_page(route, request) -> None:
    """Hộp Tra cứu hàng tồn kho chỉ lấy 10 dòng/trang: nâng PageSize để bảng hiện đủ mọi mã khớp từ khoá."""
    try:
        body = json.loads(request.post_data or "{}")
        if int(body.get("PageSize") or 0) < 500:
            body["PageSize"] = 500
            return route.continue_(post_data=json.dumps(body))
    except Exception:
        pass
    route.continue_()


def _wait_table_settled(page, dlg, before: str, min_ms: int = 300, max_ms: int = 5000) -> None:
    """Dự phòng khi không bắt được API: chờ bảng đổi nội dung, tối đa max_ms."""
    page.wait_for_timeout(min_ms)
    waited = min_ms
    while waited < max_ms and _table_snapshot(dlg) == before:
        page.wait_for_timeout(200)
        waited += 250


def _dom_codes(dlg) -> list[str]:
    try:
        return dlg.evaluate(
            "(el) => Array.from(el.querySelectorAll('table tbody tr')).map(tr => {"
            " const td = Array.from(tr.querySelectorAll('td')).map(x => (x.innerText||'').trim()).filter(Boolean);"
            " return td[0] || ''; }).filter(Boolean)"
        )
    except Exception:
        return []


def _do_and_wait_ledger(page, dlg, action) -> bool:
    """Làm thao tác (tìm kiếm/đổi kho), chờ API tồn kho trả về, rồi chờ đến khi bảng hiện ĐÚNG các mã API trả.
    Trả False nếu bảng không khớp dữ liệu mới (không dùng số của lần trước)."""
    try:
        with page.expect_response(lambda r: LEDGER_API in r.url, timeout=10000) as info:
            action()
        data = info.value.json().get("Data") or []
        want = [str(x.get("ProductCode") or "") for x in data]
    except Exception:
        before = _table_snapshot(dlg)
        _wait_table_settled(page, dlg, before)
        return False
    for _ in range(40):  # tối đa ~6 giây
        if _dom_codes(dlg) == want:
            page.wait_for_timeout(100)
            return True
        page.wait_for_timeout(150)
    return False


def _wh_pattern(label: str) -> "re.Pattern[str]":
    # AMIS có thể ghi "HCM - Kho HCM" hoặc "HCM – Kho HCM": chấp nhận mọi loại gạch và khoảng trắng.
    parts = [re.escape(x.strip()) for x in re.split(r"\s*[-–—]\s*", label)]
    return re.compile(r"\s*[-–—]\s*".join(parts), re.I)


def _is_selected(combo_text: str, warehouse_label: str) -> bool:
    # Sau khi chọn, AMIS chỉ hiện phần sau gạch ("Kho HCM") thay vì cả "HCM - Kho HCM".
    t = " ".join(combo_text.split()).casefold()
    short = re.split(r"\s*[-–—]\s*", warehouse_label, maxsplit=1)[-1]
    return bool(_wh_pattern(warehouse_label).fullmatch(t)) or t == " ".join(short.split()).casefold()


def _select_inventory_warehouse(page, dlg, warehouse_label: str) -> bool:
    pat = _wh_pattern(warehouse_label)
    try:
        combo = dlg.locator("span.select2-selection--single").first
        if _is_selected(combo.inner_text() or "", warehouse_label):
            return True
        combo.click(timeout=5000)
        opt = page.locator(".select2-results__option", has_text=pat).first
        opt.wait_for(state="visible", timeout=3000)
        opt.scroll_into_view_if_needed(timeout=2000)
        box = opt.bounding_box()
        # Bấm theo toạ độ: Locator.click bị treo với các lựa chọn từ dòng thứ 4 của select2 trên AMIS
        fresh = _do_and_wait_ledger(page, dlg, lambda: page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2))
        # Chỉ đọc số khi đúng kho đang chọn VÀ bảng đã hiện dữ liệu mới của kho đó
        return fresh and _is_selected(combo.inner_text() or "", warehouse_label)
    except Exception:
        _close_dropdown(page, dlg)
    return False


def _num(v: str) -> int:
    t = re.sub(r"[^\d\-]", "", (v or "").split(",")[0])  # "2.240" -> 2240
    try:
        return int(t)
    except ValueError:
        return 0


def _available_by_code(rows: list[list[str]]) -> dict[str, int]:
    # Cột cuối là "SL có thể đặt" (thứ tự cột: Mã, Tên, Loại, ĐVT, Tồn, Đã đặt chưa giao, Có thể đặt)
    return {r[0]: _num(r[-1]) for r in rows if r}


def _close_dropdown(page, dlg) -> None:
    # KHÔNG bấm Escape: Escape đóng luôn hộp thoại Tra cứu hàng tồn kho. Bấm lại hộp chọn để thu danh sách.
    try:
        if page.locator(".select2-results__option").first.is_visible(timeout=200):
            dlg.locator("span.select2-selection--single").first.click(timeout=2000)
    except Exception:
        pass


def _warehouse_options(page, dlg) -> list[str]:
    try:
        dlg.locator("span.select2-selection--single").first.click(timeout=5000)
        page.locator(".select2-results__option").first.wait_for(state="visible", timeout=3000)
        opts = [" ".join(t.split()) for t in page.locator(".select2-results__option").all_inner_texts()]
        _close_dropdown(page, dlg)
        return [o for o in opts if o]
    except Exception:
        _close_dropdown(page, dlg)
        return []


def _locate_other_warehouses(page, dlg, by_warehouse: dict, failed: list[str]) -> tuple[dict, dict]:
    """Theo skill: khi Tất cả kho có nhiều hơn các kho đã đọc, mở từng kho còn lại để chỉ ra hàng nằm ở đâu.
    Dừng khi đã giải thích hết phần chênh lệch. Chỉ giữ các dòng có SL có thể đặt khác 0."""
    total = _available_by_code(by_warehouse.get("Tất cả kho") or [])
    read = [w for w in by_warehouse if w != "Tất cả kho"]
    remain = {c: q - sum(_available_by_code(by_warehouse[w]).get(c, 0) for w in read) for c, q in total.items()}
    remain = {c: q for c, q in remain.items() if q > 0}
    others: dict[str, list[list[str]]] = {}
    if not remain:
        return others, {}
    done = {_wh_pattern(w).pattern for w in by_warehouse}
    for wh in _warehouse_options(page, dlg):
        if not remain:
            break
        if wh == "Tất cả kho" or any(re.fullmatch(p, wh, re.I) for p in done):
            continue
        if not _select_inventory_warehouse(page, dlg, wh):
            failed.append(wh)
            continue
        _, rows = _read_inventory_dialog_table(dlg)
        avail = _available_by_code(rows)
        hit = [r for r in rows if r and avail.get(r[0], 0) != 0 and r[0] in total]
        if hit:
            others[wh] = hit
            for c in list(remain):
                remain[c] -= max(0, avail.get(c, 0))
                if remain[c] <= 0:
                    del remain[c]
    return others, remain


def _lookup_inventory_on_page(
    page,
    queries: list[str],
    warehouses: Optional[list[str]] = None,
    locate_others: bool = False,
) -> list[dict]:
    """Mở hộp thoại 'Tra cứu hàng tồn kho' trên topbar AMIS CRM và đọc SL có thể đặt theo từng kho."""
    if not queries:
        return []
    wh_list = warehouses or list(DEFAULT_WAREHOUSES)

    # Mở hộp thoại Tra cứu hàng tồn kho nếu chưa mở
    dlg = page.locator("mat-dialog-container").first
    dialog_open = False
    try:
        dialog_open = dlg.is_visible(timeout=800)
    except Exception:
        dialog_open = False

    if not dialog_open:
        trigger = page.locator("div.stock.fuction-header, div.stock[class*='header']").first
        trigger.click(timeout=8000)
        page.wait_for_timeout(2000)
        dlg = page.locator("mat-dialog-container").first
        dlg.wait_for(state="visible", timeout=8000)

    results: list[dict] = []
    inp = dlg.locator('input[placeholder="Tìm kiếm hàng hóa"]').first
    # AMIS lưu kho chọn cuối làm mặc định của tài khoản (saveWarehouse=true): ghi nhớ để trả lại sau khi tra.
    try:
        original_wh = " ".join((dlg.locator("span.select2-selection--single").first.inner_text() or "").split())
    except Exception:
        original_wh = ""

    for q in queries:
        q_clean = q.strip()
        if not q_clean:
            continue

        # Luôn reset về Tất cả kho trước khi gõ từ khóa mới
        _select_inventory_warehouse(page, dlg, "Tất cả kho")

        inp.click(timeout=6000)
        inp.fill("")
        inp.press_sequentially(q_clean, delay=20)
        if not _do_and_wait_ledger(page, dlg, lambda: inp.press("Enter")):
            _do_and_wait_ledger(page, dlg, lambda: inp.press("Enter"))  # thử lại một lần

        headers: list[str] = []
        by_warehouse: dict[str, list[list[str]]] = {}
        failed: list[str] = []

        for wh in wh_list:
            if wh != "Tất cả kho":
                ok_sel = _select_inventory_warehouse(page, dlg, wh)
                if not ok_sel:
                    by_warehouse[wh] = []
                    failed.append(wh)
                    continue
            h, rows = _read_inventory_dialog_table(dlg)
            if h and not headers:
                headers = h
            by_warehouse[wh] = rows

        others, unlocated = (
            _locate_other_warehouses(page, dlg, by_warehouse, failed) if locate_others else ({}, {})
        )
        results.append(
            {
                "ok": True,
                "kind": "inventory",
                "query": q_clean,
                "checked_at": time.strftime("%d/%m/%Y %H:%M"),
                "headers": headers
                or [
                    "Mã hàng hóa",
                    "Tên hàng hóa",
                    "Loại hàng hóa",
                    "Đơn vị tính",
                    "Số lượng tồn",
                    "SL đã đặt chưa giao",
                    "SL có thể đặt",
                ],
                "by_warehouse": by_warehouse,
                # Kho khác đang giữ phần chênh lệch giữa "Tất cả kho" và các kho đã đọc
                "other_warehouses": others,
                # Phần chênh lệch chưa tìm ra kho (theo mã hàng)
                "unlocated": unlocated,
                # Kho không chọn được: KHÔNG phải hết hàng, cần tra lại
                "warehouse_errors": failed,
            }
        )

    if original_wh:
        try:
            label = next((o for o in _warehouse_options(page, dlg) if _is_selected(original_wh, o)), original_wh)
            _select_inventory_warehouse(page, dlg, label)
        except Exception:
            pass
    return results


PROCESS_VIEW_URL = "https://amisapp.misa.vn/process/execute/view/1060"  # AMIS Quy trình – LASA BP Nhập khẩu (theo skill)
_EMPTY_MARKERS = ("Không có dữ liệu", "Không tìm thấy lượt chạy nào", "Chưa có lượt chạy nào")


def _lookup_process_on_page(page, queries: list[str]) -> dict:
    """Mục 3.1 của skill: mở AMIS Quy trình – LASA BP Nhập khẩu và tìm lượt chạy theo số lô/tiêu đề."""
    out = {"url": PROCESS_VIEW_URL, "checked_at": time.strftime("%d/%m/%Y %H:%M"), "view_empty": None, "searches": []}
    try:
        page.goto(PROCESS_VIEW_URL, wait_until="domcontentloaded", timeout=30000)
        box = page.get_by_placeholder("Tìm kiếm theo ID, tiêu đề lượt chạy").first
        box.wait_for(state="visible", timeout=15000)
        page.wait_for_timeout(1500)
        main = page.locator("body")
        text = main.inner_text()
        out["view_empty"] = any(m in text for m in _EMPTY_MARKERS)
        for q in queries:
            box.fill(q)
            try:
                with page.expect_response(lambda r: "ProcessExecution" in r.url, timeout=8000):
                    box.press("Enter")
            except Exception:
                pass
            page.wait_for_timeout(800)
            body = main.inner_text()
            empty = any(m in body for m in _EMPTY_MARKERS)
            # Bỏ phần menu trái cố định, giữ phần danh sách lượt chạy sau thanh tìm kiếm
            tail = body.split("Gom nhóm", 1)[-1].strip()
            out["searches"].append({"query": q, "found": not empty, "list_text": "" if empty else tail[:1500]})
        if out["view_empty"] and not any(x["found"] for x in out["searches"]):
            out["note"] = "Tài khoản AMIS của nhân sự không thấy lượt chạy nào trong view LASA - BP Nhập khẩu (có thể chưa được chia sẻ quyền)."
    except Exception as exc:
        out["error"] = f"Không mở được AMIS Quy trình: {exc}"
    return out


def batch_lookup_crm(
    profile_dir: str,
    customer_queries: list[str],
    product_queries: list[str],
    inventory_queries: Optional[list[str]] = None,
    warehouse: Optional[str] = None,
    locate_others: bool = False,
    process_queries: Optional[list[str]] = None,
) -> dict:
    """Mở 1 phiên Headless duy nhất trên profile của nhân sự để tra Khách hàng, Hàng hóa & Tồn kho."""
    pdir = Path(profile_dir)
    if not pdir.exists():
        return {"ok": False, "error": "Chưa có phiên đăng nhập AMIS CRM cho nhân sự này."}

    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return {"ok": False, "error": f"Thiếu Playwright: {exc}"}

    customers: list[dict] = []
    products: list[dict] = []
    inventory: list[dict] = []
    wh_list = _normalize_warehouse_list(warehouse)

    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                user_data_dir=str(pdir),
                headless=True,
                viewport={"width": VIEWPORT_W, "height": VIEWPORT_H},
                args=["--disable-blink-features=AutomationControlled"],
            )
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.route(f"**/{LEDGER_API}**", _full_ledger_page)

            if customer_queries:
                page.goto("https://amisapp.misa.vn/crm/account", wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(3500)
                if not _is_logged_in(page.url):
                    ctx.close()
                    return {
                        "ok": False,
                        "need_login": True,
                        "error": "Phiên AMIS CRM đã hết hạn hoặc chưa đăng nhập. Nhân sự cần bấm 'Kết nối CRM' trên WebApp.",
                    }
                for q in customer_queries:
                    if q.strip():
                        customers.append(_search_on_page(page, "customer", q.strip()))

            if product_queries:
                page.goto("https://amisapp.misa.vn/crm/product/list", wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(3500)
                if not _is_logged_in(page.url):
                    ctx.close()
                    return {
                        "ok": False,
                        "need_login": True,
                        "error": "Phiên AMIS CRM đã hết hạn hoặc chưa đăng nhập. Nhân sự cần bấm 'Kết nối CRM' trên WebApp.",
                    }
                for q in product_queries:
                    if q.strip():
                        products.append(_search_on_page(page, "product", q.strip()))

            # Tự động tra cứu tồn kho (SL có thể đặt theo kho) ngay trong cùng phiên
            inv_targets = inventory_queries if inventory_queries is not None else product_queries[:4]
            if inv_targets:
                if not _is_logged_in(page.url):
                    page.goto("https://amisapp.misa.vn/crm/product/list", wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_timeout(3500)
                    if not _is_logged_in(page.url):
                        ctx.close()
                        return {
                            "ok": False,
                            "need_login": True,
                            "error": "Phiên AMIS CRM đã hết hạn hoặc chưa đăng nhập. Nhân sự cần bấm 'Kết nối CRM' trên WebApp.",
                        }
                inventory = _lookup_inventory_on_page(page, inv_targets, wh_list, locate_others)

            process = _lookup_process_on_page(page, process_queries) if process_queries else None

            ctx.close()
            return {
                "ok": True,
                "checked_at": time.strftime("%d/%m/%Y %H:%M"),
                "customers": customers,
                "products": products,
                "inventory": inventory,
                **({"process": process} if process else {}),
            }
    except Exception as exc:
        return {"ok": False, "error": f"Lỗi khi tra AMIS CRM: {exc}"}


def lookup_crm(kind: str, profile_dir: str, query: str, warehouse: Optional[str] = None, locate_others: bool = False) -> dict:
    if kind == "customer":
        res = batch_lookup_crm(profile_dir, [query], [], inventory_queries=[])
        if not res.get("ok"):
            return res
        return res["customers"][0] if res["customers"] else {"ok": True, "kind": kind, "query": query, "rows": []}
    if kind == "process":
        res = batch_lookup_crm(profile_dir, [], [], inventory_queries=[], process_queries=[query])
        return dict(res.get("process") or {}, ok=res.get("ok", False), error=res.get("error")) if res.get("ok") else res
    if kind == "inventory":
        res = batch_lookup_crm(profile_dir, [], [], inventory_queries=[query], warehouse=warehouse, locate_others=locate_others)
        if not res.get("ok"):
            return res
        return res["inventory"][0] if res["inventory"] else {"ok": True, "kind": kind, "query": query, "by_warehouse": {}}
    res = batch_lookup_crm(profile_dir, [], [query], inventory_queries=[])
    if not res.get("ok"):
        return res
    return res["products"][0] if res["products"] else {"ok": True, "kind": kind, "query": query, "rows": []}


def main() -> None:
    parser = argparse.ArgumentParser(description="Tra cứu AMIS CRM chạy ngầm cho LASAAI")
    parser.add_argument("kind", choices=["customer", "product", "inventory", "process"])
    parser.add_argument("--profile", required=True, help="Thư mục profile phiên AMIS CRM của nhân sự")
    parser.add_argument("--query", required=True, help="Từ khóa tìm kiếm (tên KH, MST, mã SP...)")
    parser.add_argument("--warehouse", default="", help="Kho cần lọc (vd: HCM, HN, KA). Để trống = tra 3 kho chính")
    parser.add_argument("--locate-others", action="store_true",
                        help="Khi Tất cả kho nhiều hơn các kho đã đọc, mở từng kho còn lại để chỉ ra hàng nằm ở đâu")
    args = parser.parse_args()

    # Một profile trình duyệt chỉ mở được một lần: các lệnh chạy cùng lúc phải xếp hàng
    lock_fh = None
    try:
        import fcntl
        lock_fh = open(os.path.join(args.profile, ".crm_lookup.lock"), "w")
        fcntl.flock(lock_fh, fcntl.LOCK_EX)
    except (ImportError, OSError):
        pass
    try:
        res = lookup_crm(args.kind, args.profile, args.query, warehouse=args.warehouse or None, locate_others=args.locate_others)
    finally:
        if lock_fh:
            lock_fh.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
