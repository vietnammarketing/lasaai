# Thiết lập, đường dẫn và kiểm tra quyền

## Cài đặt trên máy Kế toán

Giải nén `Kiem-soat-dat-hang-3TK.zip` và đặt nguyên thư mục `kiem-soat-dat-hang-3tk` vào `%USERPROFILE%\.codex\skills` trên Windows, hoặc thư mục `skills` trong `CODEX_HOME` nếu máy có cấu hình riêng. Mở lại Codex để thấy kỹ năng. Dùng tài khoản của nhân sự được cấp quyền, với Chrome kết nối Codex nếu cần thao tác tự động trên trình duyệt.

Thử lần đầu bằng câu “Dùng $kiem-soat-dat-hang-3tk kiểm tra quyền truy cập và tra một ID 3TK tôi đã xác nhận. Chỉ đọc và báo trạng thái.” Dùng một đơn đã có để kiểm tra khả năng tìm, mở và xem mẫu in. Kiểm tra đọc báo giá trên mạng nội bộ, đọc Downloads sau khi xuất, quyền lưu vào thư mục tháng và sự hiện diện của ba nhóm Zalo. Kiểm tra quyền ghi bằng lần lưu PDF nghiệp vụ đầu tiên và mở lại bản lưu. Không tạo đơn hoặc gửi tin nhắn thử trong lượt kiểm tra quyền.

| Hệ thống | Kiểm tra trên máy nhận |
| --- | --- |
| [AMIS – LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150) | Xác nhận xem được danh sách và mở được Hoạt động, Bình luận, ảnh và tệp kèm theo của ID được giao. Nếu AMIS đưa về danh sách chung, chọn **LASA - THU MUA ĐẶT HÀNG** ở thanh bên. [Link quy trình được bàn giao](https://amisapp.misa.vn/process/execute/custom/3750) có thể dùng để vào cùng danh sách nếu tài khoản được cấp quyền. |
| [AMIS Kế toán – Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Xác nhận công ty LASA, CSDL **2024 - lasa (CT)**, danh sách **Mua hàng → Đơn mua hàng**, truy vấn theo ID quy trình và mẫu in **MauDonMuaHang** trên đơn có sẵn. |
| [AMIS CRM – Đơn hàng bán](https://amisapp.misa.vn/crm/sale-order/list) | Tìm đúng số đơn bán, giữ cả số 0 đầu, rồi xem nhân viên sale phụ trách và dữ liệu giao nhận có liên quan. |
| [Zalo Web](https://chat.zalo.me/) | Xác nhận đăng nhập đúng tài khoản, tìm và mở được **ĐƠN HÀNG MUA AI**, **LASA - 3TK HN (HỎI GIÁ)** và **LASA - 3TK HCM (HỎI GIÁ)**. Kiểm tra công cụ tìm tin nhắn và đúng thành viên nhận tag trong nhóm. Nếu cần đăng nhập hoặc quét QR, người dùng thực hiện trên tab. |

Trong Chrome, kiểm tra mục **Cài đặt → Tệp đã tải xuống** để biết thư mục thực tế, thường là `%USERPROFILE%\Downloads`. Nếu Chrome đang hỏi vị trí lưu mỗi lần tải, người vận hành có thể tắt lựa chọn đó để Codex nhận bản xuất trong thư mục tải xuống. Xử lý tải xuống và chọn tệp bằng tính năng trình duyệt và đọc tệp ở nền. Màn hình, chuột, bàn phím toàn máy, Zalo PC, File Explorer và hộp thoại Windows do người dùng tự điều khiển.

## Máy chủ và thư mục

Ổ `Z:` trên máy đã kiểm tra trỏ tới `\\lasaserver\DATA`. Dùng UNC dưới đây nếu máy nhận dùng ký tự ổ khác hoặc chưa gắn ổ Z. Máy cần truy cập mạng nội bộ theo cách công ty cấp và được cấp quyền tương ứng.

| Mục | Đường dẫn |
| --- | --- |
| Dữ liệu chung | `\\lasaserver\DATA\00. DU LIEU CHUNG` |
| Báo giá NCC cập nhật | `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC` |
| Lưu PDF mua hàng theo ngày đơn | `\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG <NĂM>\THANG <MM.YYYY>` tương đương `Z:\07.DU LIEU THU MUA\00. DON MUA HANG <NĂM>\THANG <MM.YYYY>` |
| Ví dụ tháng 12/2026 | `\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026` |
| Lưu dự phòng khi không vào hoặc không ghi được máy chủ | `D:\00. DON HANG MUA\<MM.YYYY>\3TK` nếu máy có ổ D và được phép ghi. Ví dụ `D:\00. DON HANG MUA\12.2026\3TK`. Nếu máy không có D, giữ bản hợp lệ trong thư mục kết quả có quyền ghi và báo nơi lưu thực tế, kèm trạng thái chờ lưu máy chủ. |
| Gói chia sẻ cho Kế toán | `\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-3TK.zip` tương đương `Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-3TK.zip` |

Đã thấy `02.12.2026 báo giá 3TK.pdf` và `2026.11 - 3TK - Báo Giá Sản Phẩm 11.2026.pdf` trong thư mục báo giá chung. Tệp 02/12 ở đó có cùng nội dung với `D:\00. BANG GIA NCC\02.12.2026 - 3TK.pdf` trên máy lập. Bản D chỉ là nguồn dự phòng khi xác minh được phiên bản và hiệu lực. Với báo giá riêng REGELTEX và G10 ngày 02/12/2026, nếu chưa có bản tương ứng trong Dữ liệu chung, tra `\\lasaserver\DATA\05. DU LIEU QUAN LY\01. XÂY DỰNG GIÁ BÁN CÁC HÃNG\3TK\Báo giá găng tay cách điện REGELTEX và găng G10 ngày 02.12.2026.pdf`. Tìm bản mới trong Dữ liệu chung mỗi lượt có hàng cần lập đơn.

Khi thiếu quyền, ghi hệ thống hoặc đường dẫn, lỗi nhìn thấy và ID bị ảnh hưởng. Quyền ở máy bàn giao cần kiểm tra lại bằng chính tài khoản của nhân sự nhận.

