---
name: kiem-soat-dat-hang-3tk
description: Tra soát yêu cầu đặt hàng NCC 3TK của LASA ở bước THU MUA ĐẶT HÀNG, đối chiếu báo giá, lập đơn trên AMIS Kế toán, xuất và lưu PDF, gửi đúng nhóm Zalo nếu được giao. Dùng được theo ID hoặc theo lượt tra soát 3TK.
---

# Kiểm soát đặt hàng 3TK

Đọc [Thiết lập, đường dẫn và kiểm tra quyền](references/truy-cap-va-du-lieu.md) khi bàn giao sang máy mới, tìm báo giá hoặc xác định nơi lưu. Đọc [Quy trình xử lý](references/quy-trinh.md) để tra soát, lập đơn, xuất PDF và gửi.

- Tra theo ID hoặc lọc tiêu đề chứa **ĐẶT HÀNG 3TK** trong **LASA - THU MUA ĐẶT HÀNG**. Chỉ mở yêu cầu đang ở bước **THU MUA ĐẶT HÀNG**. Chỉ lập đơn khi người dùng đã kiểm tra ID, có bằng chứng từ nhật ký chuyển bước hoặc xác nhận rõ theo ID.
- Ưu tiên báo giá đang có hiệu lực theo đúng model trong thư mục báo giá NCC thuộc **Dữ liệu chung**, rồi đối chiếu mã MISA, số lượng, ĐVT, size, thuế và kho. Cất trên CSDL **2024 - lasa (CT)** cho NCC **KH002505** khi được giao lập đơn. Tra ID trước khi tạo và trước khi cất.
- Dùng mẫu **MauDonMuaHang**, lưu cùng một bản PDF đã kiểm tra vào thư mục tháng và dùng bản đó cho từng nhóm Zalo được giao. Khi xử lý tiếp, tra DMH, PDF và lịch sử từng nhóm, rồi làm đúng phần còn thiếu.
- Giới hạn thao tác theo yêu cầu hiện tại. Khi được giao chỉ kiểm tra, kết thúc bằng kết quả tra soát. Chuyển bước, phê duyệt và thanh toán thuộc người phụ trách. Thao tác AMIS, CRM và Zalo trong tab Chrome. Đọc và lưu tệp bằng công cụ tệp chạy nền.
- Lịch nghiệp vụ hiện hành là mỗi 30 phút từ 08:00 đến 16:30, gồm lượt 16:30, thứ Hai đến thứ Bảy theo giờ Việt Nam. Lượt đã bắt đầu có thể tiếp tục khi cần xử lý nốt. Chỉ tạo, chuyển giao hoặc sửa lịch khi được yêu cầu riêng. Lượt định kỳ không có thay đổi thì giữ yên.

