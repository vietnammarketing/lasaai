"""LASAAI Backend — System & Modules Info Router"""

from fastapi import APIRouter
from backend.config import AI_PROVIDER, PRODUCTS_URL
from backend.schemas import ModuleInfo, SystemStatusResponse
from backend.services import bhld_service

router = APIRouter(tags=["system"])


@router.get("/api/system", response_model=SystemStatusResponse)
async def get_system_status():
    return SystemStatusResponse(
        brand="LASAAI",
        ai_provider=AI_PROVIDER,
        admin_url=PRODUCTS_URL,
        headless=True,
        modules=[
            ModuleInfo(
                id="quote",
                name="Báo giá tự động",
                icon="📄",
                badge="Đang bật",
                active=True,
                description="Tự động phân tích yêu cầu, tra cứu giá, xuất file Excel chuẩn và gửi Zalo cho khách hàng.",
            ),
            ModuleInfo(
                id="bhld",
                name="Báo giá BHLĐ",
                icon="🦺",
                badge="Codex" if bhld_service.codex_available() else "Chưa có Codex",
                active=True,
                description="Lập báo giá bảo hộ lao động theo quy trình Kinh doanh LASA: tra AMIS CRM, giá, tồn kho và lập file từ mẫu chung.",
            ),
            ModuleInfo(
                id="amis",
                name="Tồn kho & Giá AMIS",
                icon="📦",
                badge="Phase 2",
                active=False,
                description="Tự động kiểm tra mã hàng, số lượng tồn thực tế và đối chiếu giá mua trên MISA AMIS.",
            ),
            ModuleInfo(
                id="invoice",
                name="Hóa đơn & Công nợ",
                icon="🧾",
                badge="Phase 3",
                active=False,
                description="Tự động trích xuất đề nghị xuất hóa đơn và kiểm tra hạn mức công nợ khách hàng.",
            ),
        ],
    )
