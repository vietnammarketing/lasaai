---
name: kiem-soat-dat-hang-garan
description: Tra soát yêu cầu ĐẶT HÀNG GA RAN trên AMIS, đối chiếu báo giá và lập đơn mua nội bộ trong MISA Kế toán, xuất PDF và bàn giao qua hai nhóm Zalo khi được giao.
---

# Kiểm soát đặt hàng GARAN

- Áp dụng cho **CÔNG TY TNHH GA RAN**, mã NCC **KH002508**, tại công ty LASA.
- Trên AMIS, lọc tiêu đề chứa **ĐẶT HÀNG GA RAN**, duyệt hết các trang và chỉ xử lý các ID có cột **Công việc** là **THU MUA ĐẶT HÀNG**. Nếu được giao một ID, xác minh bước hiện hành ngay trong chi tiết hồ sơ.
- Khi chỉ được yêu cầu tra soát, báo kết quả. Khi được giao lập đơn, đối chiếu hồ sơ, Báo giá NCC, CRM khi cần và MISA Kế toán. Kiểm tra trùng ID trước khi thêm và ngay trước khi cất. Đơn đã có thì tiếp tục phần còn thiếu.
- Chốt giá trước VAT theo đúng model, mã, màu, size và ĐVT. Kiểm tra VAT từng dòng. Gửi Zalo khi có đủ căn cứ về ủy quyền đặt mua và mức chi đã duyệt cho yêu cầu. Chuyển bước, phê duyệt và thanh toán do người phụ trách thực hiện.
- Dùng Chrome đã đăng nhập cho AMIS, MISA Kế toán, CRM và Zalo Web. Dùng công cụ tệp để đọc báo giá và lưu, kiểm tra PDF.
- Đọc [Đường dẫn và kiểm tra trên máy Kế toán](references/truy-cap-va-du-lieu.md) khi cài hoặc kiểm tra quyền truy cập, tìm báo giá hay lưu tệp. Đọc [Quy trình thực hiện](references/quy-trinh-garan.md) khi tra giá, lập đơn, xuất PDF hoặc giao đơn.
