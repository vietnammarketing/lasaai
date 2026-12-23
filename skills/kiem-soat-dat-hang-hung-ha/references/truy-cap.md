# Đường dẫn và kiểm tra truy cập trên máy Kế toán

## Ổ dữ liệu dùng chung

Dùng File Explorer trên máy Kế toán và dán từng đường dẫn vào thanh địa chỉ. Ổ `Z:` trỏ đến thư mục mạng `\\lasaserver\DATA`, đã xác minh bằng cách mở trực tiếp thư mục **2. BP Kế toán** qua đường dẫn UNC. Khi máy khác chưa có ổ `Z:`, thay phần `Z:` bằng `\\lasaserver\DATA`. Ví dụ, mở thư mục dữ liệu chung bằng `\\lasaserver\DATA\00. DU LIEU CHUNG`. Nếu cả hai cách đều lỗi, kiểm tra kết nối mạng công ty và quyền truy cập của tài khoản Windows với IT.

| Mục đích | Đường dẫn | Kiểm tra trên máy nhận |
| --- | --- | --- |
| Thư mục dữ liệu chung | `Z:\00. DU LIEU CHUNG` | Mở được và thấy thư mục `00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY`. |
| Nguồn báo giá Hưng Hà do LASA cập nhật | `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC` | Tìm và mở được tài liệu Hưng Hà. Kiểm tra phiên bản/ngày hiệu lực bên trong tài liệu. File Explorer đã hiển thị tệp `2026.0915 - HƯNG HÀ - BG NÓN VÀ ỦNG THÙY DƯƠNG` trong thư mục này. Khi làm đơn, kiểm tra có bản mới hơn đang áp dụng hay không. |
| Nơi lưu đơn mua, ví dụ tháng 12/2026 | `Z:\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026` | Mở đúng thư mục năm/tháng đang xử lý, dùng tài khoản có quyền ghi và kiểm tra lại PDF sau khi lưu. Với kỳ khác, tra thư mục đã có theo năm/tháng tương ứng. |
| Nơi phân phối ZIP kỹ năng | `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-Hung Ha.zip` | Tài khoản Kế toán mở và giải nén được ZIP. |

Bảng nội bộ **LASA - Quy trình đặt hàng NCC v1.1.xlsx** đã được dùng để đối chiếu mã NCC, bước xử lý, tên PDF và nơi gửi khi xây dựng skill. Bản đã xác nhận nằm tại `D:\00. BANG GIA NCC\LASA - Quy trình đặt hàng NCC v1.1.xlsx` trên máy nguồn. Quy trình Hưng Hà được ghi đầy đủ trong gói. Máy Kế toán có thể dùng quy trình trong gói nếu thiếu ổ `D:` và ưu tiên bản quy trình mới hơn khi người phụ trách cung cấp. Báo giá hiện hành vẫn tra ở thư mục `Z:` nêu trên.

## Trình duyệt và tài khoản

| Trang | Dấu hiệu truy cập đúng |
| --- | --- |
| [AMIS Quy trình – LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150) | Thấy màn hình **Lượt chạy quy trình** của LASA, tìm được ID và mở được hồ sơ Hưng Hà. Liên kết theo dõi đã dùng trước đây là [AMIS theo dõi Hưng Hà](https://amisapp.misa.vn/process/execute/custom/3748). Nếu liên kết đó chuyển về danh sách khác, dùng màn hình **LASA - THU MUA ĐẶT HÀNG** và tìm theo ID. |
| [MISA Kế toán – Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Thấy CSDL **2024 - lasa (CT)** và danh sách **Đơn mua hàng**. Với tài khoản có quyền lập, kiểm tra có nút **Thêm**. Quyền xem và in có thể đối chiếu bằng một chứng từ đã có. |
| [Zalo Web](https://chat.zalo.me/) | Đăng nhập đúng tài khoản Kế toán, tìm và mở hai nhóm **LASA - HƯNG HÀ (KINH DOANH)** và **ĐƠN HÀNG MUA AI**. Khi triển khai thật, kiểm tra chọn được **Bảo Hộ Hưng Hà** từ danh sách `@` của nhóm nhà cung cấp. |

Ba liên kết chính đã mở được trên phiên Chrome kiểm tra. Mỗi máy Kế toán cần xác minh lại quyền theo tài khoản của mình. Nếu phiên tự động hóa báo mất quyền nhưng File Explorer mở được thư mục, kiểm tra phiên tự động hóa đang chạy dưới tài khoản Windows nào.

## Đưa kỹ năng vào Codex và chạy thử

1. Giải nén ZIP để nhận thư mục `kiem-soat-dat-hang-hung-ha`, trong đó `SKILL.md` nằm ngay ở cấp đầu. Giữ nguyên các thư mục `agents` và `references` đi kèm.
2. Chép thư mục đó vào `.agents/skills/` của workspace Kế toán trên máy nhận. Mở Codex trong workspace này và chọn `$kiem-soat-dat-hang-hung-ha`. Có thể mở một chat mới để kiểm tra skill đã xuất hiện. Nhân sự thao tác thủ công có thể mở thẳng [Quy trình đặt hàng Hưng Hà](quy-trinh.md).
3. Chạy thử bằng một hồ sơ đã có theo chế độ đọc. Ví dụ `Dùng $kiem-soat-dat-hang-hung-ha để tra soát ID [ID được giao]. Chỉ báo tình trạng AMIS, đơn MISA, PDF và lịch sử gửi nếu có.` So kết quả với hồ sơ đang mở và ghi lại mục chưa đủ quyền trước khi dùng để lập đơn mới.
