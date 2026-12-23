# Đường dẫn, cài đặt và kiểm tra truy cập

## Cài trên máy Kế toán

1. Giải nén `Kiem-soat-dat-hang-khac.zip`. Đặt nguyên thư mục `kiem-soat-dat-hang-khac` vào `%USERPROFILE%\.codex\skills` trên Windows, hoặc thư mục `skills` trong `CODEX_HOME` nếu máy đã cấu hình riêng. Giữ nguyên thư mục `agents` và `references`.
2. Mở Codex, chọn `$kiem-soat-dat-hang-khac`. Có thể thử bằng câu “Dùng $kiem-soat-dat-hang-khac để rà ID 51082 của I.T.C. Chỉ tra soát và cho biết tình trạng đơn, PDF, Zalo và bình luận.”
3. Mở các trang bằng phiên Chrome của Kế toán, dùng tài khoản được cấp quyền. Xác nhận vào đúng công ty LASA và đúng cơ sở dữ liệu trước khi thao tác.

| Mục | Link hoặc đường dẫn | Kiểm tra trên máy nhận |
| --- | --- | --- |
| AMIS Quy trình | [Danh sách LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150) | Tìm một ID đã biết, mở chi tiết, xem bước hiện hành, Hoạt động và Bình luận. Danh sách có thể gồm nhiều quy trình. Đối chiếu tên quy trình trong chi tiết ID, ví dụ **LASA - ĐẶT HÀNG LẺ 2026 (new) · ALL**. Nếu bộ lọc thay đổi, dùng [Tất cả lượt chạy](https://amisapp.misa.vn/process/execute/1) rồi xác minh ID và tên quy trình. |
| MISA Kế toán | [Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Chọn **2024 - lasa (CT)**, xác nhận **Mua hàng → Đơn mua hàng**. Thử mở một đơn có sẵn, đối chiếu quyền tra ID và thấy mẫu in **MauDonMuaHang**. |
| Zalo Web | [Zalo Web](https://chat.zalo.me/) | Xác nhận đúng tài khoản và xem được nhóm nội bộ, nhóm NCC được giao, mục tìm tin nhắn và danh sách gắn thẻ. Dùng lịch sử có sẵn để thử, không gửi thử vào nhóm. |

## Máy chủ và thư mục

Trên máy đã đối chiếu, ổ `Z:` trỏ tới `\\lasaserver\DATA`. Ưu tiên đường dẫn UNC đầy đủ khi bàn giao, vì ký tự ổ mạng có thể khác trên máy nhận.

| Nguồn | Đường dẫn |
| --- | --- |
| Dữ liệu chung | `\\lasaserver\DATA\00. DU LIEU CHUNG` |
| Báo giá NCC dùng chung | `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC` |
| Thư mục lưu PDF mua hàng | `\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG <NĂM>\THANG <THÁNG 2 CHỮ SỐ>.<NĂM>` theo tháng/năm của **ngày đơn hàng** |
| Ví dụ tháng 12/2026 | `\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026` |
| Gói kỹ năng Kế toán | `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-khac.zip` |

Trong thư mục báo giá có **01. TỔNG HỢP BÁO GIÁ CÁC KHÁC.xlsx** và báo giá riêng theo NCC. Tìm theo pháp nhân, mã NCC và model. Kiểm ngày hiệu lực bên trong tài liệu, loại giá áp dụng, VAT, ĐVT, mức tối thiểu và quy cách đóng gói. Hướng dẫn chuẩn hóa hiện tại được đối chiếu từ `LASA - Quy trình đặt hàng NCC v1.1.xlsx` trên máy lập. Bản này nằm ở ổ D của máy lập và chưa có đường dẫn dùng chung được xác nhận. Quy tắc tác nghiệp cần thiết đã có trong gói. Nếu người phụ trách chỉ định bản quy trình mới, dùng bản đó để cập nhật tuyến gửi và các ngoại lệ, không phụ thuộc vào ổ D.

Trên máy nhận, mở thư mục báo giá và một tệp mẫu, sau đó mở đúng thư mục tháng. Kiểm tra quyền lưu bằng lần lưu PDF hợp lệ đầu tiên, mở lại bản trên server và đối chiếu với bản xuất. Nếu chưa vào được server, kiểm tra kết nối mạng công ty hoặc phương thức truy cập nội bộ do công ty cấp. Báo đúng đường dẫn và lỗi cho người phụ trách nếu vẫn thiếu quyền. Khi xuất được PDF nhưng chưa lưu được server, giữ bản tạm trong thư mục kết quả của công việc và báo phần đang chờ.
