"""LASAAI Backend — Auth & User Permission Management Router"""

from fastapi import APIRouter, HTTPException, Request

from backend.auth import extract_bearer_token, get_current_user, require_admin
from backend.schemas import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LeaveDecisionRequest,
    LeaveRequestCreate,
    LeaveRequestPublic,
    LoginRequest,
    LoginResponse,
    PasswordResetInfo,
    ResetPasswordRequest,
    UserCreateRequest,
    UserPublic,
    UserUpdateRequest,
)
from backend.services.user_service import (
    authenticate_user,
    can_approve_leaves,
    change_own_password,
    create_leave_request,
    create_password_reset_request,
    create_user_account,
    decide_leave_request,
    delete_leave_request,
    delete_user_account,
    list_all_users,
    list_leave_requests,
    list_pending_reset_requests,
    revoke_session,
    update_user_account,
    verify_and_reset_password,
)

router = APIRouter(prefix="/api", tags=["auth & users"])


@router.post("/auth/login", response_model=LoginResponse)
async def login(payload: LoginRequest):
    user, token, err = authenticate_user(payload.username, payload.password)
    if err or not user or not token:
        raise HTTPException(status_code=401, detail=err or "Đăng nhập thất bại.")
    return LoginResponse(token=token, user=UserPublic(**user))


@router.post("/auth/logout")
async def logout(request: Request):
    token = extract_bearer_token(request)
    revoke_session(token)
    return {"ok": True}


@router.get("/auth/me", response_model=UserPublic)
async def get_me(request: Request):
    user = get_current_user(request)
    return UserPublic(**user)


@router.post("/auth/change-password")
async def change_password(payload: ChangePasswordRequest, request: Request):
    user = get_current_user(request)
    if user["id"] == 0:
        raise HTTPException(status_code=400, detail="Tài khoản API Token tĩnh không đổi mật khẩu tại đây.")
    keep_token = getattr(request.state, "session_token", "")
    err = change_own_password(user["id"], payload.current_password, payload.new_password, keep_token=keep_token)
    if err:
        raise HTTPException(status_code=400, detail=err)
    return {"ok": True, "message": "Đã đổi mật khẩu thành công."}


@router.get("/users", response_model=list[UserPublic])
async def get_users(request: Request):
    user = get_current_user(request)
    mods = user.get("allowed_modules", [])
    if user.get("role") == "admin" or "hr" in mods or "board" in mods:
        return [UserPublic(**u) for u in list_all_users()]
    if user.get("role") == "manager" and "business" in mods:
        sales_only = [
            {**u, "salary": 0}
            for u in list_all_users()
            if u.get("department") == "Kinh doanh"
        ]
        return [UserPublic(**u) for u in sales_only]
    raise HTTPException(status_code=403, detail="Không có quyền xem danh sách nhân sự.")


@router.post("/users", response_model=UserPublic)
async def create_user(payload: UserCreateRequest, request: Request):
    require_admin(request)
    user, err = create_user_account(
        username=payload.username,
        email=payload.email,
        full_name=payload.full_name,
        title=payload.title,
        department=payload.department,
        salary=payload.salary,
        employment_status=payload.employment_status,
        crm_account=payload.crm_account,
        phone=payload.phone,
        role=payload.role,
        password=payload.password,
        allowed_modules=payload.allowed_modules,
        is_active=payload.is_active,
    )
    if err or not user:
        raise HTTPException(status_code=400, detail=err or "Không thể tạo tài khoản.")
    return UserPublic(**user)


@router.put("/users/{user_id}", response_model=UserPublic)
async def update_user(user_id: int, payload: UserUpdateRequest, request: Request):
    actor = require_admin(request)
    user, err = update_user_account(
        target_id=user_id,
        actor_id=actor["id"],
        email=payload.email,
        full_name=payload.full_name,
        title=payload.title,
        department=payload.department,
        salary=payload.salary,
        employment_status=payload.employment_status,
        crm_account=payload.crm_account,
        phone=payload.phone,
        role=payload.role,
        allowed_modules=payload.allowed_modules,
        is_active=payload.is_active,
        new_password=payload.new_password.strip() if payload.new_password else None,
    )
    if err or not user:
        raise HTTPException(status_code=400, detail=err or "Không thể cập nhật tài khoản.")
    return UserPublic(**user)


@router.delete("/users/{user_id}")
async def delete_user(user_id: int, request: Request):
    actor = require_admin(request)
    err = delete_user_account(target_id=user_id, actor_id=actor["id"])
    if err:
        raise HTTPException(status_code=400, detail=err)
    return {"ok": True}


@router.post("/auth/forgot-password")
async def forgot_password(payload: ForgotPasswordRequest):
    ok, message, delivery = create_password_reset_request(payload.identifier)
    if not ok:
        raise HTTPException(status_code=400, detail=message)
    return {"ok": True, "message": message, "delivery": delivery}


@router.post("/auth/reset-password")
async def reset_password(payload: ResetPasswordRequest):
    err = verify_and_reset_password(payload.identifier, payload.code, payload.new_password)
    if err:
        raise HTTPException(status_code=400, detail=err)
    return {"ok": True, "message": "Đã đặt lại mật khẩu thành công. Bạn có thể đăng nhập bằng mật khẩu mới."}


@router.get("/users/reset-requests", response_model=list[PasswordResetInfo])
async def get_reset_requests(request: Request):
    require_admin(request)
    return [PasswordResetInfo(**r) for r in list_pending_reset_requests()]


# ── Đơn nghỉ phép (Nhân viên tạo theo tài khoản đăng nhập, Ban giám đốc duyệt) ──
@router.get("/leaves", response_model=list[LeaveRequestPublic])
async def get_leaves(request: Request):
    user = get_current_user(request)
    return [LeaveRequestPublic(**item) for item in list_leave_requests(user)]


@router.post("/leaves", response_model=LeaveRequestPublic)
async def create_leave(payload: LeaveRequestCreate, request: Request):
    user = get_current_user(request)
    item, err = create_leave_request(
        user=user,
        leave_type=payload.leave_type,
        start_date=payload.start_date,
        start_time=payload.start_time,
        end_date=payload.end_date,
        end_time=payload.end_time,
        reason=payload.reason,
    )
    if err or not item:
        raise HTTPException(status_code=400, detail=err or "Không thể tạo đơn nghỉ phép.")
    return LeaveRequestPublic(**item)


@router.post("/leaves/{leave_id}/decision", response_model=LeaveRequestPublic)
async def decide_leave(leave_id: int, payload: LeaveDecisionRequest, request: Request):
    user = get_current_user(request)
    if not can_approve_leaves(user):
        raise HTTPException(
            status_code=403,
            detail="Chỉ Ban giám đốc mới có quyền phê duyệt hoặc từ chối đơn nghỉ phép.",
        )
    item, err = decide_leave_request(
        leave_id=leave_id,
        approver=user,
        status=payload.status,
        decision_note=payload.decision_note,
    )
    if err or not item:
        raise HTTPException(status_code=400, detail=err or "Không thể cập nhật trạng thái đơn nghỉ.")
    return LeaveRequestPublic(**item)


@router.delete("/leaves/{leave_id}")
async def remove_leave(leave_id: int, request: Request):
    user = get_current_user(request)
    err = delete_leave_request(leave_id=leave_id, actor=user)
    if err:
        raise HTTPException(status_code=400, detail=err)
    return {"ok": True}
