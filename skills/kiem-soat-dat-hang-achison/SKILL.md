---
name: kiem-soat-dat-hang-achison
description: Tra soát yêu cầu ĐẶT HÀNG ACHISON của LASA ở bước THU MUA ĐẶT HÀNG, lên đơn Achison trên MISA, đối chiếu báo giá, lưu PDF vào server và gửi qua Zalo Web.
---

# Kiem-soat-dat-hang-Achison

Dùng Chrome với phiên đăng nhập của nhân sự Kế toán. Thao tác MISA và Zalo trên trình duyệt. Dùng công cụ tệp để đọc báo giá, đối chiếu PDF đã tải và lưu tệp trên server.

- Trên máy mới, chạy các bước kiểm tra trong [Truy cập và dữ liệu dùng chung](references/truy-cap.md).
- Với mỗi lượt, vào [LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150). Lọc tiêu đề chứa **ĐẶT HÀNG ACHISON** và xem hết các trang kết quả. Chỉ mở và xử lý các yêu cầu đang thực hiện có bước hiện tại chính xác là **THU MUA ĐẶT HÀNG** trên danh sách. Áp dụng cùng phạm vi khi tiếp tục đơn cũ hoặc gửi lại sau gián đoạn.
- Làm theo [Quy trình lên đơn, lưu PDF và gửi Zalo](references/quy-trinh.md). Dùng người lên yêu cầu làm **Nhân viên mua hàng**. Mã hàng nhập từ Achison luôn có đuôi thật là `_ACS`. Xác minh giá chưa VAT từ nguồn mới nhất được công ty cung cấp. Luôn tra ID trong MISA và tra ID trong từng nhóm Zalo trước khi tạo hoặc gửi.
- Nếu đã được giao chạy theo lịch, tra soát mỗi 30 phút, từ **08:00 đến 16:30**, gồm cả lượt 16:30, **thứ Hai đến thứ Bảy**, theo giờ Việt Nam. Việc cài kỹ năng trên máy khác không tự tạo lịch. Phối hợp với người phụ trách lịch hiện có trước khi chạy song song.
