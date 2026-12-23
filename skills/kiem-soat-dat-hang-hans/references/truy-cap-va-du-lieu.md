# Cài đặt và kiểm tra truy cập

## Cài trên máy Kế toán

1. Giải nén `Kiem-soat-dat-hang-Hans.zip`. Chép nguyên thư mục `kiem-soat-dat-hang-hans` vào `%USERPROFILE%\.codex\skills` trên Windows hoặc thư mục `skills` trong `CODEX_HOME` của máy nếu dùng vị trí tùy chỉnh. Giữ nguyên `SKILL.md`, `agents` và `references`.
2. Mở lại Codex, chọn `$kiem-soat-dat-hang-hans`. Ví dụ chạy thử “Dùng $kiem-soat-dat-hang-hans tra các yêu cầu Hans ở bước THU MUA ĐẶT HÀNG. Chỉ đọc và báo kết quả.” Kế toán có thể mở [Quy trình theo ID](quy-trinh-theo-id.md) để thao tác trực tiếp.
3. Dùng tài khoản được LASA cấp quyền. Xác minh theo bảng dưới từ máy nhận trước lượt xử lý thật đầu tiên.

| Mục | Đường dẫn | Kiểm tra từ máy nhận |
| --- | --- | --- |
| AMIS Quy trình | [Bộ lọc LASA - ĐẶT HÀNG HANS](https://amisapp.misa.vn/process/execute/custom/3747) · [Tất cả lượt chạy](https://amisapp.misa.vn/process/execute/1) | Kiểm tra đúng công ty LASA. Link riêng có thể chuyển về danh sách chung. Nếu chuyển hướng, vào **Tất cả lượt chạy**, tìm ID hoặc **HANS**, lọc **Đang thực hiện** và đối chiếu cột **Công việc**. Thử mở một ID đã biết để xác minh quyền xem chi tiết, bình luận và tệp. |
| MISA Kế toán | [Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Chọn **2024 - lasa (CT)**. Kiểm tra xem được **Đơn mua hàng**, tìm được đơn theo ID và thấy mẫu in **MauDonMuaHang** trên đơn có sẵn. Vào **Mua hàng → Hàng hóa, dịch vụ** để tra một mã **HANS_** đang sử dụng. Xác nhận quyền thêm và cất khi xử lý đơn thật được giao. |
| Giá và pháp nhân | [2026 - BANG GIA LUU HANH NOI BO](https://docs.google.com/spreadsheets/d/14lRSh_E6NsoFMYt_-JwaTxhLUaR0tZQm_t2B1tIFoAY/edit?gid=0#gid=0) | Mở **Trang tính1** và kiểm tra cột B **TÊN HÀNG**, cột C **NHÀ CUNG CẤP**, cột D **ĐƠN GIÁ CHƯA VAT**. Nếu báo thiếu quyền, nhờ chủ sở hữu cấp quyền xem cho tài khoản Kế toán. |
| Zalo | [Zalo Web](https://chat.zalo.me/) | Tìm đúng **ĐƠN HÀNG MUA AI** và **LASA - HANS**. Kiểm tra **Giày HANs Kha** trong thành viên nhóm hoặc danh sách `@`. Dùng lịch sử và danh sách thành viên để thử quyền truy cập. |

Phiên bàn giao đã đọc được Google Sheets, mở được MISA **2024 - lasa (CT)** và tìm thấy hai nhóm Zalo. Link AMIS riêng chuyển sang danh sách chung. Quyền truy cập trên máy nhận phụ thuộc tài khoản của nhân sự Kế toán.

## Máy chủ và nơi lưu file

Hồ sơ LASA ghi ổ `Z:` ánh xạ tới `\\lasaserver\DATA`. Có thể dán đường dẫn UNC vào thanh địa chỉ File Explorer nếu máy nhận dùng ký tự ổ khác hoặc chưa gắn ổ. Xác nhận ánh xạ và quyền trên máy nhận.

| Nguồn | Đường dẫn |
| --- | --- |
| Dữ liệu chung trên ổ Z | `Z:\00. DU LIEU CHUNG` |
| Dữ liệu chung theo UNC | `\\lasaserver\DATA\00. DU LIEU CHUNG` |
| PDF đơn mua theo ngày đơn hàng | `Z:\07.DU LIEU THU MUA\00. DON MUA HANG <NĂM>\THANG <MM>.<NĂM>` |
| Ví dụ PDF tháng 12/2026 theo UNC | `\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026` |
| Bảng giá PDF tháng 06/2026 để đối chiếu lịch sử | `Z:\05. DU LIEU QUAN LY\01. XÂY DỰNG GIÁ BÁN CÁC HÃNG\02. BG HANS\2026\06.2026\QUOTATION 2026 (1).pdf` |
| ZIP bàn giao trên ổ Z | `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-Hans.zip` |

Mở thư mục tháng, thử mở một PDF có sẵn và kiểm quyền ghi qua lần lưu chứng từ hợp lệ đầu tiên. Nếu File Explorer báo lỗi, kiểm tra kết nối mạng nội bộ hoặc cách truy cập từ xa do LASA cấp. Báo người phụ trách tên thư mục và thông báo lỗi nếu vẫn thiếu quyền. Chrome thường tải tệp xuống `%USERPROFILE%\Downloads` hoặc thư mục được đặt trong cài đặt Chrome. Có thể xem PDF vừa tải từ danh sách tải xuống trước khi đổi tên và chuyển lên server. Dùng Google Sheets cho báo giá hiện hành.
