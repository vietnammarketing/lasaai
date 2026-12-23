---
name: kiem-soat-dat-hang-hans
description: Tra soát yêu cầu đặt hàng Hans của LASA ở bước THU MUA ĐẶT HÀNG, đối chiếu mã HANS_, giá chưa VAT và hai pháp nhân trên Google Sheets, lập và cất đơn mua MISA, lưu PDF và gửi qua Zalo khi được giao.
---

# Kiểm soát đặt hàng Hans

- Dùng cho yêu cầu Hans có trạng thái **Đang thực hiện** và công việc hiện tại đúng **THU MUA ĐẶT HÀNG**. Các bước trước đó thuộc người phụ trách AMIS. Tìm theo ID và kiểm tra trạng thái trước khi xử lý.
- Nếu yêu cầu chỉ tra soát hoặc chạy theo lịch tra soát Hans, đọc và báo thay đổi cần xử lý. Khi được giao lập đơn, xử lý cả **Cất** trên MISA. Khi được giao gửi, tiếp tục đến PDF và các nhóm Zalo theo quy trình. Chuyển bước AMIS thuộc người phụ trách.
- Lấy mã hàng từ danh mục **đang sử dụng** trong MISA **2024 - lasa (CT)**. Hàng nhập từ Hans có mã bắt đầu bằng `HANS_`, ví dụ `HANS_16LU_405`. Đối chiếu model, size và quy cách với yêu cầu trước khi chọn mã.
- [Bảng giá Hans hiện hành](https://docs.google.com/spreadsheets/d/14lRSh_E6NsoFMYt_-JwaTxhLUaR0tZQm_t2B1tIFoAY/edit?gid=0#gid=0) xác định pháp nhân theo cột C và giá chưa VAT theo cột D. Tìm theo model ở cột B. Khi được giao lập đơn và một ID có hàng của cả hai pháp nhân, chủ động tách, cất từng đơn và lưu từng PDF theo cùng ID.
- Đọc [Quy trình theo ID](references/quy-trinh-theo-id.md) để tra soát, lập và cất đơn, xuất PDF, gửi và bàn giao. Đọc [Cài đặt và kiểm tra truy cập](references/truy-cap-va-du-lieu.md) khi bàn giao sang máy khác, cần đường dẫn hoặc gặp lỗi truy cập.
