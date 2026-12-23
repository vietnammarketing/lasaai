---
name: kiem-soat-dat-hang-khac
description: Tra soát và lập đơn mua LASA theo ID AMIS cho nhà cung cấp thuộc luồng Đặt hàng khác. Đối chiếu mã, báo giá và hồ sơ MISA, xuất PDF, gửi đúng người khi được giao, ghi nhận hoàn tất. Dùng khi Kế toán tiếp nhận một ID hoặc tra lại đơn mua đã có.
---

# Kiem-soat-dat-hang-khac

Dùng cho **LASA - Đặt hàng khác** và các yêu cầu mua lẻ thuộc luồng này. Hans, 3TK, Achison, COV, Ga Ran và Hưng Hà có quy trình riêng. Tiếp nhận theo ID hoặc danh sách được giao, không tạo lịch tự động cho luồng này.

- Khi chuyển máy, cần kiểm tra quyền hoặc tìm nguồn dữ liệu, đọc [Đường dẫn, cài đặt và kiểm tra truy cập](references/truy-cap-va-du-lieu.md).
- Khi thực hiện hoặc tiếp tục một ID, đọc [Quy trình thao tác từ AMIS đến Zalo](references/thao-tac-theo-id.md).

## Quyết định trước khi làm

1. Xác định phạm vi được giao: tra soát, lập đơn và lưu PDF, hay gửi PDF. Tra soát kết thúc bằng báo cáo. Lập đơn gồm xuất và lưu PDF. Gửi Zalo theo yêu cầu hoặc ủy quyền cụ thể đã chốt. Chuyển bước AMIS, phê duyệt và thanh toán thuộc người phụ trách.
2. Mở đúng ID. Lấy NCC từ dòng **Nhà cung cấp**, đối chiếu pháp nhân và mã MISA. Chỉ lập đơn khi ở **THU MUA ĐẶT HÀNG**. Ở **SET UP MÃ**, báo đang chờ Kinh doanh/người thiết lập mã. Các ID đủ điều kiện vẫn tiếp tục.
3. Ưu tiên mã ghi trên ID sau khi khớp dòng hàng. Thiếu mã thì tra lịch sử mua của đúng NCC, chỉ dùng lại nếu một mã khớp đầy đủ và ghi số đơn cũ làm căn cứ. Nếu thiếu dữ liệu hoặc có nhiều mã khớp, báo đúng ID và dòng cần xác nhận.
4. Tra ID trong MISA trước khi tạo và trước khi cất. Tiếp tục từ đơn và PDF đúng đã có. Nếu hồ sơ có sai lệch hoặc chỉ khớp một phần, làm rõ trước khi lưu thay đổi.
5. Khi chưa biết **NCC nhận đơn, người nhận hoặc kênh gửi**, hỏi **nhân viên Kinh doanh đã tạo yêu cầu AMIS** và ghi rõ ID. Nếu chưa xác định được pháp nhân NCC, chờ ở bước lập đơn. Nếu pháp nhân và dữ liệu lập đơn đã đủ, có thể cất đơn và PDF, rồi chờ xác nhận để gửi. Không suy ra người nhận từ tên nhóm gần giống, từ tên khách hàng hoặc từ đơn của NCC khác.
6. Với việc có gửi, xác nhận tệp và lời nhắn đã tới đủ nhóm được giao trước khi bình luận đúng một chữ `done` trên ID. Kiểm tra lịch sử tin nhắn và bình luận khi tiếp tục một lượt dang dở.
