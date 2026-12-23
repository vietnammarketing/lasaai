"""LASAAI Backend — Quotation Module Router"""

import json
import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend.config import DATA_DIR, OUTPUT_DIR, PRODUCTS_URL
from backend.schemas import (
    ChatRequest,
    ChatResponse,
    QuotationTableRow,
    ZaloSendRequest,
    ZaloSendResponse,
)
from backend.services.ai_parser import parse_user_request
from backend.services.esim_scraper import (
    BROWSER_STATE,
    ensure_browser,
    get_product_detail,
    login_admin,
    search_products_admin,
)
from backend.services.excel_generator import create_quotation_doc
from backend.services.zalo_service import default_zalo_message, send_quotation_via_zalo

router = APIRouter(tags=["quote"])


@router.post("/api/chat", response_model=ChatResponse)
async def handle_chat(payload: ChatRequest):
    message = payload.message.strip()
    steps: list[str] = []

    try:
        req_info = await parse_user_request(message)
        req_info["original_message"] = message
        engine_used = req_info.get("_engine", "AI")
        steps.append(f"🤖 Đã phân tích yêu cầu qua {engine_used}")

        ai_note = req_info.get("ai_note", "")
        parse_summary = f"🧠 Hiểu yêu cầu: Tìm eSIM '{req_info['search_query']}'"
        if req_info.get("days"):
            parse_summary += f", {req_info['days']} ngày"
        if req_info.get("data_gb"):
            parse_summary += (
                f", {req_info['data_gb']}GB"
                if req_info["data_gb"] != "unlimited"
                else ", Unlimited"
            )
        if req_info.get("quantity", 1) > 1:
            parse_summary += f", SL: {req_info['quantity']}"
        if req_info.get("customer") != "Khách hàng":
            parse_summary += f", KH: {req_info['customer']}"
        if ai_note:
            parse_summary += f"\n   📝 {ai_note}"
        if req_info.get("zalo_contact"):
            parse_summary += f"\n   📱 Người nhận Zalo: {req_info['zalo_contact']}"
        steps.append(parse_summary)

        if not req_info.get("search_query"):
            return ChatResponse(
                steps=steps,
                result='❓ Không xác định được sản phẩm cần tìm. Vui lòng nhập rõ hơn, ví dụ: "eSIM Nhật Bản 5 ngày 10GB"',
            )

        async with BROWSER_STATE["lock"]:
            steps.append("🌐 Đang mở trình duyệt chạy ngầm...")
            page = await ensure_browser()

            if not BROWSER_STATE.get("logged_in"):
                steps.append("🔐 Đang đăng nhập trang quản trị...")
                logged_in = await login_admin(page)
                if not logged_in:
                    steps.append("❌ Đăng nhập thất bại")
                    return ChatResponse(steps=steps, error="Không thể đăng nhập trang quản trị")
                steps.append("✅ Đăng nhập thành công! Cookie đã lưu.")
            else:
                steps.append("🍪 Đã có phiên đăng nhập, bỏ qua bước login")

            query = req_info["search_query"]
            steps.append(f"🔍 Tìm kiếm '{query}' trên trang quản trị...")
            products_list, _ = await search_products_admin(page, query)
            steps.append(f"📦 Tìm thấy {len(products_list)} sản phẩm có tên chứa '{query}'")

            if not products_list:
                return ChatResponse(
                    steps=steps,
                    result=f"Không tìm thấy sản phẩm nào có tên chứa '{query}'",
                    screenshot="/screenshot",
                )

            for p in products_list:
                steps.append(f"   → {p.get('productName', 'N/A')}")

            detailed = []
            edit_links = [p["editLink"] for p in products_list if p.get("editLink")]
            target_days = req_info.get("days")
            target_data = req_info.get("data_gb")

            for i, link in enumerate(edit_links[:5]):
                steps.append(f"📋 Đọc chi tiết SP {i + 1}/{min(len(edit_links), 5)}...")
                detail = await get_product_detail(page, link, target_days, target_data)
                variants_count = len(detail.get("_variants", []))
                name = detail.get("name", "N/A")

                if variants_count > 0:
                    detailed.append(detail)
                    filter_text = detail.get("_filter_applied", "")
                    steps.append(
                        f"   ✅ {name} — {variants_count} gói phù hợp"
                        + (f" ({filter_text})" if filter_text else "")
                    )
                else:
                    steps.append(f"   ⏭️ {name} — không có gói phù hợp, bỏ qua")

            await page.goto(PRODUCTS_URL, wait_until="networkidle", timeout=10000)

        if not detailed:
            steps.append("⚠️ Không có sản phẩm nào có gói cước phù hợp")
            return ChatResponse(
                steps=steps,
                result=f"Không tìm thấy gói cước phù hợp cho '{query}'",
                screenshot="/screenshot",
            )

        total_variants = sum(len(d.get("_variants", [])) for d in detailed)
        steps.append(f"📄 Đang tạo file báo giá ({len(detailed)} SP, {total_variants} gói)...")
        filepath, bg_code = create_quotation_doc(detailed, req_info)
        filename = os.path.basename(filepath)
        steps.append(f"✅ Báo giá {bg_code} đã tạo!")

        data_file = DATA_DIR / f"products_{bg_code}.json"
        data_file.write_text(json.dumps(detailed, ensure_ascii=False, indent=2), encoding="utf-8")

        zalo_contact = req_info.get("zalo_contact")
        zalo_message = None
        if zalo_contact:
            zalo_message = req_info.get("zalo_message") or default_zalo_message(
                req_info["search_query"], bg_code
            )
            steps.append(f"📱 Chờ xác nhận trước khi gửi Zalo cho '{zalo_contact}'")

        summary_lines = []
        table_rows: list[QuotationTableRow] = []
        for d in detailed:
            name = d.get("name", "N/A")
            carrier = d.get("carrier_name", "")
            network = d.get("network_type", "")
            carrier_full = f"{carrier} {network}".strip()
            variants = d.get("_variants", [])
            summary_lines.append(f"• {name}" + (f" ({carrier_full})" if carrier_full else ""))
            for v in variants:
                day_t = v.get("day_text", "")
                data_t = v.get("data_text", "")
                price_t = v.get("price", "")
                curr_t = v.get("currency", "")
                summary_lines.append(f"  └ {day_t} | {data_t} — {price_t} {curr_t}")
                table_rows.append(
                    QuotationTableRow(
                        product=name,
                        carrier=carrier_full or "—",
                        days=day_t or "—",
                        data=data_t or "—",
                        quantity=req_info.get("quantity", 1),
                        price=f"{price_t} {curr_t}".strip(),
                    )
                )

        customer_name = req_info.get("customer", "Khách hàng")
        result_text = (
            f"Tôi đã tạo file báo giá **{bg_code}** cho **{customer_name}** "
            f"gồm {len(table_rows)} gói cước từ {len(detailed)} sản phẩm phù hợp."
        )
        if zalo_contact:
            result_text += " Kiểm tra lại người nhận và nội dung bên dưới rồi bấm gửi Zalo."

        return ChatResponse(
            steps=steps,
            result=result_text,
            bg_code=bg_code,
            customer=customer_name,
            zalo_contact=zalo_contact,
            zalo_pending=bool(zalo_contact),
            zalo_message=zalo_message,
            table_rows=table_rows,
            summary="\n".join(summary_lines),
            products_count=len(detailed),
            file=filename,
            download_url=f"/download/{filename}",
            screenshot="/screenshot",
        )

    except Exception as err:
        steps.append(f"❌ Lỗi: {err}")
        return ChatResponse(steps=steps, error=str(err))


@router.post("/api/zalo/send", response_model=ZaloSendResponse)
async def handle_zalo_send(payload: ZaloSendRequest):
    contact, message = payload.contact.strip(), payload.message.strip()
    if not contact or not message:
        raise HTTPException(status_code=422, detail="Thiếu người nhận hoặc nội dung")
    filepath = OUTPUT_DIR / f"{payload.bg_code}.xlsx"
    if not filepath.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy file báo giá")
    return await send_quotation_via_zalo(contact, str(filepath), message, payload.skip_message)


@router.get("/download/{filename}")
async def handle_download(filename: str):
    filepath = OUTPUT_DIR / os.path.basename(filename)
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="File not found")
    media_type = (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        if filename.endswith(".xlsx")
        else "application/octet-stream"
    )
    return FileResponse(filepath, filename=filepath.name, media_type=media_type)


@router.get("/screenshot")
async def handle_screenshot():
    ss_path = DATA_DIR / "search_result.png"
    if not ss_path.exists():
        raise HTTPException(status_code=404, detail="No screenshot")
    return FileResponse(ss_path, media_type="image/png")
