"""LASAAI Backend — Excel (.xlsx) Quotation Generator"""

from datetime import datetime, timedelta
from backend.config import OUTPUT_DIR


def create_quotation_doc(products_data: list, request_info: dict) -> tuple[str, str]:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    wb = Workbook()
    ws = wb.active
    ws.title = "Báo giá eSIM"

    header_font = Font(name="Arial", bold=True, size=18, color="0066CC")
    title_font = Font(name="Arial", bold=True, size=14, color="003366")
    label_font = Font(name="Arial", bold=True, size=11)
    value_font = Font(name="Arial", size=11)
    th_font = Font(name="Arial", bold=True, size=10, color="FFFFFF")
    td_font = Font(name="Arial", size=10)
    price_font = Font(name="Arial", bold=True, size=10, color="CC0000")
    note_font = Font(name="Arial", size=9, color="666666")

    th_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    alt_fill = PatternFill(start_color="F0F4FF", end_color="F0F4FF", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
        top=Side(style="thin", color="CCCCCC"),
        bottom=Side(style="thin", color="CCCCCC"),
    )

    for col, w in [("A", 6), ("B", 30), ("C", 18), ("D", 25), ("E", 18), ("F", 12), ("G", 20)]:
        ws.column_dimensions[col].width = w

    row = 1
    ws.merge_cells(f"A{row}:G{row}")
    ws[f"A{row}"].value = "THẾ GIỚI eSIM"
    ws[f"A{row}"].font = header_font
    ws[f"A{row}"].alignment = Alignment(horizontal="center")
    row += 1

    ws.merge_cells(f"A{row}:G{row}")
    ws[f"A{row}"].value = "https://thegioi-esim.com | Hotline: 0973 425 428"
    ws[f"A{row}"].font = Font(name="Arial", size=10, color="999999")
    ws[f"A{row}"].alignment = Alignment(horizontal="center")
    row += 2

    ws.merge_cells(f"A{row}:G{row}")
    ws[f"A{row}"].value = "BÁO GIÁ eSIM DU LỊCH"
    ws[f"A{row}"].font = title_font
    ws[f"A{row}"].alignment = Alignment(horizontal="center")
    row += 2

    now = datetime.now()
    bg_code = f"BG-{now.strftime('%Y%m%d-%H%M%S')}"

    for lbl, val in [
        ("Mã báo giá:", bg_code),
        ("Ngày:", now.strftime("%d/%m/%Y %H:%M")),
        ("Khách hàng:", request_info.get("customer", "Khách hàng")),
        ("Yêu cầu:", request_info.get("original_message", "")),
        ("Hiệu lực:", f"15 ngày (đến {(now + timedelta(days=15)).strftime('%d/%m/%Y')})"),
    ]:
        ws[f"A{row}"] = lbl
        ws[f"A{row}"].font = label_font
        ws.merge_cells(f"B{row}:G{row}")
        ws[f"B{row}"] = val
        ws[f"B{row}"].font = value_font
        row += 1
    row += 1

    for ci, h in enumerate(["STT", "Sản phẩm", "Nhà mạng", "Gói cước (Ngày | Data)", "Đơn giá", "Tiền tệ", "Ghi chú"], 1):
        c = ws.cell(row=row, column=ci, value=h)
        c.font = th_font
        c.fill = th_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = thin_border
    row += 1

    stt = 0
    for product in products_data:
        name = product.get("name", "N/A")
        carrier = product.get("carrier_name", "")
        variants = product.get("_variants", [])

        if not variants:
            stt += 1
            for ci, val in enumerate([stt, name, carrier, "Liên hệ", "Liên hệ", "", ""], 1):
                c = ws.cell(row=row, column=ci, value=val)
                c.font = td_font
                c.border = thin_border
            row += 1
            continue

        for v in variants:
            stt += 1
            day_text = v.get("day_text", "")
            data_text = v.get("data_text", "")
            price_raw = v.get("price", "")
            currency = v.get("currency", "VND")

            price_val = None
            try:
                price_val = float(str(price_raw).replace(",", "").replace(" ", ""))
                if price_val == int(price_val):
                    price_val = int(price_val)
            except Exception:
                pass

            network = product.get("network_type", "")
            hotspot = "✅ Hotspot" if product.get("support_hotspot") else ""

            row_data = [
                stt,
                name,
                carrier,
                f"{day_text} | {data_text}",
                price_val if price_val else "Liên hệ",
                currency,
                f"{network} {hotspot}".strip(),
            ]
            for ci, val in enumerate(row_data, 1):
                c = ws.cell(row=row, column=ci, value=val)
                c.font = price_font if ci == 5 and price_val else td_font
                c.border = thin_border
                if ci == 1:
                    c.alignment = Alignment(horizontal="center")
                if ci == 5 and price_val:
                    c.number_format = "#,##0"
                    c.alignment = Alignment(horizontal="right")
            if stt % 2 == 0:
                for ci in range(1, 8):
                    ws.cell(row=row, column=ci).fill = alt_fill
            row += 1

    row += 1
    ws.merge_cells(f"A{row}:G{row}")
    ws[f"A{row}"] = "📋 Ghi chú:"
    ws[f"A{row}"].font = label_font
    row += 1
    for note in [
        "• Giá trên bao gồm mã QR eSIM + hướng dẫn cài đặt.",
        "• eSIM gửi ngay qua Email sau thanh toán.",
        "• Chỉ sử dụng data, không gồm nghe gọi truyền thống.",
        "• Hỗ trợ phát WiFi Hotspot.",
        "• Tương thích: iPhone XS+, Samsung S20+, Google Pixel 3+.",
        f"• Dữ liệu trích từ hệ thống quản trị lúc {now.strftime('%H:%M %d/%m/%Y')}",
    ]:
        ws.merge_cells(f"A{row}:G{row}")
        ws[f"A{row}"] = note
        ws[f"A{row}"].font = note_font
        row += 1

    row += 1
    ws.merge_cells(f"A{row}:G{row}")
    ws[f"A{row}"] = "Cảm ơn Quý khách! | Hotline: 0973 425 428 | Zalo: 0973 425 428"
    ws[f"A{row}"].font = Font(name="Arial", size=10, color="0066CC")
    ws[f"A{row}"].alignment = Alignment(horizontal="center")

    filename = f"{bg_code}.xlsx"
    filepath = OUTPUT_DIR / filename
    wb.save(str(filepath))
    return str(filepath), bg_code
