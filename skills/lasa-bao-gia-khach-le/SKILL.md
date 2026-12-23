---
name: lasa-bao-gia-khach-le
description: Báo giá nhanh cho khách lẻ LASA mua dùng cá nhân hoặc gia đình. Tra giá bán lẻ, tồn kho và soạn lời báo giá để Kinh doanh trả lời Zalo. Lập file ngoại lệ sau khi duyệt bảng sơ bộ.
---

# Báo giá khách lẻ LASA

## Kiểm tra lần đầu trên máy Kinh doanh

Khi cài xong và gọi kỹ năng lần đầu, hoặc khi đổi máy, tài khoản hay ổ mạng, chạy [kiểm tra máy và thư mục báo giá](references/tra-cuu-va-bao-so-bo.md#kiểm-tra-máy-khi-cài-kỹ-năng). Công cụ PowerShell đi kèm tự tìm ổ đang gắn dữ liệu chung LASA, có thể là Z:, W: hoặc ký tự khác. Kiểm tra chỉ dùng số báo giá để tham chiếu.

Tất cả file báo giá phát sinh, gồm bản nháp và bản xuất PDF, lưu dưới `10. DU LIEU CHUNG LASA\09. BÁO GIÁ` trên dữ liệu chung LASA, đúng nhánh năm/tháng. Tra số mới nhất trước khi điền số và kiểm tra lại ngay trước khi lưu.

## Báo giá nhanh cho khách lẻ

- Dùng cho cá nhân mua dùng cá nhân hoặc gia đình. Tập trung vào đúng mã, Size, màu, số lượng và kho khách cần lấy. Khi cần báo phí giao, xác nhận nơi nhận và điều kiện giao. Chỉ hỏi thông tin công ty, hóa đơn hoặc người báo giá khi đầu ra thực sự cần các trường này.
- Dùng giá bán lẻ đã ấn định trên CRM đúng mã. Với mã chưa có giá bán lẻ, dùng quy định bán lẻ LASA lấy giá mua chưa VAT để chọn hệ số. Báo giá có VAT theo quy định đã chốt và ghi rõ tổng đã gồm VAT. Tách phí vận chuyển đã xác nhận thành dòng riêng. Giá vận chuyển chưa xác nhận được ghi là đang chờ. Nếu khả dụng thiếu, nêu số giao được theo Size và phần còn thiếu.
- Đầu ra thường là bảng sơ bộ ngắn cho nhân sự và một đoạn tin nhắn Zalo sẵn để họ kiểm tra rồi sử dụng. Nội dung gửi khách gồm hàng/Size, số lượng, số tiền đã gồm VAT, khả năng và phí giao đã xác nhận. Dùng ngôn ngữ dễ hiểu, tránh đưa giá mua, nguồn NCC, mức lợi nhuận hoặc nội dung chờ duyệt vào tin nhắn gửi khách. Nếu còn điểm phải chốt, trả bản nháp cho nhân sự với ghi chú rõ ràng.
- Dùng Zalo đang đăng nhập chỉ để đọc yêu cầu khi được giao tra nguồn hoặc khi đó là đầu vào đã chỉ định. Sau bảng sơ bộ, lập Excel/PDF chỉ khi người yêu cầu thực sự cần file và đã cho lệnh tạo. Giữ tên, địa chỉ hoặc thông tin hóa đơn chưa cung cấp ở trạng thái trống khi phù hợp với mẫu.

Khi cần tra giá mua hoặc ảnh từ NCC, bắt đầu ở bảng Excel hiện hành trong phần [Nguồn hàng và bảng giá trên máy chủ](references/tra-cuu-va-bao-so-bo.md#nguồn-hàng-và-bảng-giá-trên-máy-chủ). Từ dòng khớp, dùng mã nguồn để mở đúng PDF/Excel gốc khi cần ảnh, điều kiện hoặc xác minh.

## Hai bước xử lý

1. **Báo sơ bộ trong chat.** Đọc [Tra nguồn và trình bảng báo giá](references/tra-cuu-va-bao-so-bo.md). Tra phần đã đủ dữ liệu và trình bàn giao theo bảng. Ghi tổng tiền có VAT, các dòng chưa chốt và những thông tin thực sự cần bổ sung. Nêu kho và khả năng giao cho người yêu cầu.
2. **Lập file sau khi duyệt.** Kể cả khi yêu cầu đầu tiên nói lập Excel hoặc PDF, hãy trình bảng sơ bộ trước. Chỉ tạo file, cấp số và lưu sau khi người dùng duyệt bảng và yêu cầu làm file. Khi đã có lệnh lập file dựa trên bảng trình trước đó, tiếp tục theo [File mẫu, cột và nơi lưu](references/file-mau-va-luu-tru.md). Nếu thay đổi mã, giá, SL, thuế hoặc điều khoản làm đổi nội dung đã duyệt, trình lại phần thay đổi để chốt trước khi xuất.

Lấy đúng thông tin Kinh doanh đã xác nhận. Chỉ gộp câu hỏi về các điểm còn thiếu hoặc mâu thuẫn ảnh hưởng đến báo giá. Báo giá, tạo khách hàng, lên đơn và gửi tin cho khách là những thao tác được yêu cầu riêng.
