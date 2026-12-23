#!/usr/bin/env python3
"""
🔵 Zalo Web Controller — Điều khiển Zalo Web chạy ngầm (headless)
==================================================================
Dùng Playwright để tự động hóa chat.zalo.me
- Chạy hoàn toàn ngầm, không chiếm màn hình
- Lần đầu: mở browser có giao diện để quét QR đăng nhập
- Lần sau: headless, dùng cookie đã lưu
- Được backend/services/zalo_service.py gọi (async)

Cách dùng:
    python3 zalo_web.py login          # Đăng nhập lần đầu (quét QR)
    python3 zalo_web.py send "K" "xin chào"   # Gửi tin nhắn
    python3 zalo_web.py sendfile "K" "msg" "/path/file.xlsx"
"""

import asyncio
import os
import re
import sys
import time
import unicodedata

# ============================================================
# CONFIG
# ============================================================
ZALO_URL = "https://chat.zalo.me"
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
ZALO_USER_DATA = os.path.join(DATA_DIR, "zalo_browser_data")
SCREENSHOT_DIR = os.path.join(DATA_DIR, "screenshots")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(SCREENSHOT_DIR, exist_ok=True)


HONORIFIC_RE = re.compile(
    r"^(?:anh|chị|chi|em|bạn|ban|cô|co|chú|chu|bác|bac|dì|di|thầy|thay)\s+", re.IGNORECASE
)


def normalize_name(name: str) -> str:
    """Chuẩn hóa Unicode và khoảng trắng để so sánh tên (giữ nguyên hoa/thường)"""
    return " ".join(unicodedata.normalize("NFC", name or "").split())


def match_contact(names: list[str], target: str) -> tuple[int | None, str]:
    """Chọn đúng MỘT liên hệ trùng tên. Trả về (vị trí | None, lý do nếu không chọn được)."""
    want = normalize_name(target)
    if not want:
        return None, "Tên người nhận đang trống"
    norm = [normalize_name(n) for n in names]
    exact = [i for i, n in enumerate(norm) if n == want]
    hits = exact or [i for i, n in enumerate(norm) if n.casefold() == want.casefold()]
    if len(hits) == 1:
        return hits[0], ""
    if hits:
        return None, f"Có {len(hits)} liên hệ cùng tên '{target}', không xác định được người nhận"
    return None, f"Không có liên hệ nào tên đúng là '{target}'"


# ============================================================
# ZALO WEB CONTROLLER
# ============================================================
class ZaloWeb:
    """Điều khiển Zalo Web qua Playwright"""

    def __init__(self):
        self.context = None
        self.page = None
        self._playwright = None
        self.last_error = ""
        self.suggestions: list[str] = []

    async def start(self, headless=True):
        """Khởi tạo browser
        
        Args:
            headless: True = chạy ngầm, False = hiện giao diện (để quét QR)
        """
        from playwright.async_api import async_playwright

        self._playwright = await async_playwright().start()

        # Dùng persistent context để giữ session đăng nhập
        self.context = await self._playwright.chromium.launch_persistent_context(
            user_data_dir=ZALO_USER_DATA,
            headless=headless,
            viewport={"width": 1280, "height": 800},
            locale="vi-VN",
            # Giả lập browser thật để Zalo không block
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
            ignore_default_args=["--enable-automation"],
        )

        # Lấy page đầu tiên hoặc tạo mới
        if self.context.pages:
            self.page = self.context.pages[0]
        else:
            self.page = await self.context.new_page()

        # Ẩn dấu hiệu automation
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        """)

        print("🌐 Browser started" + (" (headless)" if headless else " (visible)"))

    async def stop(self):
        """Đóng browser"""
        if self.context:
            await self.context.close()
        if self._playwright:
            await self._playwright.stop()
        print("🔴 Browser closed")

    # --------------------------------------------------------
    # LOGIN
    # --------------------------------------------------------
    async def login(self):
        """Đăng nhập Zalo Web bằng QR code
        
        Mở browser CÓ giao diện để user quét QR từ điện thoại.
        Sau khi đăng nhập xong, session được lưu tự động.
        """
        await self.start(headless=False)

        print(f"🔗 Mở {ZALO_URL}...")
        await self.page.goto(ZALO_URL, wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(2)

        # Chụp screenshot để xem trạng thái
        ss_path = os.path.join(SCREENSHOT_DIR, "zalo_login.png")
        await self.page.screenshot(path=ss_path)
        print(f"📸 Screenshot: {ss_path}")

        # Kiểm tra đã đăng nhập chưa
        is_logged_in = await self._check_logged_in()

        if is_logged_in:
            print("✅ Đã đăng nhập sẵn! Session được lưu.")
            await self.stop()
            return True

        print("""
╔══════════════════════════════════════════════╗
║  📱 Quét mã QR từ Zalo trên điện thoại      ║
║                                              ║
║  1. Mở Zalo trên điện thoại                 ║
║  2. Vào phần Quét QR (góc trên bên phải)    ║
║  3. Quét mã QR trên màn hình                ║
║                                              ║
║  ⏳ Đang chờ... (timeout 300 giây)           ║
╚══════════════════════════════════════════════╝
        """)

        # Chờ cho đến khi page thay đổi (= đã đăng nhập)
        logged_in = False
        initial_url = self.page.url
        initial_title = await self.page.title()
        print(f"  📌 Initial title: {initial_title}")
        print(f"  📌 Initial URL: {initial_url}")
        
        for i in range(300):  # 300 giây = 5 phút
            await asyncio.sleep(1)
            
            try:
                current_url = self.page.url
                current_title = await self.page.title()
                
                # Debug mỗi 10 giây
                if i % 10 == 0 and i > 0:
                    print(f"  ⏳ {i}s — URL: {current_url} | Title: {current_title}")
                
                # Check 1: URL thay đổi so với ban đầu (redirect đến chat page)
                if current_url != initial_url:
                    print(f"  🔄 URL changed: {current_url}")
                    await asyncio.sleep(3)  # Chờ page load xong
                    logged_in = True
                    break
                
                # Check 2: Title thay đổi
                if current_title != initial_title and current_title:
                    print(f"  🔄 Title changed: {current_title}")
                    await asyncio.sleep(3)
                    logged_in = True
                    break
                
                # Check 3: Text "Đăng nhập qua mã QR" biến mất
                page_text = await self.page.inner_text('body')
                if "Đăng nhập qua mã QR" not in page_text and "Quét mã" not in page_text:
                    print(f"  🔄 QR page gone!")
                    await asyncio.sleep(3)
                    logged_in = True
                    break
                    
            except Exception as e:
                # Page đang navigate/reload = có thể đang login
                if i > 5:
                    print(f"  🔄 Page navigating... ({e})")
                    await asyncio.sleep(5)
                    logged_in = True
                    break

        if logged_in:
            print("✅ Đăng nhập thành công! Session đã được lưu tự động.")
        else:
            print("⏰ Timeout — chưa quét QR. Chạy lại: python3 zalo_web.py login")

        await asyncio.sleep(2)
        ss_path = os.path.join(SCREENSHOT_DIR, "zalo_logged_in.png")
        await self.page.screenshot(path=ss_path)
        print(f"📸 Screenshot: {ss_path}")

        await self.stop()
        return True

    async def _check_logged_in(self) -> bool:
        """Kiểm tra đã đăng nhập Zalo Web chưa"""
        try:
            # Tìm các element chỉ có khi đã đăng nhập
            search_box = await self.page.query_selector(
                '#contact-search-input, [data-id="search-input"], input[placeholder*="Tìm kiếm"]'
            )
            if search_box:
                return True

            # Tìm sidebar conversation list
            chat_list = await self.page.query_selector(
                '#conversation-list-panel, [data-id="conversation-list"]'
            )
            if chat_list:
                return True

            return False
        except:
            return False

    # --------------------------------------------------------
    # SEARCH & SEND
    # --------------------------------------------------------
    async def ensure_ready(self):
        """Đảm bảo browser đang chạy và đã đăng nhập"""
        if not self.page or self.page.is_closed():
            await self.start(headless=True)
            await self.page.goto(ZALO_URL, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(3)

            if not await self._check_logged_in():
                print("❌ Chưa đăng nhập! Chạy: python3 zalo_web.py login")
                return False

        return True

    async def search_contact(self, name: str) -> bool:
        """Tìm và mở chat với liên hệ/nhóm
        
        Args:
            name: Tên liên hệ hoặc nhóm cần tìm
            
        Returns:
            True nếu tìm thấy và mở được chat
        """
        if not await self.ensure_ready():
            return False

        print(f"🔍 Tìm kiếm: {name}")

        # Tìm search box
        search_selectors = [
            '#contact-search-input',
            'input[placeholder*="Tìm kiếm"]',
            'input[placeholder*="Search"]',
            '[data-id="search-input"] input',
            'input[type="text"][class*="search"]',
        ]

        search_box = None
        for sel in search_selectors:
            search_box = await self.page.query_selector(sel)
            if search_box:
                print(f"  📍 Tìm thấy search box: {sel}")
                break

        if not search_box:
            # Fallback: thử click vào khu vực search bar
            print("  ⚠️ Không tìm thấy search box, thử chụp screenshot...")
            ss_path = os.path.join(SCREENSHOT_DIR, "zalo_no_searchbox.png")
            await self.page.screenshot(path=ss_path)
            print(f"  📸 Screenshot: {ss_path}")
            
            # Thử tìm bằng cách khác
            all_inputs = await self.page.query_selector_all('input')
            for i, inp in enumerate(all_inputs):
                placeholder = await inp.get_attribute('placeholder') or ''
                input_type = await inp.get_attribute('type') or ''
                print(f"  Input {i}: type={input_type}, placeholder={placeholder}")
                if 'tìm' in placeholder.lower() or 'search' in placeholder.lower():
                    search_box = inp
                    break

        if not search_box:
            print("  ❌ Không tìm thấy search box!")
            return False

        self.last_error = ""
        self.suggestions = []

        items = await self._search_results(search_box, name)
        idx, reason = match_contact([n for n, _ in items], name)
        if idx is None:
            # Không đoán: chỉ gợi ý tên gần giống để người dùng tự chọn
            names = [n for n, _ in items]
            stripped = HONORIFIC_RE.sub("", name).strip()
            if not names and stripped and stripped != name:
                names = [n for n, _ in await self._search_results(search_box, stripped)]
            self.last_error = reason
            self.suggestions = list(dict.fromkeys(names))[:6]
            print(f"  ❌ {reason}")
            return False

        contact, name_el = items[idx]
        parent_conv = await name_el.evaluate_handle(
            "el => el.closest('.conv-item.conv-rel') || el"
        )
        await parent_conv.click()

        if not await self._opened_chat_is(contact):
            self.last_error = f"Không xác nhận được khung chat đang mở là '{contact}'"
            print(f"  ❌ {self.last_error}")
            return False

        print(f"  ✅ Đã mở đúng chat: {contact}")
        return True

    async def _search_results(self, search_box, query: str) -> list:
        """Gõ tìm kiếm, trả về [(tên, element)] trong mục Liên hệ (bỏ kết quả Tin nhắn/File)"""
        await search_box.click()
        await search_box.fill("")
        await self.page.keyboard.type(query, delay=50)
        await asyncio.sleep(1.5)  # Chờ kết quả load

        # Mục "Tin nhắn (n)" nằm dưới mục "Liên hệ (n)": chỉ lấy tên nằm phía trên nó
        limit = await self.page.evaluate("""
            () => {
                for (const el of document.querySelectorAll('div, span, p')) {
                    if (/^(Tin nhắn|File) \\([0-9+]+\\)$/.test((el.innerText || '').trim())) {
                        return el.getBoundingClientRect().top;
                    }
                }
                return null;
            }
        """)
        results = []
        for el in await self.page.query_selector_all('.conv-item-title__name'):
            box = await el.bounding_box()
            if not box or (limit is not None and box["y"] >= limit):
                continue
            text = normalize_name(await el.inner_text())
            if text:
                results.append((text, el))
        print(f"  📋 {len(results)} liên hệ cho '{query}'")
        return results

    async def _opened_chat_is(self, contact: str, timeout: float = 6.0) -> bool:
        """Tên ở đầu khung chat (bên phải danh sách) phải trùng người nhận"""
        want = normalize_name(contact)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            texts = await self.page.evaluate("""
                () => Array.from(document.querySelectorAll('div, span, p, h1, h2, h3'))
                    .filter(el => {
                        const r = el.getBoundingClientRect();
                        return r.width > 0 && r.left >= 410 && r.top >= 0 && r.bottom <= 110;
                    })
                    .map(el => el.innerText || '')
            """)
            if any(normalize_name(t) == want for t in texts):
                return True
            await asyncio.sleep(0.3)
        return False

    async def send_message(self, text: str) -> bool:
        """Gửi tin nhắn vào chat đang mở
        
        Args:
            text: Nội dung tin nhắn
            
        Returns:
            True nếu gửi thành công
        """
        print(f"💬 Gửi tin nhắn: {text}")

        # Tìm ô nhập tin nhắn
        msg_selectors = [
            '#chat-input div[contenteditable="true"]',
            '[data-id="chat-input"] [contenteditable="true"]',
            'div[contenteditable="true"][class*="chat"]',
            '#editable-message-text',
            'div[contenteditable="true"]',
        ]

        msg_box = None
        msg_sel = None
        for sel in msg_selectors:
            msg_box = await self.page.query_selector(sel)
            if msg_box:
                msg_sel = sel
                print(f"  📍 Tìm thấy message box: {sel}")
                break

        if not msg_box:
            print("  ❌ Không tìm thấy ô nhập tin nhắn!")
            # Chụp screenshot debug
            ss_path = os.path.join(SCREENSHOT_DIR, "zalo_no_msgbox.png")
            await self.page.screenshot(path=ss_path)
            print(f"  📸 Screenshot: {ss_path}")
            return False

        # Click vào ô nhập
        await msg_box.click()
        await asyncio.sleep(0.2)
        # Ô nhập trống có thể vẫn chứa chữ placeholder
        empty_text = (await msg_box.inner_text()).strip()

        # Gõ nội dung. Xuống dòng bằng Shift+Enter vì Enter sẽ gửi ngay
        for i, line in enumerate(text.splitlines()):
            if i:
                await self.page.keyboard.press("Shift+Enter")
            await self.page.keyboard.type(line, delay=30)
        await asyncio.sleep(0.3)

        if (await msg_box.inner_text()).strip() == empty_text:
            self.last_error = "Không nhập được nội dung vào ô tin nhắn"
            print(f"  ❌ {self.last_error}")
            return False

        # Enter để gửi: gửi xong thì ô nhập phải trống.
        # Zalo thay ô nhập bằng phần tử mới sau khi gửi, nên phải tìm lại mỗi lần kiểm tra.
        await self.page.keyboard.press("Enter")
        for _ in range(10):
            await asyncio.sleep(0.3)
            current = await self.page.query_selector(msg_sel)
            if current and (await current.inner_text()).strip() in ("", empty_text):
                print("  ✅ Đã gửi tin nhắn!")
                return True

        self.last_error = "Không xác nhận được tin nhắn đã gửi"
        print(f"  ❌ {self.last_error}")
        return False

    async def send_file(self, filepath: str) -> bool:
        """Gửi file đính kèm vào chat đang mở
        
        Zalo Web flow:
        1. Click toolbar item Photo/Attach (index 1) → trigger file chooser
        2. Set file → popup "Gửi dưới dạng file" hiện ra
        3. Click "Tiếp tục gửi"
        """
        abs_path = os.path.abspath(filepath)
        if not os.path.exists(abs_path):
            print(f"  ❌ File không tồn tại: {abs_path}")
            return False

        print(f"📎 Gửi file: {abs_path}")

        # Tìm toolbar items
        items = await self.page.query_selector_all('.chat-box-toolbar-item')
        if len(items) < 2:
            print("  ❌ Không tìm thấy toolbar!")
            return False

        # Click toolbar item [1] (Photo icon - cũng trigger file chooser cho non-image files)
        # Hoặc [2] (Attach icon) - thử cả 2
        for try_idx in [1, 2]:
            if try_idx >= len(items):
                continue
            file_chosen = False
            try:
                async with self.page.expect_file_chooser(timeout=2000) as fc_info:
                    await items[try_idx].click()
                file_chooser = await fc_info.value
                print(f"  📂 File chooser triggered (toolbar[{try_idx}])")
                
                # Set file
                file_chosen = True
                await file_chooser.set_files(abs_path)
                await asyncio.sleep(2)
                
                return await self._confirm_file_dialog(os.path.basename(abs_path))

            except Exception as e:
                print(f"  ⚠️ toolbar[{try_idx}]: {e}")
                await self.page.keyboard.press('Escape')
                await asyncio.sleep(0.3)
                if file_chosen:
                    # File đã được chọn, có thể đã gửi: không thử lại để tránh gửi trùng
                    self.last_error = "Không xác nhận được file đã gửi"
                    return False

        self.last_error = "Không mở được hộp chọn file"
        print(f"  ❌ {self.last_error}")
        return False

    async def _confirm_file_dialog(self, filename: str) -> bool:
        """Bấm nút gửi (nếu Zalo hỏi) rồi chờ tên file xuất hiện trong khung chat"""
        labels = ['Tiếp tục gửi', 'Gửi', 'Send']

        async def find_send_button():
            for btn in await self.page.query_selector_all('[class*="btn"], button, [role="button"]'):
                try:
                    if (await btn.inner_text()).strip() in labels and await btn.is_visible():
                        return btn
                except Exception:
                    continue
            return None

        btn = await find_send_button()
        if btn:
            await btn.click()

        for _ in range(30):
            await asyncio.sleep(0.5)
            if await find_send_button():
                continue  # Hộp thoại vẫn mở = chưa gửi
            found = await self.page.evaluate("""
                (name) => Array.from(document.querySelectorAll('div, span'))
                    .some(el => {
                        const r = el.getBoundingClientRect();
                        return r.width > 0 && r.left >= 410 && r.top >= 100 &&
                            (el.textContent || '').replace(/\\s+/g, '').includes(name);
                    })
            """, "".join(filename.split()))
            if found:
                print("  ✅ File đã xuất hiện trong khung chat")
                return True

        self.last_error = "Không xác nhận được file đã gửi"
        print(f"  ❌ {self.last_error}")
        return False

    async def send_to_contact(self, contact_name: str, message: str = None, file_path: str = None):
        """Flow hoàn chỉnh: Tìm liên hệ → Gửi tin nhắn → Đính kèm file
        
        Args:
            contact_name: Tên liên hệ/nhóm
            message: Nội dung tin nhắn (optional)
            file_path: Đường dẫn file đính kèm (optional)
        """
        print(f"\n{'='*50}")
        print(f"🔵 Zalo Web — Gửi tin nhắn cho: {contact_name}")
        print(f"{'='*50}")

        # Đảm bảo browser sẵn sàng
        if not await self.ensure_ready():
            return False

        # Tìm và mở chat
        found = await self.search_contact(contact_name)
        if not found:
            print(f"❌ {self.last_error or 'Không tìm thấy: ' + contact_name}")
            if self.suggestions:
                print(f"   Tên gần giống: {', '.join(self.suggestions)}")
            return False

        # Gửi tin nhắn
        if message and not await self.send_message(message):
            return False

        # Gửi file
        if file_path and not await self.send_file(file_path):
            return False

        print(f"\n✅ Hoàn tất gửi cho {contact_name}!")
        return True


# ============================================================
# CLI
# ============================================================
async def main():
    if len(sys.argv) < 2:
        print("""
🔵 Zalo Web Controller (Playwright Headless)
=============================================
Cách dùng:
  python3 zalo_web.py login                         # Đăng nhập (quét QR)
  python3 zalo_web.py check                         # Kiểm tra đã đăng nhập chưa
  python3 zalo_web.py send "Tên" "Tin nhắn"         # Gửi tin nhắn
  python3 zalo_web.py sendfile "Tên" "Msg" "file"   # Gửi file
        """)
        return

    action = sys.argv[1]
    zalo = ZaloWeb()

    try:
        if action == "login":
            await zalo.login()

        elif action == "check":
            await zalo.start(headless=True)
            await zalo.page.goto(ZALO_URL, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(3)
            logged_in = await zalo._check_logged_in()
            if logged_in:
                print("✅ Đã đăng nhập Zalo Web!")
            else:
                print("❌ Chưa đăng nhập. Chạy: python3 zalo_web.py login")
            # Screenshot
            ss_path = os.path.join(SCREENSHOT_DIR, "zalo_check.png")
            await zalo.page.screenshot(path=ss_path)
            print(f"📸 Screenshot: {ss_path}")
            await zalo.stop()

        elif action == "send" and len(sys.argv) >= 4:
            name = sys.argv[2]
            msg = sys.argv[3]
            await zalo.start(headless=True)
            await zalo.page.goto(ZALO_URL, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(3)
            await zalo.send_to_contact(name, message=msg)
            await zalo.stop()

        elif action == "sendfile" and len(sys.argv) >= 5:
            name = sys.argv[2]
            msg = sys.argv[3]
            filepath = sys.argv[4]
            await zalo.start(headless=True)
            await zalo.page.goto(ZALO_URL, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(3)
            await zalo.send_to_contact(name, message=msg, file_path=filepath)
            await zalo.stop()

        else:
            print("❌ Tham số không hợp lệ. Chạy không tham số để xem hướng dẫn.")

    except Exception as e:
        print(f"❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()
        # Screenshot lỗi
        try:
            ss_path = os.path.join(SCREENSHOT_DIR, "zalo_error.png")
            await zalo.page.screenshot(path=ss_path)
            print(f"📸 Error screenshot: {ss_path}")
        except:
            pass
        await zalo.stop()


if __name__ == "__main__":
    asyncio.run(main())
