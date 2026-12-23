# Truy cập và dữ liệu dùng chung

## Các trang mở trên Chrome

| Trang | Kiểm tra bằng tài khoản Kế toán trên máy nhận |
| --- | --- |
| [AMIS Quy trình – LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150) | Mở được danh sách và thấy ô **Tìm kiếm theo ID, tiêu đề lượt chạy**. Xem được bước hiện tại trên danh sách và chi tiết của ID thuộc phạm vi. |
| [AMIS Kế toán – Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Chọn đúng CSDL **2024 - lasa (CT)**, vào **Mua hàng → Đơn mua hàng**. Kiểm tra quyền tìm, thêm, lưu và xuất theo mẫu **MauDonMuaHang**. |
| [AMIS CRM – Dây quai nón 3M 1990](https://amisapp.misa.vn/crm/product/view/22795/45) | Dùng khi cần đối chiếu mã trên CRM. Trang mẫu hiển thị **3M_1990_ACS**. Khi lập đơn, chọn mã đang sử dụng trong AMIS Kế toán. |
| [Zalo Web](https://chat.zalo.me/) | Tìm đúng hai nhóm **ĐƠN HÀNG MUA AI** và **LASA - ACHISON (CHỐT ĐƠN)**. Trong nhóm Achison, kiểm tra có thể chọn thành viên **Achison - Hoàng** từ danh sách gắn thẻ. |

Nếu trang yêu cầu đăng nhập hoặc xác minh, nhân sự phụ trách dùng tài khoản công ty để hoàn tất trên trình duyệt. Nếu thiếu quyền, báo rõ trang, nhóm hoặc tính năng cần cấp quyền. Dùng chế độ chỉ đọc trong lần kiểm tra truy cập, không tạo chứng từ thử hay gửi thử vào nhóm thật.

## Server LASA

Ổ `Z:\` trên máy nguồn trỏ đến `\\lasaserver\DATA`. Thư mục **Dữ liệu chung** trên server là `\\lasaserver\DATA\00. DU LIEU CHUNG`. Nếu máy nhận không có ổ Z: hoặc Z: trỏ sang nơi khác, dùng đường dẫn UNC bên dưới. Nếu không mở được UNC, nhờ IT kiểm tra kết nối mạng công ty và quyền thư mục.

### Nguồn báo giá Achison

- Ổ Z — `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC`
- UNC — `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC`

Kiểm tra mở được báo giá Achison trong thư mục này. Tại thời điểm bàn giao có tệp `2026.0825 - ACHISON - BGHT 3M _ACS.pdf`. Mỗi lần xử lý, tìm báo giá Achison đang áp dụng theo ngày hoặc hiệu lực ghi trên tài liệu. Dùng xác nhận mới hơn của người phụ trách khi xác nhận đó áp dụng cho đúng mã và điều kiện mua.

### Nơi lưu PDF đơn mua

- Tháng 12/2026 trên Z — `Z:\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026`
- Tháng 12/2026 qua UNC — `\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026`

Với tháng khác, xác minh thư mục năm và tháng đang dùng trong `\\lasaserver\DATA\07.DU LIEU THU MUA`. Kiểm tra nhân sự có quyền đọc và ghi vào thư mục đích. Chrome và công cụ tệp cần truy cập được cùng một đường dẫn tuyệt đối đến PDF. Tìm bản tải xuống theo vị trí tải về của Chrome trên máy đang dùng.

### Nơi nhận ZIP kỹ năng

- Ổ Z — `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán`
- UNC — `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán`

Giải nén ZIP vào thư mục kỹ năng người dùng `%USERPROFILE%\.agents\skills` hoặc thư mục `.agents\skills` của workspace dùng chung. Giữ nguyên thư mục `kiem-soat-dat-hang-achison` và các tệp bên trong. Mở phiên Codex mới, gọi `$kiem-soat-dat-hang-achison` và yêu cầu kiểm tra truy cập trước khi xử lý đơn. [Hướng dẫn vị trí cài kỹ năng Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
