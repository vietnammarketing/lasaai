"""LASAAI Backend — Headless Zalo Web Service Wrapper"""

import asyncio
import sys
from backend.config import ROOT_DIR
from backend.schemas import ZaloSendResponse

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Profile trình duyệt Zalo chỉ mở được một lần tại một thời điểm
_zalo_lock = asyncio.Lock()


def default_zalo_message(search_query: str, bg_code: str) -> str:
    return f"Chào bạn, em gửi báo giá eSIM {search_query.title()} ạ! 📋\nMã BG: {bg_code}"


async def send_quotation_via_zalo(
    contact: str, filepath: str, message: str, skip_message: bool = False
) -> ZaloSendResponse:
    """Gửi báo giá sau khi người dùng đã xác nhận. Dừng ngay ở bước đầu tiên không chắc chắn."""
    from zalo_web import ZaloWeb

    res = ZaloSendResponse(message_sent=skip_message)
    async with _zalo_lock:
        zalo = ZaloWeb()
        try:
            await zalo.start(headless=True)
            await zalo.page.goto("https://chat.zalo.me", wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(3)

            if not await zalo._check_logged_in():
                res.error = "Zalo Web chưa đăng nhập. Chạy: python3 zalo_web.py login"
                return res

            if not await zalo.search_contact(contact):
                res.error = zalo.last_error or f"Không tìm thấy liên hệ '{contact}' trên Zalo"
                res.suggestions = zalo.suggestions
                return res

            if not skip_message:
                res.message_sent = await zalo.send_message(message)
                if not res.message_sent:
                    res.error = (
                        f"{zalo.last_error or 'Không gửi được tin nhắn'}. "
                        "Kiểm tra trên Zalo trước khi gửi lại."
                    )
                    return res

            res.file_sent = await zalo.send_file(filepath)
            if not res.file_sent:
                res.error = (
                    f"{zalo.last_error or 'Không gửi được file'}. "
                    "Kiểm tra trên Zalo trước khi gửi lại."
                )
        except Exception as err:
            res.error = f"Lỗi Zalo: {err}. Kiểm tra trên Zalo trước khi gửi lại."
        finally:
            try:
                await zalo.stop()
            except Exception:
                pass
    res.sent = res.message_sent and res.file_sent
    return res
