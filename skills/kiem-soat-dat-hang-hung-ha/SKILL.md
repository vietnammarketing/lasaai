---
name: kiem-soat-dat-hang-hung-ha
description: Tra soát yêu cầu đặt hàng Hưng Hà của LASA theo ID AMIS, đối chiếu báo giá và lập đơn mua MISA, lưu và gửi PDF theo phạm vi được giao.
---

# Kiem-soat-dat-hang-Hung Ha

Áp dụng cho **ĐẶT HÀNG HƯNG HÀ** của LASA, nhà cung cấp **CÔNG TY TNHH BẢO HỘ LAO ĐỘNG HƯNG HÀ** (`KH003732`). Skill dùng được trên máy Kế toán có quyền vào AMIS, MISA Kế toán, Zalo Web và thư mục mạng tương ứng.

- Khi nhận ID hoặc yêu cầu **tra soát**, báo tình trạng hồ sơ và dữ liệu còn thiếu. Khi được giao **lên đơn**, thực hiện theo luồng lập đơn và gửi PDF đã chốt cho Hưng Hà, trong phạm vi chỉ dẫn của người giao việc. Khi được yêu cầu tiếp tục đơn cũ, đối chiếu chứng từ, PDF và lịch sử gửi rồi làm phần còn thiếu.
- Mở [hướng dẫn thao tác](references/quy-trinh.md) để tra AMIS, xác định giá, lập đơn MISA, lưu PDF và gửi Zalo. Mở [đường dẫn và kiểm tra truy cập](references/truy-cap.md) khi bàn giao sang máy khác hoặc có lỗi truy cập. Thư mục **TỔNG HỢP BÁO GIÁ NCC** trên ổ `Z:` là nguồn báo giá Hưng Hà đang được cập nhật.
- Giới hạn xử lý ở bước **THU MUA ĐẶT HÀNG** của đúng quy trình. Giá mặc định lấy từ cột **Giá buôn** theo mã/model và biến thể. Dùng ngoại lệ giá đúng phạm vi người dùng đã xác nhận. Đối chiếu VAT từng dòng trước khi cất.
- Tìm theo ID trước khi thêm và kiểm tra lại trước khi cất. Kiểm tra từng nhóm Zalo theo ID hoặc DMH trước khi gửi. Việc phê duyệt, chuyển bước AMIS và thanh toán thuộc người phụ trách.
- Báo ID, số DMH, tổng tiền gồm VAT, đường dẫn PDF đã lưu và trạng thái của từng nhóm được giao gửi. Ghi rõ dữ liệu còn thiếu hoặc lỗi truy cập ảnh hưởng đến bước nào.
