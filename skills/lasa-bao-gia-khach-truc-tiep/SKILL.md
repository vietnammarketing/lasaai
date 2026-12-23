---
name: lasa-bao-gia-khach-truc-tiep
description: Báo giá cho khách sử dụng trực tiếp của LASA mua để trang bị cho nhân sự. Tra giá và tồn kho, trình bảng sơ bộ, lập file theo mẫu khi Kinh doanh duyệt.
---

# Báo giá khách sử dụng trực tiếp LASA

## Kiểm tra lần đầu trên máy Kinh doanh

Khi cài xong và gọi kỹ năng lần đầu, hoặc khi đổi máy, tài khoản hay ổ mạng, chạy [kiểm tra máy và thư mục báo giá](references/tra-cuu-va-bao-so-bo.md#kiểm-tra-máy-khi-cài-kỹ-năng). Công cụ PowerShell đi kèm tự tìm ổ đang gắn dữ liệu chung LASA, có thể là Z:, W: hoặc ký tự khác. Kiểm tra chỉ dùng số báo giá để tham chiếu.

Tất cả file báo giá phát sinh, gồm bản nháp và bản xuất PDF, lưu dưới `10. DU LIEU CHUNG LASA\09. BÁO GIÁ` trên dữ liệu chung LASA, đúng nhánh năm/tháng. Tra số mới nhất trước khi điền số và kiểm tra lại ngay trước khi lưu.

## Xác định khách và đầu ra

- Dùng nhóm khách **sử dụng trực tiếp** do Kinh doanh bàn giao, ví dụ doanh nghiệp mua để trang bị cho nhân sự. Lấy đúng người nhận báo giá, tình trạng có hồ sơ CRM, tên/mã hồ sơ, loại giá áp dụng và tên người phụ trách nếu cần file. Khi khách đã có hồ sơ, dùng thông tin trên đúng bản ghi đã xác nhận. Khi chưa có, dùng thông tin Kinh doanh cung cấp và để trống ô chưa có căn cứ.
- Với yêu cầu chỉ cần giá hoặc tổng tiền, trả bảng trong chat. Khi cần báo giá để trình duyệt, dùng tên doanh nghiệp, mã số thuế, thông tin liên hệ và địa chỉ đã xác minh. Chỉ hỏi những mục còn thiếu ảnh hưởng đến hồ sơ, giá, giao hàng hoặc file được yêu cầu.

## Chốt giá và điều khoản

- Dùng đúng loại giá Kinh doanh bàn giao. Nếu áp giá bán lẻ, dùng giá CRM đúng mã, hoặc xây dựng giá từ giá mua chưa VAT khi chưa có giá CRM. Nếu đã phê duyệt bảng giá hoặc mức khác riêng cho khách, dùng đúng mức, điều kiện và ghi nguồn. Hỏi lại nếu loại giá còn thiếu và lựa chọn có thể làm đổi báo giá.
- Rà cảnh báo theo loại giá áp dụng trên giá vốn chưa VAT đã xác nhận. Nêu giá, nguồn và chênh lệch cần duyệt nếu có. Trình đủ mã, Size, số lượng, tồn theo kho, tổng hàng, VAT, tổng thanh toán, điều khoản và phần chờ chốt.
- Với file theo mẫu, nếu chưa có chỉ định riêng thì dùng thanh toán **3.1** và giao hàng **5.1** khi dự kiến giao phù hợp. Xác nhận với Kinh doanh nếu điều khoản riêng mâu thuẫn, chưa có biến phù hợp hoặc tồn kho làm lịch giao lệch điều khoản dự kiến.

Khi cần tra giá mua hoặc ảnh từ NCC, bắt đầu ở bảng Excel hiện hành trong phần [Nguồn hàng và bảng giá trên máy chủ](references/tra-cuu-va-bao-so-bo.md#nguồn-hàng-và-bảng-giá-trên-máy-chủ). Từ dòng khớp, dùng mã nguồn để mở đúng PDF/Excel gốc khi cần ảnh, điều kiện hoặc xác minh.

## Hai bước xử lý

1. **Báo sơ bộ trong chat.** Đọc [Tra nguồn và trình bảng báo giá](references/tra-cuu-va-bao-so-bo.md). Tra phần đã đủ dữ liệu và trình bàn giao theo bảng. Ghi tổng tiền có VAT, các dòng chưa chốt và những thông tin thực sự cần bổ sung. Nêu kho và khả năng giao cho người yêu cầu.
2. **Lập file sau khi duyệt.** Kể cả khi yêu cầu đầu tiên nói lập Excel hoặc PDF, hãy trình bảng sơ bộ trước. Chỉ tạo file, cấp số và lưu sau khi người dùng duyệt bảng và yêu cầu làm file. Khi đã có lệnh lập file dựa trên bảng trình trước đó, tiếp tục theo [File mẫu, cột và nơi lưu](references/file-mau-va-luu-tru.md). Nếu thay đổi mã, giá, SL, thuế hoặc điều khoản làm đổi nội dung đã duyệt, trình lại phần thay đổi để chốt trước khi xuất.

Lấy đúng thông tin Kinh doanh đã xác nhận. Chỉ gộp câu hỏi về các điểm còn thiếu hoặc mâu thuẫn ảnh hưởng đến báo giá. Báo giá, tạo khách hàng, lên đơn và gửi tin cho khách là những thao tác được yêu cầu riêng.
