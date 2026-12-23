---
name: lasa-kiem-tra-ton-kho-va-hang-nk
description: "Kiểm tra hàng LASA có thể bán hoặc giao ngay theo mã và size trên AMIS CRM, đối chiếu các lô hàng nhập khẩu, tính số còn thiếu và đề xuất lấy hàng theo kho ưu tiên. Dùng khi sale hỏi tồn HCM, HN, hàng sẵn ở đâu hoặc hàng đang về theo PO."
---

# Kiểm tra tồn kho và hàng NK

Trả lời được đơn giao ngay bao nhiêu, lấy ở kho nào, thiếu size nào và hồ sơ lô nhập nào có đúng hàng. Tra trong AMIS bằng phiên làm việc có quyền của người dùng. Phạm vi của kỹ năng là tra cứu và lập báo cáo. Khi dùng biểu mẫu thêm đơn để xem tồn, hủy biểu mẫu sau khi tra.

## 1. Xác nhận mặt hàng

- Tách yêu cầu thành từng dòng mẫu, màu hoặc phiên bản, size và số lượng khách cần. Áp dụng thay đổi màu hoặc size người dùng đã chốt cho từng dòng. Đối chiếu tổng số lượng với yêu cầu hoặc ảnh khách gửi.
- Xác nhận SKU theo size trên CRM và giữ cách ghi size của khách trong bảng. Nếu có quy đổi, dùng danh mục CRM. Ví dụ Worket ZB-142B size 250 là EU 40, mã `WK_142_40`.
- Áp dụng các tên đã chốt dưới đây. Với tên mới, nếu danh mục còn nhiều mã phù hợp và việc chọn mã làm thay đổi kết quả, nêu rõ mã đang dùng hoặc xin xác nhận khi chưa thể xác định.

| Tên thường ghi | Mã hoặc tên để tra |
|---|---|
| Ziben 142N hoặc 142B | Worket ZB-142B. Tra thẳng 142B khi gặp 142N. |
| Batto hoặc Balto | Jogger BALTO xanh (NAV), nhóm `JG_BT_NA_…`. |
| Dakar nâu | Jogger DAKAR 019. |
| Dakar đen | Jogger DAKAR 018. |
| Jogger X1100 | Jogger X1100N, nhóm `JG_1100N_CC_…`. |

## 2. Tra tồn để giao ngay

1. Mở **Đơn hàng → Thêm → Chọn hàng hóa** để vào bảng **Chọn hàng hóa kèm tồn kho**. Dùng cửa sổ **Tra cứu hàng tồn kho** nếu CRM đã mở sẵn. Lọc theo SKU hoặc nhóm SKU đã xác nhận, đọc đúng các size cần. [AMIS CRM – Đơn hàng](https://amisapp.misa.vn/crm/sale-order/list)
2. Chọn từng kho **HCM – Kho HCM** và **HN – Kho HN**. Kiểm tra tên kho đang chọn và đợi kết quả cập nhật sau mỗi lần đổi kho. Ghi cột **SL có thể đặt**. Đối chiếu **Số lượng tồn** và **SL đã đặt chưa giao** khi cần giải thích chênh lệch. Nếu cần tìm hàng ở kho khác, rà bằng **Tất cả kho** rồi mở từng kho liên quan để xác nhận vị trí.
3. Khi người dùng chỉ định kho ưu tiên, tính theo từng size. Lấy từ kho ưu tiên tối đa bằng số khách cần và số có thể đặt ở đó. Lấy phần còn thiếu từ kho còn lại trong giới hạn số có thể đặt của kho đó. Nếu kho ưu tiên đủ đơn, đề xuất lấy toàn bộ ở kho đó. Nếu chỉ tra tồn, gửi số của hai kho. Nếu phải chốt phương án và cả hai kho đều có hàng nhưng chưa có ưu tiên, xin người dùng chỉ định kho.

## 3. Tra hồ sơ nhập khẩu

1. Mở các lô người dùng chỉ định hoặc các lô liên quan gần nhất của đúng hãng trong phạm vi tra cứu, gồm cả lô về kho còn lại. Tìm theo tiêu đề và cách gọi nội bộ. Ví dụ Worket PO005 và PO006 có thể ghi là **Ziben 005.26** và **Ziben 006.26**. [AMIS Quy trình – LASA BP Nhập khẩu](https://amisapp.misa.vn/process/execute/view/1060)
2. Đọc danh sách hàng chi tiết. Nếu hồ sơ dẫn sang bảng đặt hàng, packing list hoặc chứng từ đính kèm, mở tệp và xác minh đúng mã, phiên bản, size và số lượng. Ghi kho nhận, trạng thái và mốc dự kiến hoặc thực tế nếu hồ sơ có ghi. Chỉ xác nhận hàng đã về kho khi có thông tin nhập kho hoặc chứng từ tương ứng.
3. Ghi **0** cho một size khi danh sách đầy đủ của lô xác nhận size đó không có. Ghi **Chưa xác nhận** nếu thiếu danh sách, chưa đọc được chứng từ hoặc chỉ có bình luận. Khi có nhiều lô đã xác nhận có hàng phù hợp, lập cột riêng cho từng lô. Dùng số CRM để tính giao ngay và giữ số theo hồ sơ nhập ở cột lô.

## 4. Trả bảng kết quả

| Tên SP | SL ĐẶT | HCM | HN | Thiếu | Đang về 156 HN | Đang về 159 HCM |
|---|---:|---:|---:|---:|---:|---:|
| Tên mẫu và size | Nhu cầu | SL có thể đặt | SL có thể đặt | Thiếu để giao ngay | SL theo hồ sơ | SL theo hồ sơ |
| **Tổng** | | | | | | |

- Giữ thứ tự **Tên SP → SL ĐẶT → HCM → HN → Thiếu → Đang về**. Ghi mẫu và size chung trong **Tên SP**. Mỗi lô một cột sau **Thiếu**, đặt tên **Đang về [số lô] [kho nhận]**, ví dụ **Đang về 158 HN**. Nếu biết lô nhưng chưa rõ kho, ghi **chưa rõ kho** trong tiêu đề. Nếu chưa xác nhận được lô, dùng cột **Đang về** và ghi **Chưa xác nhận**.
- Tính **Thiếu** từng dòng bằng `MAX(0, SL ĐẶT − HCM − HN)` và hiển thị **–** khi đủ. Cộng riêng từng cột, đặc biệt cộng số thiếu theo từng size. **Giao ngay = Tổng SL ĐẶT − Tổng Thiếu**. Số HCM và HN trong bảng là số CRM có thể đặt. Nếu cần phối hợp kho, ghi phương án lấy theo size dưới bảng.
- Mở đầu bằng số giao ngay, kho lấy hàng và phần còn thiếu. Ghi ngày tra, trạng thái thực tế của từng lô và liên kết nguồn dưới bảng. Dùng đơn vị đôi cho giày. Nếu thiếu quyền truy cập hoặc thiếu dữ liệu, báo phần chưa xác minh và giữ các số đã kiểm tra.

Xem [ví dụ đối chiếu và phân bổ](references/vi-du-bao-cao.md) khi cần kiểm tra cách trình bày nhiều lô hoặc cách tính giao ngay theo kho ưu tiên.
