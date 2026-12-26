"""LASAAI Backend — Module Báo giá BHLĐ (Codex CLI + skill lasa-bao-gia + phiên AMIS CRM theo từng nhân sự)"""

import re
import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from backend.auth import get_current_user
from backend.config import BHLD_WORKDIR
from backend.schemas import BhldJobCreate, BhldReply, CrmLoginRequest, CrmOtpRequest
from backend.services import bhld_service, crm_session_service

router = APIRouter(prefix="/api/bhld", tags=["bhld"])

ALLOWED_UPLOAD_EXTS = {".xlsx", ".xlsm", ".xls", ".pdf", ".docx", ".doc", ".csv", ".txt", ".png", ".jpg", ".jpeg", ".webp"}


def _job_or_404(job_id: str, user: dict) -> dict:
    job = bhld_service.get_job(job_id)
    if not job:
        raise HTTPException(404, "Không tìm thấy phiên báo giá (server có thể đã xóa).")
    is_mgr = user.get("role") in ("admin", "manager")
    if not is_mgr and job.get("owner_id") and job.get("owner_id") != user.get("id"):
        raise HTTPException(403, "Bạn chỉ có quyền truy cập các phiên báo giá của chính mình.")
    return job


# ── Phiên AMIS CRM chạy ngầm (Headless) riêng từng nhân sự ──
@router.get("/crm/status")
async def crm_status(request: Request):
    user = get_current_user(request)
    return crm_session_service.get_crm_status(user)


@router.post("/crm/connect")
async def crm_connect(payload: CrmLoginRequest, request: Request):
    user = get_current_user(request)
    return crm_session_service.start_headless_crm_login(
        user,
        crm_username=payload.crm_username,
        crm_password=payload.crm_password,
    )


@router.post("/crm/connect-manual")
async def crm_connect_manual(request: Request, crm_username: str = ""):
    user = get_current_user(request)
    return crm_session_service.start_manual_crm_login(user, crm_username=crm_username)


@router.post("/crm/otp")
async def crm_submit_otp(payload: CrmOtpRequest, request: Request):
    user = get_current_user(request)
    status, err = crm_session_service.submit_crm_otp(user, payload.otp_code)
    if err:
        raise HTTPException(400, err)
    return status


@router.post("/crm/disconnect")
async def crm_disconnect(request: Request):
    user = get_current_user(request)
    return crm_session_service.disconnect_crm(user)


# ── Upload tệp đính kèm (File mẫu Excel LASA, bảng hàng, ảnh) ──
@router.post("/upload")
async def upload_attachment(request: Request, filename: str = "attachment.bin"):
    get_current_user(request)
    orig_name = Path(filename or "attachment.bin").name
    ext = Path(orig_name).suffix.lower()
    if ext not in ALLOWED_UPLOAD_EXTS:
        raise HTTPException(400, f"Định dạng tệp '{ext}' chưa được hỗ trợ.")
    safe_stem = re.sub(r"[^A-Za-z0-9._\-\s]", "_", Path(orig_name).stem).strip() or "file"
    upload_dir = BHLD_WORKDIR / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    target = upload_dir / f"{uuid.uuid4().hex[:8]}_{safe_stem}{ext}"
    data = await request.body()
    if not data:
        raise HTTPException(400, "Tệp đính kèm rỗng.")
    if len(data) > 25 * 1024 * 1024:
        raise HTTPException(400, "Tệp đính kèm vượt quá giới hạn 25MB.")
    target.write_bytes(data)
    return {"name": orig_name, "path": str(target), "size": len(data)}


# ── Danh sách kỹ năng AI BP Kinh doanh ──
@router.get("/skills")
async def get_skills(request: Request):
    get_current_user(request)
    return bhld_service.list_business_skills()


# ── Phiên Báo giá & Nghiệp vụ Kinh doanh ──
@router.get("/jobs")
async def list_jobs(request: Request):
    user = get_current_user(request)
    return bhld_service.list_jobs_for_user(user)


@router.post("/jobs")
async def create_job(payload: BhldJobCreate, request: Request):
    if not bhld_service.codex_available():
        raise HTTPException(503, "Máy chủ chưa có Codex CLI. Cài và đăng nhập Codex trên máy chạy LASAAI.")
    user = get_current_user(request)
    job = await bhld_service.create_job(
        payload.request.strip(),
        payload.handover.model_dump(),
        owner=user,
        attachments=payload.attachments,
        skill_id=payload.skill_id,
    )
    return bhld_service.public_job(job)


@router.get("/history")
async def chat_history(request: Request, since: float = 0):
    return bhld_service.chat_history(get_current_user(request), since)


@router.post("/jobs/{job_id}/hide")
async def hide_job(job_id: str, request: Request):
    user = get_current_user(request)
    job = _job_or_404(job_id, user)
    if job.get("owner_id") != user.get("id"):
        raise HTTPException(403, "Chỉ chủ phiên mới xóa được lịch sử của mình.")
    bhld_service.hide_job(job)
    return {"ok": True}


@router.get("/jobs/{job_id}")
async def get_job(job_id: str, request: Request):
    user = get_current_user(request)
    return bhld_service.public_job(_job_or_404(job_id, user))


@router.post("/jobs/{job_id}/reply")
async def reply_job(job_id: str, payload: BhldReply, request: Request):
    user = get_current_user(request)
    job = _job_or_404(job_id, user)
    try:
        job = await bhld_service.reply_job(job, payload.message.strip(), attachments=payload.attachments)
    except ValueError as e:
        raise HTTPException(409, str(e))
    return bhld_service.public_job(job)


@router.post("/jobs/{job_id}/cancel")
async def cancel_job(job_id: str, request: Request):
    user = get_current_user(request)
    return bhld_service.public_job(bhld_service.cancel_job(_job_or_404(job_id, user)))


@router.get("/file")
async def download_file(path: str):
    target = bhld_service.resolve_download(path)
    if not target:
        raise HTTPException(404, "File không tồn tại hoặc nằm ngoài thư mục được phép tải.")
    return FileResponse(target, filename=target.name)
