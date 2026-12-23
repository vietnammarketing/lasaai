"""LASAAI — Quản lý phiên đăng nhập AMIS CRM chạy ngầm 100% (Headless) theo từng nhân sự.

Kiến trúc chuẩn cho Server nhiều người dùng (WebApp + Mobile App):
- KHÔNG mở cửa sổ trình duyệt trên máy chủ (`headless=True` 100%).
- Mỗi nhân sự có thư mục phiên độc lập `data/crm_profiles/user_<id>/`.
- Nhân sự nhập Email/SĐT & Mật khẩu AMIS CRM ngay trên giao diện WebApp:
  + Mật khẩu chỉ dùng 1 lần để xác thực trực tiếp với MISA ID, TUYỆT ĐỐI KHÔNG lưu vào DB/disk.
  + Nếu MISA yêu cầu mã OTP (2FA), hệ thống chuyển sang trạng thái `need_otp` để nhân sự
    nhập mã OTP ngay trên WebApp.
  + Nếu gặp CAPTCHA, dừng lại và báo rõ (không vượt CAPTCHA).
  + Sau khi đăng nhập thành công, cookie & session được giữ trong `user_<id>/` cho các lần sau.
"""

import json
import logging
import os
import queue
import sys
import shutil
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from backend.config import CRM_PROFILES_DIR

AMIS_CRM_URL = "https://amisapp.misa.vn/crm/account"
log = logging.getLogger("lasaai.crm_login")
_OTP_SELECTORS = [
    'input[name*="otp" i]',
    'input[name*="code" i]',
    'input[placeholder*="OTP" i]',
    'input[placeholder*="mã xác" i]',
    'input[autocomplete="one-time-code"]',
    'input[maxlength="6"]',
    'input[maxlength="1"]',
]


def _has_display() -> bool:
    """Máy chủ Linux không có X server thì không mở được cửa sổ trình duyệt."""
    return sys.platform in ("darwin", "win32") or bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))


def _set_state(uid: int, step: str, message: str) -> None:
    _login_states[uid] = {"step": step, "message": message}
    log.warning("CRM login user_%s: %s – %s", uid, step, message)


def _snap(page, uid: int, tag: str) -> str:
    """Lưu ảnh + mô tả trang ở từng bước đăng nhập (chỉ giữ lượt gần nhất) để biết dừng ở đâu."""
    try:
        d = user_crm_profile_dir(uid) / "login_debug"
        d.mkdir(parents=True, exist_ok=True)
        info = page.evaluate(
            """() => ({
                url: location.href,
                title: document.title,
                text: (document.body ? document.body.innerText : '').replace(/\\s+/g, ' ').trim().slice(0, 400),
                inputs: Array.from(document.querySelectorAll('input')).filter(e => e.offsetParent !== null)
                    .map(e => ({type: e.type, name: e.name, ph: e.placeholder, ml: e.maxLength})),
                buttons: Array.from(document.querySelectorAll('button')).filter(e => e.offsetParent !== null)
                    .map(e => (e.innerText || '').trim()).filter(Boolean).slice(0, 12),
            })"""
        )
        page.screenshot(path=str(d / f"{tag}.png"))
        (d / f"{tag}.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
        log.warning("CRM login user_%s [%s] %s | %s | inputs=%s | buttons=%s", uid, tag, info.get("url"),
                    info.get("text", "")[:160], info.get("inputs"), info.get("buttons"))
        return f"{info.get('url')} – {info.get('text', '')[:160]}"
    except Exception as exc:  # chỉ phục vụ chẩn đoán, không làm hỏng luồng đăng nhập
        log.warning("CRM login user_%s [%s] không chụp được trang: %s", uid, tag, exc)
        return ""


def _fill_otp(page, code: str) -> bool:
    """Điền OTP cho cả kiểu một ô và kiểu nhiều ô (mỗi ô một chữ số)."""
    code = code.strip()
    boxes = page.locator('input[maxlength="1"]:visible')
    try:
        n = boxes.count()
    except Exception:
        n = 0
    if n >= len(code) > 1:
        boxes.nth(0).click()
        page.keyboard.type(code, delay=80)
        return True
    otp_input = _find_first_visible(page, _OTP_SELECTORS, timeout_ms=5000)
    if not otp_input:
        return False
    otp_input.click()
    otp_input.fill("")
    otp_input.press_sequentially(code, delay=60)
    return True


def _wait_crm(page, uid: int, seconds: int, tag: str) -> tuple[bool, str]:
    """Chờ vào được CRM; nếu MISA đã rời trang đăng nhập nhưng chưa vào /crm thì mở thẳng CRM một lần."""
    start = time.time()
    reopened = False
    while time.time() - start < seconds:
        url = (page.url or "").lower()
        if _is_crm_logged_in_url(url):
            page.wait_for_timeout(2000)
            if _is_crm_logged_in_url(page.url):
                return True, ""
        err_txt = _extract_error_text(page)
        if err_txt and len(err_txt) > 3:
            return False, err_txt
        on_login = any(k in url for k in ("login", "misaid", "id.misa.vn"))
        if not reopened and "misa.vn" in url and not on_login and time.time() - start > 6:
            reopened = True
            _snap(page, uid, f"{tag}_truoc_mo_crm")
            try:
                page.goto(AMIS_CRM_URL, wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(2500)
            except Exception:
                pass
            continue
        time.sleep(1.0)
    return False, ""
_login_threads: dict[int, threading.Thread] = {}
_login_states: dict[int, dict] = {}
_otp_queues: dict[int, "queue.Queue[str]"] = {}
_profile_locks_guard = threading.Lock()
_profile_locks: dict[int, threading.Lock] = {}
_keepalive_stop = threading.Event()
_keepalive_thread: Optional[threading.Thread] = None


def get_profile_lock(user_id: int) -> threading.Lock:
    uid = int(user_id)
    with _profile_locks_guard:
        lk = _profile_locks.get(uid)
        if lk is None:
            lk = threading.Lock()
            _profile_locks[uid] = lk
        return lk


def user_crm_profile_dir(user_id: int) -> Path:
    return CRM_PROFILES_DIR / f"user_{int(user_id)}"


def _meta_file(user_id: int) -> Path:
    return user_crm_profile_dir(user_id) / "crm_session_meta.json"


def _read_meta(user_id: int) -> dict:
    mf = _meta_file(user_id)
    if not mf.exists():
        return {}
    try:
        return json.loads(mf.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _write_meta(user_id: int, data: dict) -> None:
    d = user_crm_profile_dir(user_id)
    d.mkdir(parents=True, exist_ok=True)
    _meta_file(user_id).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _is_crm_logged_in_url(url: str) -> bool:
    u = (url or "").lower()
    return (
        "amisapp.misa.vn/crm" in u
        and "login" not in u
        and "misaid" not in u
        and "id.misa.vn" not in u
    )


def get_crm_status(user: dict) -> dict:
    uid = int(user.get("id") or 0)
    profile_dir = user_crm_profile_dir(uid)
    meta = _read_meta(uid)
    live = _login_states.get(uid, {})
    t = _login_threads.get(uid)
    in_progress = bool(t and t.is_alive())
    connected = bool(meta.get("connected")) and profile_dir.exists()

    step = live.get("step", "idle")
    if not in_progress and step in ("logging_in", "need_otp"):
        step = "connected" if connected else "error"

    refreshed = meta.get("last_refreshed_at") or meta.get("last_login_at", "")
    default_msg = (
        f"Đã kết nối AMIS CRM (tự giữ phiên • làm mới {refreshed})"
        if connected
        else (
            "Phiên AMIS CRM đã hết hạn — bấm 'Quản lý phiên CRM' để kết nối lại."
            if meta.get("expired")
            else "Chưa kết nối AMIS CRM cá nhân."
        )
    )
    return {
        "user_id": uid,
        "full_name": user.get("full_name", ""),
        "department": user.get("department", ""),
        "crm_account": meta.get("crm_account") or user.get("crm_account") or user.get("email", ""),
        "connected": connected,
        "login_in_progress": in_progress,
        "step": step,  # idle | logging_in | need_otp | connected | error
        "last_login_at": meta.get("last_login_at", ""),
        "last_refreshed_at": meta.get("last_refreshed_at", ""),
        "profile_dir": str(profile_dir),
        "message": live.get("message") or default_msg,
    }


def _find_first_visible(page, selectors: list[str], timeout_ms: int = 4000):
    deadline = time.time() + timeout_ms / 1000.0
    while time.time() < deadline:
        for sel in selectors:
            try:
                loc = page.locator(sel).first
                if loc.count() > 0 and loc.is_visible():
                    return loc
            except Exception:
                continue
        time.sleep(0.25)
    return None


def _page_has_captcha(page) -> bool:
    """Chỉ báo CAPTCHA khi có hộp thoại xác minh thực sự đang hiển thị (bỏ qua badge reCAPTCHA v3 ẩn)."""
    try:
        return bool(
            page.evaluate(
                """() => {
                    const isVis = (el) => {
                        if (!el) return false;
                        const st = window.getComputedStyle(el);
                        if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity || '1') < 0.1) return false;
                        const r = el.getBoundingClientRect();
                        return r.width > 120 && r.height > 60;
                    };
                    // Bỏ qua badge reCAPTCHA v3 nhỏ ở góc màn hình (.grecaptcha-badge)
                    const frames = Array.from(document.querySelectorAll('iframe[src*="recaptcha"], iframe[src*="hcaptcha"], iframe[src*="turnstile"]'));
                    for (const f of frames) {
                        if (f.closest('.grecaptcha-badge')) continue;
                        const src = (f.getAttribute('src') || '').toLowerCase();
                        if ((src.includes('bframe') || src.includes('anchor') || src.includes('hcaptcha') || src.includes('turnstile')) && isVis(f)) {
                            return true;
                        }
                    }
                    const txt = (document.body ? document.body.innerText : '').toLowerCase();
                    return txt.includes('tôi không phải là người máy') || txt.includes('verify you are human');
                }"""
            )
        )
    except Exception:
        return False


def _extract_error_text(page) -> str:
    try:
        err = page.evaluate(
            """() => {
                const sels = ['.error-message', '.text-danger', '.mess-error', '.ms-error', '[role="alert"]', '.error-text', '.invalid-feedback'];
                for (const s of sels) {
                    const el = document.querySelector(s);
                    if (el && el.innerText && el.innerText.trim()) return el.innerText.trim();
                }
                return '';
            }"""
        )
        return (err or "").strip()
    except Exception:
        return ""


def _run_headless_login(user: dict, crm_username: str, crm_password: str) -> None:
    uid = int(user.get("id") or 0)
    profile_dir = user_crm_profile_dir(uid)
    profile_dir.mkdir(parents=True, exist_ok=True)
    otp_q: "queue.Queue[str]" = queue.Queue()
    _otp_queues[uid] = otp_q

    _set_state(uid, "logging_in", "Đang kết nối ngầm tới MISA AMIS CRM...")

    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        _set_state(uid, "error", f"Máy chủ thiếu Playwright: {exc}")
        return

    logged_in = False
    final_url = ""
    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                user_data_dir=str(profile_dir),
                headless=True,
                viewport={"width": 1280, "height": 840},
                args=["--disable-blink-features=AutomationControlled"],
            )
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(AMIS_CRM_URL, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(2500)

            # Kiểm tra nếu phiên cũ đã còn hạn sẵn
            if _is_crm_logged_in_url(page.url):
                logged_in = True
                final_url = page.url
            else:
                if _page_has_captcha(page):
                    _set_state(uid, "error", "MISA ID đang yêu cầu xác minh CAPTCHA. Vui lòng thử lại sau hoặc dùng MISA AMIS Open API.")
                    ctx.close()
                    return

                # Tìm ô nhập Email / SĐT đăng nhập MISA ID
                user_input = _find_first_visible(
                    page,
                    [
                        'input[name="Username"]',
                        'input[name="username"]',
                        'input[name="email"]',
                        'input[type="email"]',
                        'input[placeholder*="Email"]',
                        'input[placeholder*="điện thoại"]',
                        'input[placeholder*="tài khoản"]',
                        'input[type="text"]',
                    ],
                    timeout_ms=10000,
                )
                if not user_input:
                    _set_state(uid, "error", "Không tìm thấy ô nhập tài khoản trên trang đăng nhập MISA AMIS.")
                    ctx.close()
                    return

                user_input.fill(crm_username)

                # Tìm ô mật khẩu (hỗ trợ cả form 1 bước lẫn 2 bước)
                pass_input = _find_first_visible(page, ['input[type="password"]'], timeout_ms=2500)
                if not pass_input:
                    next_btn = _find_first_visible(
                        page,
                        [
                            'button[type="submit"]',
                            'button:has-text("Tiếp tục")',
                            'button:has-text("Đăng nhập")',
                            'input[type="submit"]',
                        ],
                        timeout_ms=3000,
                    )
                    if next_btn:
                        next_btn.click()
                        page.wait_for_timeout(1500)
                    pass_input = _find_first_visible(page, ['input[type="password"]'], timeout_ms=8000)

                if not pass_input:
                    err_txt = _extract_error_text(page)
                    _login_states[uid] = {
                        "step": "error",
                        "message": err_txt or "Không tìm thấy ô nhập mật khẩu MISA AMIS.",
                    }
                    ctx.close()
                    return

                pass_input.fill(crm_password)

                submit_btn = _find_first_visible(
                    page,
                    [
                        'button[type="submit"]',
                        'button:has-text("Đăng nhập")',
                        'input[type="submit"]',
                    ],
                    timeout_ms=4000,
                )
                if submit_btn:
                    submit_btn.click()
                else:
                    pass_input.press("Enter")
                page.wait_for_timeout(1500)
                _snap(page, uid, "2_sau_khi_bam_dang_nhap")

                _set_state(uid, "logging_in", "Đang xác thực tài khoản AMIS CRM với MISA ID...")

                # Chờ phản hồi sau khi bấm Đăng nhập (vào CRM, hoặc hỏi OTP, hoặc báo lỗi)
                wait_deadline = time.time() + 25
                need_otp = False
                while time.time() < wait_deadline:
                    if _is_crm_logged_in_url(page.url):
                        page.wait_for_timeout(2000)
                        if _is_crm_logged_in_url(page.url):
                            logged_in = True
                            final_url = page.url
                            break
                    if _page_has_captcha(page):
                        _set_state(uid, "error", "MISA ID yêu cầu xác minh CAPTCHA nên phiên tự động đã dừng lại.")
                        ctx.close()
                        return
                    err_txt = _extract_error_text(page)
                    if err_txt and len(err_txt) > 3:
                        _set_state(uid, "error", f"MISA ID báo lỗi: {err_txt}")
                        ctx.close()
                        return
                    # Kiểm tra có bước nhập mã OTP / xác thực 2 lớp không
                    otp_input = _find_first_visible(page, _OTP_SELECTORS, timeout_ms=500)
                    if otp_input:
                        need_otp = True
                        break
                    time.sleep(1.0)
                if not need_otp and not logged_in:
                    # MISA có thể dừng ở trang trung gian ngoài /crm: mở thẳng CRM rồi kiểm tra lại
                    ok, err_txt = _wait_crm(page, uid, 20, "2b")
                    if ok:
                        logged_in = True
                        final_url = page.url
                    elif err_txt:
                        _set_state(uid, "error", f"MISA ID báo lỗi: {err_txt}")
                        ctx.close()
                        return

                # Xử lý bước nhập OTP nếu MISA yêu cầu xác thực 2 lớp
                if need_otp and not logged_in:
                    _set_state(uid, "need_otp", "MISA ID yêu cầu mã xác thực OTP (2 lớp). Hãy nhập mã 6 số vào ô bên dưới.")
                    try:
                        otp_code = otp_q.get(timeout=180)  # Chờ nhân sự nhập OTP tối đa 3 phút
                    except queue.Empty:
                        _set_state(uid, "error", "Hết thời gian chờ nhập mã OTP (3 phút). Vui lòng bấm kết nối lại.")
                        ctx.close()
                        return

                    _set_state(uid, "logging_in", "Đang xác nhận mã OTP với MISA ID...")
                    _snap(page, uid, "3_trang_otp")
                    if not _fill_otp(page, otp_code):
                        where = _snap(page, uid, "3_khong_thay_o_otp")
                        _set_state(uid, "error", f"Không tìm thấy ô nhập OTP trên trang MISA. Trang hiện tại: {where}")
                        ctx.close()
                        return
                    page.wait_for_timeout(800)
                    if "login" in (page.url or "").lower() or "misaid" in (page.url or "").lower():
                        confirm_btn = _find_first_visible(
                            page,
                            [
                                'button[type="submit"]',
                                'button:has-text("Xác nhận")',
                                'button:has-text("Tiếp tục")',
                                'button:has-text("Đăng nhập")',
                            ],
                            timeout_ms=3000,
                        )
                        try:
                            if confirm_btn:
                                confirm_btn.click()
                            else:
                                page.keyboard.press("Enter")
                        except Exception:
                            pass  # ô OTP tự gửi khi đủ số thì nút có thể đã biến mất

                    page.wait_for_timeout(1500)
                    _snap(page, uid, "4_sau_khi_gui_otp")
                    ok, err_txt = _wait_crm(page, uid, 45, "5")
                    if ok:
                        logged_in = True
                        final_url = page.url
                    else:
                        where = _snap(page, uid, "6_ket_qua_otp")
                        if err_txt:
                            _set_state(uid, "error", f"MISA báo sau khi nhập OTP: {err_txt}")
                        else:
                            _set_state(uid, "error", f"Đã gửi OTP nhưng chưa vào được AMIS CRM. Trang dừng ở: {where}")
                        ctx.close()
                        return

            try:
                ctx.close()
            except Exception:
                pass
    except Exception as exc:
        _set_state(uid, "error", f"Lỗi kết nối AMIS CRM: {exc}")
        return
    finally:
        _otp_queues.pop(uid, None)

    if logged_in:
        now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        _write_meta(
            uid,
            {
                "connected": True,
                "user_id": uid,
                "username": user.get("username", ""),
                "crm_account": crm_username,
                "last_login_at": now_str,
                "final_url": final_url,
            },
        )
        _set_state(uid, "connected", f"Đã kết nối & lưu phiên AMIS CRM ({crm_username}) lúc {now_str}!")
    else:
        if _login_states.get(uid, {}).get("step") != "error":
            _set_state(uid, "error", "Chưa vào được giao diện AMIS CRM. Hãy kiểm tra lại tài khoản/mật khẩu MISA và thử lại.")


def start_headless_crm_login(user: dict, crm_username: str, crm_password: str) -> dict:
    uid = int(user.get("id") or 0)
    existing = _login_threads.get(uid)
    if existing and existing.is_alive():
        return get_crm_status(user)

    t = threading.Thread(
        target=_run_headless_login,
        args=(dict(user), crm_username.strip(), crm_password),
        daemon=True,
    )
    _login_threads[uid] = t
    t.start()
    time.sleep(0.25)
    return get_crm_status(user)


def _run_manual_login(user: dict, crm_username: str = "") -> None:
    """Chế độ dự phòng khi MISA ID hiện CAPTCHA: mở cửa sổ trực tiếp để chính người dùng tự xác minh & nhập OTP."""
    uid = int(user.get("id") or 0)
    profile_dir = user_crm_profile_dir(uid)
    profile_dir.mkdir(parents=True, exist_ok=True)
    _set_state(uid, "logging_in", "Đã mở cửa sổ đăng nhập MISA AMIS trực tiếp. Hãy tự xác minh CAPTCHA, đăng nhập và nhập mã OTP trên cửa sổ đó.")

    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        _set_state(uid, "error", f"Máy chủ thiếu Playwright: {exc}")
        return

    logged_in = False
    final_url = ""
    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                user_data_dir=str(profile_dir),
                headless=False,
                viewport={"width": 1280, "height": 840},
                args=["--disable-blink-features=AutomationControlled"],
            )
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(AMIS_CRM_URL, wait_until="domcontentloaded", timeout=30000)

            deadline = time.time() + 300  # Tối đa 5 phút để người dùng tự xử lý CAPTCHA + OTP
            while time.time() < deadline:
                if not ctx.pages:
                    break
                try:
                    cur_url = page.url or ""
                except Exception:
                    break
                if _is_crm_logged_in_url(cur_url):
                    time.sleep(2.0)
                    try:
                        if _is_crm_logged_in_url(page.url or ""):
                            logged_in = True
                            final_url = page.url
                            break
                    except Exception:
                        break
                time.sleep(1.5)

            try:
                ctx.close()
            except Exception:
                pass
    except Exception as exc:
        _set_state(uid, "error", f"Không mở được cửa sổ đăng nhập thủ công (hãy đóng cửa sổ Chrome CRM đang mở nếu có): {exc}")
        return

    if logged_in:
        now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        acct = crm_username.strip() or user.get("crm_account") or user.get("email", "")
        _write_meta(
            uid,
            {
                "connected": True,
                "user_id": uid,
                "username": user.get("username", ""),
                "crm_account": acct,
                "last_login_at": now_str,
                "final_url": final_url,
            },
        )
        _set_state(uid, "connected", f"Đã đăng nhập thủ công & lưu phiên AMIS CRM ({acct}) lúc {now_str}!")
    else:
        _set_state(uid, "error", "Chưa hoàn tất đăng nhập AMIS CRM (cửa sổ đã đóng hoặc hết thời gian chờ 5 phút).")


def start_manual_crm_login(user: dict, crm_username: str = "") -> dict:
    uid = int(user.get("id") or 0)
    if not _has_display():
        _set_state(uid, "error", "Máy chủ không có màn hình nên không mở được cửa sổ đăng nhập thủ công. "
                   "Hãy dùng \"Xác thực đăng nhập & lưu phiên CRM\" (nhập tài khoản, mật khẩu và mã OTP ngay trên app).")
        return get_crm_status(user)
    existing = _login_threads.get(uid)
    if existing and existing.is_alive():
        return get_crm_status(user)

    t = threading.Thread(
        target=_run_manual_login,
        args=(dict(user), crm_username),
        daemon=True,
    )
    _login_threads[uid] = t
    t.start()
    time.sleep(0.25)
    return get_crm_status(user)


def submit_crm_otp(user: dict, otp_code: str) -> tuple[dict, Optional[str]]:
    uid = int(user.get("id") or 0)
    q = _otp_queues.get(uid)
    if not q:
        return get_crm_status(user), "Không có phiên chờ nhập mã OTP nào đang mở."
    q.put(otp_code.strip())
    time.sleep(0.25)
    return get_crm_status(user), None


def disconnect_crm(user: dict) -> dict:
    uid = int(user.get("id") or 0)
    profile_dir = user_crm_profile_dir(uid)
    if profile_dir.exists():
        shutil.rmtree(profile_dir, ignore_errors=True)
    _set_state(uid, "idle", "Đã ngắt kết nối và xóa phiên AMIS CRM cá nhân.")
    return get_crm_status(user)


def mark_crm_session_expired(user_id: int, reason: str = "") -> None:
    """Đánh dấu phiên AMIS CRM đã hết hạn để giao diện hiển thị đúng trạng thái ngay lập tức."""
    uid = int(user_id or 0)
    if uid <= 0:
        return
    meta = _read_meta(uid)
    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    meta["connected"] = False
    meta["expired"] = True
    meta["expired_at"] = now_str
    _write_meta(uid, meta)
    _login_states[uid] = {
        "step": "error",
        "message": reason or f"Phiên AMIS CRM đã hết hạn lúc {now_str} — bấm 'Quản lý phiên CRM' để kết nối lại.",
    }


def refresh_crm_session(user_id: int) -> bool:
    """Chạy ngầm mở AMIS CRM bằng subprocess (timeout cứng 45s) để gia hạn cookie/token; không bao giờ treo khóa."""
    uid = int(user_id or 0)
    if uid <= 0:
        return False
    t = _login_threads.get(uid)
    if t and t.is_alive():
        return True
    meta = _read_meta(uid)
    if not meta.get("connected"):
        return False
    pdir = user_crm_profile_dir(uid)
    if not pdir.exists():
        return False

    lock = get_profile_lock(uid)
    if not lock.acquire(blocking=False):
        return True  # Đang có tra cứu CRM chạy trên profile này -> bỏ qua lượt ping

    try:
        import subprocess
        import sys

        probe_code = (
            "from playwright.sync_api import sync_playwright; import sys; "
            "pdir, url = sys.argv[1], sys.argv[2]; "
            "p = sync_playwright().start(); "
            "ctx = p.chromium.launch_persistent_context(user_data_dir=pdir, headless=True, "
            "viewport={'width':1280,'height':800}, args=['--disable-blink-features=AutomationControlled']); "
            "page = ctx.pages[0] if ctx.pages else ctx.new_page(); "
            "page.goto(url, wait_until='domcontentloaded', timeout=25000); "
            "page.wait_for_timeout(4500); "
            "print(page.url or ''); "
            "ctx.close(); p.stop()"
        )
        proc = subprocess.run(
            [sys.executable, "-c", probe_code, str(pdir), AMIS_CRM_URL],
            capture_output=True,
            text=True,
            timeout=45,
        )
        if proc.returncode != 0:
            return True  # Lỗi tạm thời / mạng -> không đánh dấu hết hạn
        cur_url = (proc.stdout or "").strip().splitlines()[-1] if (proc.stdout or "").strip() else ""
        if _is_crm_logged_in_url(cur_url):
            now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
            meta = _read_meta(uid)
            meta["connected"] = True
            meta["expired"] = False
            meta["last_refreshed_at"] = now_str
            _write_meta(uid, meta)
            return True

        mark_crm_session_expired(uid)
        return False
    except Exception:
        # Timeout hoặc lỗi mạng tạm thời -> tự hủy subprocess, nhả khóa, không đánh dấu hết hạn
        return True
    finally:
        lock.release()


def _keepalive_loop(interval_seconds: int) -> None:
    # Kiểm tra & gia hạn lần đầu sau 12s kể từ khi server khởi động
    if _keepalive_stop.wait(12):
        return
    while not _keepalive_stop.is_set():
        try:
            if CRM_PROFILES_DIR.exists():
                for child in sorted(CRM_PROFILES_DIR.iterdir()):
                    if _keepalive_stop.is_set():
                        break
                    if not child.is_dir() or not child.name.startswith("user_"):
                        continue
                    try:
                        uid = int(child.name.split("_", 1)[1])
                    except ValueError:
                        continue
                    meta = _read_meta(uid)
                    if meta.get("connected"):
                        refresh_crm_session(uid)
        except Exception:
            pass
        if _keepalive_stop.wait(interval_seconds):
            break


def start_crm_keepalive_worker(interval_minutes: int = 25) -> None:
    """Khởi chạy luồng nền định kỳ giữ phiên AMIS CRM luôn sống (mặc định 25 phút/lần)."""
    global _keepalive_thread
    if _keepalive_thread and _keepalive_thread.is_alive():
        return
    _keepalive_stop.clear()
    sec = max(300, int(interval_minutes) * 60)
    _keepalive_thread = threading.Thread(
        target=_keepalive_loop,
        args=(sec,),
        name="crm-keepalive",
        daemon=True,
    )
    _keepalive_thread.start()


def stop_crm_keepalive_worker() -> None:
    _keepalive_stop.set()
