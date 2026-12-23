"""Báo nhanh khách lẻ theo giá đã gồm thuế, tách riêng bảng xuất Excel."""
from decimal import Decimal, ROUND_HALF_UP
import re

RETAIL = "lasa-bao-gia-khach-le"
RULES = """
BÁO NHANH KHÁCH LẺ. Mặc định retail_mode=quick, ngay cả khi thiếu Size hoặc giá.
Đọc references/tra-cuu-va-bao-so-bo.md. Không áp dụng làm tròn H của Excel, không đề xuất 3.1/5.1 trong báo nhanh.
Mỗi dòng ghi code, name ngắn gọn có thể gửi khách (không ghi giá, nguồn, tình trạng chờ vào tên), quantity, unit.
Ghi vat_percent dạng 8 cho 8%. price_basis=confirmed nếu có đơn giá bán lẻ đã gồm VAT xác minh trên CRM hoặc được chốt, ghi nguyên số này vào unit_price.
Nếu chỉ có giá mua NCC gồm VAT, ghi buy_gross, buy_vat_percent và price_basis=estimate. Nếu nguồn giá trọn bộ mâu thuẫn với tổng thành phần nhưng có giá nguyên bộ rõ ràng, dùng giá nguyên bộ để ước tính nội bộ, ghi chênh lệch và nguồn vào note, không xác nhận giá này với khách.
Nếu đã có giá mua chưa VAT thì ghi buy_net. Không đủ căn cứ thì price_basis=unknown. Không tự đoán VAT.
Backend tính tiền và tạo tin Zalo. message chỉ ghi thông tin giao nhận, không nhắc số tiền. shipping_gross là phí giao đã chốt, null nếu chưa rõ. customer giữ nguyên tên khách được giao.
availability tóm tắt khả năng đáp ứng từng kho theo Size và SL yêu cầu. note dành cho nội bộ. customer_question chỉ ghi câu hỏi ngắn gửi khách về Size, nơi nhận... không nêu nguồn, giá vốn hay phê duyệt. questions chỉ ghi câu cần Kinh doanh quyết định. Không lặp lại trong pending.
Không gọi CLI CRM từ sandbox. Nếu cần tra thêm mã từ ảnh hoặc tài liệu, đặt crm_queries gồm từng mã riêng biệt để backend tra bổ sung một lần. Không coi chưa tra là hết hàng.
Báo nhanh luôn để quote_payload_json=null. Chỉ khi người dùng yêu cầu file thì retail_mode=file, trình lại bảng theo mẫu trước VAT theo quy tắc Excel dưới đây, chờ duyệt riêng.
"""


def dong(value):
    return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def fmt(value):
    return f"{value:,}".replace(",", ".") + " đ"


def positive(value):
    return type(value) in (int, float) and 0 < value < 10**15


def tax(value):
    if type(value) in (int, float) and 0 <= value <= 100:
        return 1 + Decimal(str(value)) / 100


def gross(line):
    if line["price_basis"] == "confirmed" and positive(line.get("unit_price")):
        return Decimal(str(line["unit_price"]))
    if line["price_basis"] != "estimate" or not tax(line.get("vat_percent")):
        return None
    if positive(line.get("buy_net")):
        cost = Decimal(str(line["buy_net"]))
    elif positive(line.get("buy_gross")) and tax(line.get("buy_vat_percent")):
        cost = Decimal(str(line["buy_gross"])) / tax(line["buy_vat_percent"])
    else:
        return None
    from backend.scripts.quote_validation import retail_factor
    return cost * retail_factor(cost) / 100 * tax(line["vat_percent"])


def crm_price(code, lookup):
    # Chỉ dùng giá chung khi tất cả biến thể của đúng mã có cùng giá.
    if not code or not lookup or not lookup.get("ok"):
        return None
    pattern = re.compile(r"(?<![\w-])" + re.escape(code) + r"(?![\w-])", re.I)
    prices = set()
    for group in lookup.get("products", []):
        for row in group.get("rows") or []:
            if len(row) < 5 or not (str(row[0]).casefold() == code.casefold() or pattern.search(str(row[1]))):
                continue
            raw = str(row[4]).strip()
            if not re.fullmatch(r"\d+|\d{1,3}(?:[.,]\d{3})+", raw):
                return None
            prices.add(int(re.sub(r"[.,]", "", raw)))
    return prices.pop() if len(prices) == 1 else None


def quick_result(result, lookup=None):
    result.update(files=[], quote_number=None, suggested_reply=None)
    result.pop("quote_payload_json", None)
    confirmed = projected = 0
    missing, estimates, known = [], False, False
    sent, waiting = [], []
    for line in result["lines"]:
        if line["price_basis"] == "confirmed":
            verified = crm_price(line.get("code"), lookup)
            if verified:
                line["unit_price"] = verified
        price = gross(line)
        for key in ("buy_net", "buy_gross", "buy_vat_percent"):
            line.pop(key, None)
        qty = line.get("quantity")
        line["unit_price"] = dong(price) if price else None
        line["amount"] = dong(price * Decimal(str(qty))) if price and positive(qty) else None
        name = line["name"]
        if line["amount"] is None:
            missing.append(line["code"] or name)
        else:
            known = True
            projected += line["amount"]
        if line["price_basis"] == "confirmed" and line["amount"] is not None:
            confirmed += line["amount"]
            unit = line["unit"].lower()
            sent.append(f"{name} giá {fmt(line['unit_price'])}/{unit}, {qty} {unit} là {fmt(line['amount'])}, đã gồm VAT.")
        else:
            estimates |= line["amount"] is not None
            waiting.append((f"{qty} {line['unit'].lower()} " if positive(qty) else "") + name)
    shipping = result.get("shipping_gross")
    if type(shipping) not in (int,float) or shipping < 0:
        shipping = None
    greeting = "Dạ" + (" anh/chị " + result["customer"] if result.get("customer") else "") + ","
    parts = [greeting, *sent]
    if waiting:
        parts.append("Em đang kiểm tra thêm giá và khả năng giao " + ", ".join(waiting) + ".")
    elif known:
        parts.append(f"Tổng tiền hàng đã gồm VAT là {fmt(confirmed)}.")
    if shipping is not None:
        parts.append(f"Phí giao hàng {fmt(shipping)}." if shipping else "Miễn phí giao hàng.")
        if known and not waiting and shipping:
            parts.append(f"Tổng thanh toán {fmt(confirmed + shipping)}.")
    elif sent:
        parts.append("Em sẽ xác nhận thêm phí giao hàng.")
    question = result.get("customer_question") or ""
    if question and not re.search(r"\d|giá vốn|lợi nhuận|NCC|duyệt|CRM|AMIS|giá mua|nhà cung cấp", question, re.I):
        parts.append(question)
    result["retail"] = dict(confirmed=confirmed, projected=projected if known else None,
                            estimates=estimates, missing=missing, shipping=shipping,
                            zalo=" ".join(parts) if result["lines"] else "")
    result["totals"] = dict(before_vat=None, vat=None, total=confirmed+shipping if known and not waiting and shipping is not None else None)
    if result["status"] == "done" and (missing or estimates or result["questions"] or result["pending"]):
        result["status"] = "need_info"
