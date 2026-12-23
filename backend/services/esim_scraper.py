"""LASAAI Backend — Headless Playwright Admin Product Scraper"""

import asyncio
import json
import re

from backend.config import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    COOKIE_FILE,
    DATA_DIR,
    LOGIN_URL,
    PRODUCTS_URL,
)

BROWSER_STATE = {
    "_pw": None,
    "browser": None,
    "context": None,
    "page": None,
    "logged_in": False,
    "lock": asyncio.Lock(),
}


async def ensure_browser():
    from playwright.async_api import async_playwright

    if BROWSER_STATE["browser"] is None:
        pw = await async_playwright().start()
        BROWSER_STATE["_pw"] = pw
        BROWSER_STATE["browser"] = await pw.chromium.launch(headless=True)

        storage = None
        if COOKIE_FILE.exists():
            try:
                storage = json.loads(COOKIE_FILE.read_text(encoding="utf-8"))
            except Exception:
                storage = None

        BROWSER_STATE["context"] = await BROWSER_STATE["browser"].new_context(
            storage_state=storage,
            viewport={"width": 1400, "height": 900},
            locale="vi-VN",
        )
        BROWSER_STATE["page"] = await BROWSER_STATE["context"].new_page()

        if storage:
            await BROWSER_STATE["page"].goto(PRODUCTS_URL, wait_until="networkidle", timeout=15000)
            BROWSER_STATE["logged_in"] = "login" not in BROWSER_STATE["page"].url.lower()

    return BROWSER_STATE["page"]


async def close_browser():
    if BROWSER_STATE.get("browser"):
        await BROWSER_STATE["browser"].close()
    if BROWSER_STATE.get("_pw"):
        await BROWSER_STATE["_pw"].stop()
    BROWSER_STATE["browser"] = None
    BROWSER_STATE["_pw"] = None
    BROWSER_STATE["logged_in"] = False


async def login_admin(page) -> bool:
    if BROWSER_STATE.get("logged_in"):
        return True

    await page.goto(LOGIN_URL, wait_until="networkidle", timeout=15000)
    await asyncio.sleep(1)

    for sel in ['input[name="email"]', 'input[type="email"]', "#email"]:
        try:
            el = await page.wait_for_selector(sel, timeout=2000)
            if el:
                await el.fill(ADMIN_EMAIL)
                break
        except Exception:
            continue

    for sel in ['input[name="password"]', 'input[type="password"]', "#password"]:
        try:
            el = await page.wait_for_selector(sel, timeout=2000)
            if el:
                await el.fill(ADMIN_PASSWORD)
                break
        except Exception:
            continue

    for sel in [
        'button[type="submit"]',
        'input[type="submit"]',
        'button:has-text("Đăng nhập")',
        'button:has-text("Login")',
    ]:
        try:
            btn = await page.wait_for_selector(sel, timeout=2000)
            if btn:
                await btn.click()
                break
        except Exception:
            continue

    await page.wait_for_load_state("networkidle", timeout=15000)
    await asyncio.sleep(1)

    if "login" not in page.url.lower():
        BROWSER_STATE["logged_in"] = True
        storage = await BROWSER_STATE["context"].storage_state()
        COOKIE_FILE.write_text(json.dumps(storage, ensure_ascii=False), encoding="utf-8")
        return True
    return False


async def search_products_admin(page, query: str):
    search_url = f"{PRODUCTS_URL}?q={query}"
    await page.goto(search_url, wait_until="networkidle", timeout=15000)
    await asyncio.sleep(1)

    ss_path = str(DATA_DIR / "search_result.png")
    await page.screenshot(path=ss_path, full_page=False)

    products = await page.evaluate(
        """
        (query) => {
            const rows = document.querySelectorAll('table tbody tr');
            const q = query.toLowerCase();
            return Array.from(rows)
                .map((row, idx) => {
                    const cells = row.querySelectorAll('td');
                    const nameCell = cells[1];
                    const productName = nameCell
                        ? (nameCell.querySelector('strong')?.textContent?.trim() || nameCell.textContent.trim())
                        : '';
                    const links = row.querySelectorAll('a[href*="edit"], a[href*="esim-products/"]');
                    const editLink = links.length > 0 ? links[0].href : null;
                    return {
                        index: idx + 1,
                        productName: productName,
                        cells: Array.from(cells).map(c => c.textContent.trim()),
                        editLink: editLink,
                    };
                })
                .filter(p => p.productName.toLowerCase().includes(q));
        }
        """,
        query,
    )
    return products, ss_path


async def get_product_detail(page, edit_url: str, target_days=None, target_data_gb=None):
    await page.goto(edit_url, wait_until="networkidle", timeout=15000)
    await asyncio.sleep(1)

    detail = await page.evaluate(
        """
        () => {
            const data = {};
            document.querySelectorAll('input, select, textarea').forEach(el => {
                const name = el.name || el.id || '';
                if (name && !name.startsWith('_') && !name.startsWith('variants')) {
                    if (el.type === 'checkbox') {
                        data[name] = el.checked;
                    } else if (el.tagName === 'SELECT') {
                        const opt = el.options[el.selectedIndex];
                        data[name] = opt ? opt.text.trim() : el.value;
                        data[name + '_value'] = el.value;
                    } else {
                        data[name] = el.value;
                    }
                }
            });

            const variantRows = document.querySelectorAll('#variants-table tbody .variant-row');
            const variants = [];

            variantRows.forEach(row => {
                const selects = row.querySelectorAll('select');
                const inputs = row.querySelectorAll('input');

                const daySelect = selects[0];
                const dataSelect = selects[1];

                const dayText = daySelect ? daySelect.options[daySelect.selectedIndex]?.text?.trim() : '';
                const dataText = dataSelect ? dataSelect.options[dataSelect.selectedIndex]?.text?.trim() : '';

                let price = '', currency = '', sku = '', tsimId = '';
                let isActive = false;

                inputs.forEach(inp => {
                    const n = inp.name || '';
                    if (n.includes('[price]')) price = inp.value;
                    else if (n.includes('[currency]')) currency = inp.value;
                    else if (n.includes('[sku]')) sku = inp.value;
                    else if (n.includes('[tsim_channel_dataplan_id]')) tsimId = inp.value;
                    else if (n.includes('[is_active]') && inp.type === 'checkbox') isActive = inp.checked;
                });

                variants.push({
                    day_text: dayText,
                    data_text: dataText,
                    price: price,
                    currency: currency,
                    sku: sku,
                    tsim_id: tsimId,
                    is_active: isActive,
                });
            });

            data._variants = variants;
            data._url = window.location.href;
            return data;
        }
        """
    )

    if target_days or target_data_gb:
        filtered = []
        for v in detail.get("_variants", []):
            day_match = True
            data_match = True

            if target_days:
                day_text = v.get("day_text", "").lower()
                day_nums = re.findall(r"(\d+)", day_text)
                day_match = (int(day_nums[0]) == int(target_days)) if day_nums else False

            if target_data_gb and target_data_gb != "unlimited":
                data_text = v.get("data_text", "").lower()
                gb_nums = re.findall(r"(\d+)\s*gb", data_text)
                data_match = (int(gb_nums[0]) == int(target_data_gb)) if gb_nums else False

            if target_data_gb == "unlimited":
                data_text = v.get("data_text", "").lower()
                data_match = "unlimited" in data_text or "không giới hạn" in data_text

            if day_match and data_match:
                filtered.append(v)

        detail["_variants"] = filtered
        detail["_filter_applied"] = (
            f"{target_days} ngày, {target_data_gb}GB" if target_data_gb else f"{target_days} ngày"
        )

    return detail
