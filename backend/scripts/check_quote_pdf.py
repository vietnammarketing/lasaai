"""Kiểm tra PDF đã xuất trước khi đưa lên thư mục tháng."""
import re
import sys
from pypdf import PdfReader


def check(path, number, total):
    pdf = PdfReader(path)
    text = "\n".join(page.extract_text() for page in pdf.pages)
    if not pdf.pages or number not in text or "TỔNG CỘNG" not in text:
        raise ValueError("PDF thiếu số hoặc tổng cộng")
    if any(key in text for key in ("_x000a_", "#VALUE!", "#REF!", "Giá mua vào", "Nguồn giá / NCC", "###")):
        raise ValueError("PDF có lỗi hiển thị hoặc chứa bảng nội bộ")
    amount = re.search(r"TỔNG CỘNG\s*([\d.,]+)", text)
    if not amount or re.sub(r"\D", "", amount[1]) != total:
        raise ValueError("Tổng PDF khác bảng đã duyệt")
    if sum(len(page.images.keys()) for page in pdf.pages) < 2:
        raise ValueError("PDF thiếu ảnh logo hoặc dấu")
    print(len(pdf.pages))


if __name__ == "__main__":
    check(*sys.argv[1:])
