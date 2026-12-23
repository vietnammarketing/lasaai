---
name: lasa-bao-gia-khach-thuong-mai
description: Báo giá cho khách thương mại của LASA mua để bán lại hoặc phân phối. Tra giá thương mại được duyệt trên CRM hoặc bảng giá riêng, trình bảng sơ bộ, lập file theo mẫu khi được duyệt.
---

# Báo giá khách thương mại LASA

## Kiểm tra lần đầu trên máy Kinh doanh

Khi cài xong và gọi kỹ năng lần đầu, hoặc khi đổi máy, tài khoản hay ổ mạng, chạy [kiểm tra máy và thư mục báo giá](references/tra-cuu-va-bao-so-bo.md#kiểm-tra-máy-khi-cài-kỹ-năng). Công cụ PowerShell đi kèm tự tìm ổ đang gắn dữ liệu chung LASA, có thể là Z:, W: hoặc ký tự khác. Kiểm tra chỉ dùng số báo giá để tham chiếu.

Tất cả file báo giá phát sinh, gồm bản nháp và bản xuất PDF, lưu dưới `10. DU LIEU CHUNG LASA\09. BÁO GIÁ` trên dữ liệu chung LASA, đúng nhánh năm/tháng. Tra số mới nhất trước khi điền số và kiểm tra lại ngay trước khi lưu.

## Xác định khách và bảng giá

- Dùng cho khách mua để bán lại hoặc phân phối theo nhóm Kinh doanh đã xác nhận. Nếu hồ sơ CRM đã có, tra đúng khách và đối chiếu mã số thuế, mã/tên CRM hoặc cấp đại lý theo thông tin đã bàn giao. Hỏi lại khi chưa xác định được khách thuộc bảng nào hoặc có giá riêng đang áp dụng.
- Tìm **giá thương mại** đã ấn định trong CRM cho đúng đối tượng, mã, Size/biến thể và mức số lượng. Đối chiếu bảng thương mại ngoài CRM do LASA phê duyệt khi CRM chưa có giá thương mại rõ ràng, người phụ trách chỉ định file, hoặc cần đối chứng. Tra hiệu lực theo ngày đặt/giá áp dụng, MOQ, đơn vị tính, thuế và điều kiện giao. Dùng giá đã được duyệt theo khách. Nếu hai nguồn cùng điều kiện mâu thuẫn, nêu chênh lệch và hỏi Kinh doanh chọn nguồn.
- Nếu chỉ tra thấy giá bán lẻ CRM, giá mua hoặc giá mua từ NCC, ghi đang chờ giá thương mại đã duyệt. Đối chiếu giá vốn chưa VAT và nêu cảnh báo dưới **6%** trên giá vốn đã được LASA xác nhận. Đề nghị chốt mức giá trước khi phát hành.
- Trình bảng sơ bộ kèm mức giá theo số lượng, kho, thiếu hàng, hiệu lực, chiết khấu/phí giao hoặc công nợ nếu đã xác minh. Với file, ưu tiên điều khoản đã duyệt riêng theo khách hoặc đơn. Dùng mặc định 3.1/5.1 của mẫu khi không có chỉ định riêng và lịch giao đáp ứng. Nếu chỉ xin giá nhanh, có thể kết thúc ở bảng sơ bộ mà người yêu cầu dùng để trả lời.

Khi cần tra giá mua hoặc ảnh từ NCC, bắt đầu ở bảng Excel hiện hành trong phần [Nguồn hàng và bảng giá trên máy chủ](references/tra-cuu-va-bao-so-bo.md#nguồn-hàng-và-bảng-giá-trên-máy-chủ). Từ dòng khớp, dùng mã nguồn để mở đúng PDF/Excel gốc khi cần ảnh, điều kiện hoặc xác minh.

## Hai bước xử lý

1. **Báo sơ bộ trong chat.** Đọc [Tra nguồn và trình bảng báo giá](references/tra-cuu-va-bao-so-bo.md). Tra phần đã đủ dữ liệu và trình bàn giao theo bảng. Ghi tổng tiền có VAT, các dòng chưa chốt và những thông tin thực sự cần bổ sung. Nêu kho và khả năng giao cho người yêu cầu.
2. **Lập file sau khi duyệt.** Kể cả khi yêu cầu đầu tiên nói lập Excel hoặc PDF, hãy trình bảng sơ bộ trước. Chỉ tạo file, cấp số và lưu sau khi người dùng duyệt bảng và yêu cầu làm file. Khi đã có lệnh lập file dựa trên bảng trình trước đó, tiếp tục theo [File mẫu, cột và nơi lưu](references/file-mau-va-luu-tru.md). Nếu thay đổi mã, giá, SL, thuế hoặc điều khoản làm đổi nội dung đã duyệt, trình lại phần thay đổi để chốt trước khi xuất.

Lấy đúng thông tin Kinh doanh đã xác nhận. Chỉ gộp câu hỏi về các điểm còn thiếu hoặc mâu thuẫn ảnh hưởng đến báo giá. Báo giá, tạo khách hàng, lên đơn và gửi tin cho khách là những thao tác được yêu cầu riêng.
