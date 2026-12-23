---
name: kiem-soat-dat-hang-cov
description: Tra soát yêu cầu đặt hàng COV VINA của LASA ở bước THU MUA ĐẶT HÀNG, đối chiếu mã COV_ và giá mua chưa VAT, lập hoặc tìm lại đơn trong MISA, xuất PDF ra Desktop và bàn giao qua Zalo theo phạm vi được giao.
---

# Kiem-soat-dat-hang-COV

Dùng [đường dẫn và cách kiểm tra quyền](references/duong-dan-va-truy-cap.md) khi bắt đầu trên máy hoặc tài khoản khác. Dùng [các bước thao tác](references/thu-mua-cov.md) để đối chiếu yêu cầu, lập đơn và bàn giao.

1. Với lượt tra soát, lọc đúng quy trình **ĐẶT HÀNG COV** trong AMIS và chỉ mở ID ở bước **THU MUA ĐẶT HÀNG**. Với yêu cầu đích danh một ID, xem đúng hồ sơ và xác minh nhà cung cấp COV VINA. ID của quy trình khác chỉ xử lý theo chỉ định riêng. Nếu chỉ được hỏi tình trạng, dừng sau khi xác minh và báo kết quả.
2. Dùng nguyên mã hàng đã ghi trong AMIS, thường nằm ở ghi chú **SET UP MÃ**. Mọi mã COV bắt đầu bằng `COV_`, ví dụ `COV_NON_E001_XD`. Chọn tên hàng MISA theo đúng mã. Dùng STT trên ảnh của sale để tra đúng dòng báo giá COV hiện hành trên máy chủ. Dùng **GIÁ MỚI**, hoặc **GIÁ CŨ** của cùng dòng nếu ô giá mới trống. Cả hai là giá mua chưa VAT. Màu chỉ là thông tin tham chiếu khi đã có mã.
3. Trong MISA Kế toán, dùng cơ sở dữ liệu **2024 - lasa (CT)** và NCC **KH003789 – COV VINA**. Tìm theo ID trước khi tạo. Dùng lại đơn khớp và thực hiện phần còn thiếu. Với ID vướng, ghi rõ dữ liệu cần xác minh và tiếp tục các ID còn lại.
4. Khi được giao lập đơn, đối chiếu thông tin rồi cất và xác minh số đơn. Xuất mẫu **MauDonMuaHang**, kiểm tra PDF và lưu vào **Desktop của người thao tác** với tên `ID-Số đơn mua-Tên sale-Kho nhận.pdf`.
5. Khi được giao gửi, tra lịch sử từng nhóm để tránh trùng. Lượt COV đầy đủ gửi PDF vào **ĐƠN HÀNG MUA AI** và **LASA - COV (KINH DOANH)**. Trong nhóm COV, chọn thẻ **@COV Anh Thái** và ghi **LASA gửi đơn hàng ạ**. Nếu yêu cầu chỉ gửi NCC, thực hiện tại nhóm COV. Xác minh tệp và lời nhắn xuất hiện sau khi gửi.

Lịch COV đã thống nhất chạy mỗi 30 phút từ 09:00 đến 16:00, gồm hai mốc đầu và cuối, thứ Hai đến thứ Bảy theo giờ Việt Nam. Trước khi chạy từ máy mới, kiểm tra phạm vi trong lịch đang bật hoặc chỉ định của người giao việc. Lịch COV đầy đủ gồm tra soát, lập đơn đủ dữ liệu và gửi hai nhóm. Với lượt chỉ tra soát, báo kết quả sau khi kiểm tra. Chuyển bước AMIS, phê duyệt và thanh toán thuộc người phụ trách.
