"""LASAAI Backend — Xác thực Tài khoản & Phân quyền Module (RBAC)"""

import hmac
from typing import Optional

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from backend.config import API_TOKEN
from backend.services.user_service import ALL_MODULES, get_user_by_token

PROTECTED_PREFIXES = ("/api/", "/download/", "/screenshot")
PUBLIC_PATHS = ("/api/auth/login", "/api/auth/forgot-password", "/api/auth/reset-password")


def extract_bearer_token(request: Request) -> str:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return request.query_params.get("token", "").strip()


def _legacy_api_token_user(given: str) -> Optional[dict]:
    if API_TOKEN and given and hmac.compare_digest(given.encode(), API_TOKEN.encode()):
        return {
            "id": 0,
            "username": "api_token",
            "email": "api@lasa.vn",
            "full_name": "Thiết bị API Token",
            "title": "Hệ thống",
            "role": "admin",
            "allowed_modules": list(ALL_MODULES),
            "is_active": True,
            "created_at": "",
        }
    return None


async def require_token(request: Request, call_next):
    path = request.url.path
    if request.method == "OPTIONS" or path in PUBLIC_PATHS or not path.startswith(PROTECTED_PREFIXES):
        return await call_next(request)

    token = extract_bearer_token(request)
    user = get_user_by_token(token) or _legacy_api_token_user(token)
    if not user:
        return JSONResponse(
            {"detail": "Phiên đăng nhập đã hết hạn hoặc chưa đăng nhập."},
            status_code=401,
        )

    request.state.user = user
    request.state.session_token = token

    # Kiểm tra quyền truy cập Báo giá AI (nằm trong phân hệ Kinh doanh); riêng /api/bhld/crm/ mở cho mọi nhân sự kết nối CRM cá nhân
    ai_quote_paths = ("/api/chat", "/api/zalo/", "/api/bhld/", "/download/", "/screenshot")
    if (
        path.startswith(ai_quote_paths)
        and not path.startswith("/api/bhld/crm/")
        and "business" not in user.get("allowed_modules", [])
    ):
        return JSONResponse(
            {"detail": "Tài khoản của bạn chưa được cấp quyền sử dụng phân hệ Kinh doanh / Báo giá AI."},
            status_code=403,
        )

    return await call_next(request)


def get_current_user(request: Request) -> dict:
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=401, detail="Chưa đăng nhập")
    return user


def require_admin(request: Request) -> dict:
    user = get_current_user(request)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Chỉ tài khoản Quản trị mới có quyền thực hiện thao tác này.")
    return user
