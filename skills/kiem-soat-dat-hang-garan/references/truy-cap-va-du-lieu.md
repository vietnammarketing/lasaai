# Đường dẫn và kiểm tra trên máy Kế toán

## Cài và kiểm tra trình duyệt

1. Giải nén **Kiem-soat-dat-hang-GARAN.zip**. Đặt nguyên thư mục `kiem-soat-dat-hang-garan` vào `%USERPROFILE%\.codex\skills` trên Windows, hoặc vào thư mục `skills` trong `CODEX_HOME` nếu máy đã cấu hình riêng. Giữ thư mục `references` bên cạnh `SKILL.md`.
2. Mở lại Codex và dùng câu thử “Dùng $kiem-soat-dat-hang-garan để kiểm tra quyền truy cập và tra soát yêu cầu GA RAN. Chỉ đọc dữ liệu.” Dùng hồ sơ Chrome và tài khoản do công ty cấp cho nhân sự Kế toán.

| Mục | Link | Kiểm tra trên máy nhận |
| --- | --- | --- |
| AMIS Quy trình | [LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150) | Thử lọc tiêu đề và mở một ID đã biết trong [Tất cả lượt chạy](https://amisapp.misa.vn/process/execute/1) nếu hàng đợi trống. Kiểm tra công ty LASA, cột Công việc và Hoạt động. |
| MISA Kế toán | [Mua hàng → Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Xác nhận CSDL **2024 - lasa (CT)**, tra một ID hoặc số DMH đã biết và kiểm tra có mẫu in **MauDonMuaHang**. |
| AMIS CRM | [Danh sách đơn bán](https://amisapp.misa.vn/crm/sale-order/list) | Dùng ô **Tìm kiếm thông minh** theo số đơn bán. Mở đơn khớp và xem bảng hàng hóa. |
| Zalo | [Zalo Web](https://chat.zalo.me/) | Mở đúng hai nhóm được giao, xem lịch sử và kiểm tra danh sách gắn thẻ khi cần. Dùng dữ liệu đã có để kiểm tra quyền đọc. |

Các link yêu cầu phiên đăng nhập và quyền riêng của tài khoản Kế toán. Quyền trên máy lập không xác nhận quyền trên máy nhận.

## Máy chủ và thư mục

Trong tài liệu LASA, ổ `Z:` ánh xạ tới `\\lasaserver\DATA`. Dùng UNC cùng đường dẫn con khi máy nhận chưa ánh xạ ổ hoặc dùng ký tự ổ khác.

| Mục | Đường dẫn |
| --- | --- |
| Dữ liệu chung | `Z:\00. DU LIEU CHUNG` hoặc `\\lasaserver\DATA\00. DU LIEU CHUNG` |
| Nguồn báo giá GARAN cập nhật | `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC` |
| Nguồn báo giá qua UNC | `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC` |
| Lưu PDF theo tháng/năm của ngày đơn hàng | `Z:\07.DU LIEU THU MUA\00. DON MUA HANG <NĂM>\THANG <MM>.<NĂM>` |
| Ví dụ UNC tháng 12/2026 | `\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026` |
| Thư mục bàn giao ZIP | `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán` |
| Thư mục ZIP qua UNC | `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán` |

- Mở thư mục báo giá và mở thử tệp GARAN. Tìm theo **GA RAN**, **GARAN** hoặc mã **KH002508**. Kiểm tra quyền mở thư mục tháng và thư mục kỹ năng. Xác minh quyền lưu bằng lần lưu PDF nghiệp vụ được giao đầu tiên và mở lại bản trên server.
- Nếu chưa vào được UNC, kiểm tra kết nối mạng công ty hoặc phương thức truy cập nội bộ đã cấp. Báo cụ thể đường dẫn, máy và lỗi. Khi đã xuất được PDF nhưng chưa vào được thư mục tháng, giữ bản tạm có tên chuẩn trong thư mục kết quả của công việc và báo đường dẫn đang lưu.
