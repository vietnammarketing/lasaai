"""Đối chiếu giá theo công thức mẫu trước khi duyệt và xuất."""
from decimal import Decimal, ROUND_HALF_UP


def number(value):
    if type(value) not in (int, float) or not Decimal(str(value)).is_finite():
        raise ValueError("Thiếu dữ liệu số hoặc số không hợp lệ")
    return Decimal(str(value))


def validate(payload, preview=None):
    if not isinstance(payload, dict) or not payload.get("items"):
        raise ValueError("Thiếu bảng hàng")
    if payload.get("price_type") not in ("retail", "commercial"):
        raise ValueError("Cần xác nhận loại giá")
    for key in ("customer", "sales"):
        if not (payload.get(key) or {}).get("name", "").strip():
            raise ValueError("Thiếu tên khách hoặc người báo giá")
    if preview and (preview.get("customer") != payload["customer"]["name"] or len(preview["lines"]) != len(payload["items"])):
        raise ValueError("Khách hoặc số dòng khác bảng trình duyệt")
    for record in [payload, payload["sales"], payload["customer"], *payload["items"]]:
        if any(isinstance(v, str) and v.lstrip().startswith("=") for v in record.values()):
            raise ValueError("Không nhập công thức vào dữ liệu báo giá")
    subtotal = tax = Decimal(0)
    for i, item in enumerate(payload["items"]):
        if not all(str(item.get(k) or "").strip() for k in ("code", "description", "unit", "price_source")):
            raise ValueError(f"Dòng {i+1} thiếu mã, mô tả, ĐVT hoặc nguồn giá")
        qty = number(item.get("quantity"))
        vat = number(item.get("vat_rate"))
        if vat > 1:
            vat /= 100
        if qty <= 0 or not 0 <= vat <= 1:
            raise ValueError("SL hoặc VAT không hợp lệ")
        if item.get("approved_sell_price_ex_vat") is not None:
            price = number(item["approved_sell_price_ex_vat"])
        elif payload["price_type"] == "commercial":
            raise ValueError("Thiếu giá thương mại đã duyệt")
        elif item.get("crm_retail_price_inc_vat") is not None:
            price = number(item["crm_retail_price_inc_vat"]) / (1 + vat)
        else:
            cost = number(item.get("buy_price_ex_vat"))
            if cost <= 0:
                raise ValueError("Thiếu giá mua trước VAT")
            price = cost * retail_factor(cost) / 100
        rounded = price.quantize(Decimal("1E3" if price > 100000 else "1E2" if price >= 10000 else "1E1"), rounding=ROUND_HALF_UP)
        if rounded <= 0:
            raise ValueError("Chưa xác nhận giá bán")
        amount = rounded * qty
        subtotal += amount
        tax += amount * vat
        if preview:
            line = preview["lines"][i]
            if (line["code"], line["name"], line["unit"], number(line["quantity"]), number(line["unit_price"]), number(line["amount"])) != (item["code"], item["description"], item["unit"], qty, rounded, amount):
                raise ValueError(f"Dòng {i+1} khác bảng sơ bộ hoặc sai làm tròn")
    tax = tax.quantize(Decimal(1), rounding=ROUND_HALF_UP)
    if preview and any(number(preview["totals"][k]) != v for k,v in zip(("before_vat","vat","total"),(subtotal,tax,subtotal+tax))):
        raise ValueError("Tổng hoặc VAT khác công thức mẫu")
    return subtotal + tax



def retail_factor(cost):
    tiers = [(500000, 115), (100000, 120), (50000, 125), (20000, 130), (10000, 135), (0, 140)]
    return 112 if cost > 1000000 else next(f for limit, f in tiers if cost >= limit)
