"""LASAAI Backend — Shared API Schemas (mirrors webapp/src/types/api.ts)"""

from typing import Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Nội dung yêu cầu tự nhiên từ nhân viên kinh doanh")
    module: str = Field(default="quote", description="Phân hệ nghiệp vụ đang sử dụng")


class QuotationTableRow(BaseModel):
    product: str
    carrier: str
    days: str
    data: str
    quantity: int = 1
    price: str


class ChatResponse(BaseModel):
    steps: list[str] = []
    result: Optional[str] = None
    bg_code: Optional[str] = None
    customer: Optional[str] = None
    zalo_contact: Optional[str] = None
    zalo_sent: bool = False
    zalo_pending: bool = False
    zalo_message: Optional[str] = None
    table_rows: list[QuotationTableRow] = []
    summary: Optional[str] = None
    products_count: int = 0
    file: Optional[str] = None
    download_url: Optional[str] = None
    screenshot: Optional[str] = None
    error: Optional[str] = None


class ZaloSendRequest(BaseModel):
    bg_code: str = Field(..., pattern=r"^BG-\d{8}-\d{6}$")
    contact: str = Field(..., min_length=1, max_length=120)
    message: str = Field(..., min_length=1, max_length=2000)
    skip_message: bool = Field(default=False, description="Tin nhắn đã gửi ở lần trước, chỉ gửi lại file")


class ZaloSendResponse(BaseModel):
    sent: bool = False
    message_sent: bool = False
    file_sent: bool = False
    suggestions: list[str] = []
    error: Optional[str] = None


class ModuleInfo(BaseModel):
    id: str
    name: str
    icon: str
    badge: str
    active: bool
    description: str


class SystemStatusResponse(BaseModel):
    brand: str = "LASAAI"
    ai_provider: str
    admin_url: str
    headless: bool = True
    modules: list[ModuleInfo]


# ── Module Báo giá BHLĐ ──
class BhldHandover(BaseModel):
    crm_status: str = Field(default="", max_length=200)
    customer: str = Field(default="", max_length=300)
    customer_group: str = Field(default="", max_length=200)
    price_type: str = Field(default="", max_length=200)
    output: str = Field(default="", max_length=200)
    quoter: str = Field(default="", max_length=200)


class BhldJobCreate(BaseModel):
    request: str = Field(..., min_length=1, max_length=20000)
    handover: BhldHandover = BhldHandover()
    attachments: list[str] = Field(default_factory=list)
    skill_id: str = Field(default="lasa-bao-gia-khach-truc-tiep", max_length=100)


class BhldReply(BaseModel):
    message: str = Field(..., min_length=1, max_length=20000)
    attachments: list[str] = Field(default_factory=list)


class CrmLoginRequest(BaseModel):
    crm_username: str = Field(..., min_length=2, max_length=150)
    crm_password: str = Field(..., min_length=1, max_length=200)


class CrmOtpRequest(BaseModel):
    otp_code: str = Field(..., min_length=4, max_length=12)


# ── Quản trị Tài khoản & Phân quyền Module ──
class UserPublic(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    title: str
    department: str = "Kinh doanh"
    salary: int = 0
    employment_status: str = "Đang làm"
    crm_account: str = ""
    phone: str = ""
    role: str
    allowed_modules: list[str]
    is_active: bool
    created_at: str


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=150)
    password: str = Field(..., min_length=1, max_length=200)


class LoginResponse(BaseModel):
    token: str
    user: UserPublic


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=200)
    new_password: str = Field(..., min_length=6, max_length=200)


class UserCreateRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=80)
    email: str = Field(..., min_length=3, max_length=150)
    full_name: str = Field(..., min_length=1, max_length=150)
    title: str = Field(default="", max_length=150)
    department: str = Field(default="Kinh doanh", max_length=100)
    salary: int = Field(default=0, ge=0)
    employment_status: str = Field(default="Đang làm", max_length=50)
    crm_account: str = Field(default="", max_length=150)
    phone: str = Field(default="", max_length=40)
    role: str = Field(default="staff")
    password: str = Field(..., min_length=6, max_length=200)
    allowed_modules: list[str] = Field(default_factory=lambda: ["overview"])
    is_active: bool = True


class UserUpdateRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=150)
    full_name: str = Field(..., min_length=1, max_length=150)
    title: str = Field(default="", max_length=150)
    department: str = Field(default="Kinh doanh", max_length=100)
    salary: int = Field(default=0, ge=0)
    employment_status: str = Field(default="Đang làm", max_length=50)
    crm_account: str = Field(default="", max_length=150)
    phone: str = Field(default="", max_length=40)
    role: str = Field(default="staff")
    allowed_modules: list[str] = Field(default_factory=lambda: ["overview"])
    is_active: bool = True
    new_password: Optional[str] = Field(default=None, max_length=200)


class ForgotPasswordRequest(BaseModel):
    identifier: str = Field(..., min_length=1, max_length=150)


class ResetPasswordRequest(BaseModel):
    identifier: str = Field(..., min_length=1, max_length=150)
    code: str = Field(..., min_length=4, max_length=12)
    new_password: str = Field(..., min_length=6, max_length=200)


class PasswordResetInfo(BaseModel):
    id: int
    username: str
    full_name: str
    email: str
    code: str
    created_at: str
    expires_in_minutes: int


# ── Quản lý Đơn nghỉ phép (Nhân viên tạo, Ban giám đốc duyệt) ──
class LeaveRequestCreate(BaseModel):
    leave_type: str = Field(default="Nghỉ phép năm", min_length=1, max_length=100)
    start_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    start_time: str = Field(default="08:00", pattern=r"^\d{2}:\d{2}$")
    end_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    end_time: str = Field(default="17:30", pattern=r"^\d{2}:\d{2}$")
    reason: str = Field(..., min_length=1, max_length=500)


class LeaveDecisionRequest(BaseModel):
    status: str = Field(..., pattern=r"^(Đã duyệt|Từ chối)$")
    decision_note: str = Field(default="", max_length=300)


class LeaveRequestPublic(BaseModel):
    id: int
    user_id: int
    username: str
    full_name: str
    department: str
    title: str
    leave_type: str
    start_date: str
    start_time: str = "08:00"
    end_date: str
    end_time: str = "17:30"
    days: float
    duration_label: str = ""
    reason: str
    status: str
    approver_name: str = ""
    decision_note: str = ""
    decided_at: str = ""
    created_at: str
