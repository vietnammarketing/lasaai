# Đường dẫn và kiểm tra truy cập

## Trang nghiệp vụ

| Trang | Kiểm tra bằng tài khoản được cấp quyền của Kế toán |
| --- | --- |
| [AMIS Quy trình – LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150) | Thấy đúng tên danh sách và mở được ID theo quyền. Nếu biết ID mà danh sách riêng không hiện, tìm theo ID ở [Tất cả lượt chạy](https://amisapp.misa.vn/process/execute/1) và đọc bước hiện tại. |
| [AMIS CRM – Đơn hàng](https://amisapp.misa.vn/crm/sale-order/list) | Thấy danh sách có cột **Số đơn hàng**, tìm và mở được đơn bán bằng số đầy đủ. |
| [MISA Kế toán – Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Kiểm tra công ty LASA và CSDL **2024 - lasa (CT)**. Thấy danh sách **Đơn mua hàng**, ô **Tìm kiếm** và có thể mở DMH. Quyền thêm đơn và in PDF phụ thuộc tài khoản. |
| [Zalo Web](https://chat.zalo.me/) | Đăng nhập tài khoản công việc, tìm đúng tên **ĐƠN HÀNG MUA AI** và **LASA - TOÀN TÂM (KINH DOANH)**. Kiểm tra quyền mở nhóm và danh sách thành viên theo phạm vi được giao. |

Ngày 17/12/2026, bốn trang chính và kết quả tìm đúng hai tên nhóm đã được xác minh trên phiên Chrome của LASA. Quyền trên máy Kế toán được xác minh bằng tài khoản của nhân sự đó. Dùng Chrome và kết nối điều khiển trình duyệt nếu giao thao tác cho Codex. Nếu trang yêu cầu đăng nhập, thực hiện đăng nhập trong phiên của người vận hành.

## Thư mục dùng chung

Ổ `Z:` của LASA ánh xạ tới `\\lasaserver\DATA`. Trên máy dùng ký tự ổ khác hoặc chưa ánh xạ, dán đường dẫn UNC tương ứng vào File Explorer.

### Báo giá Toàn Tâm cập nhật liên tục

```text
Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC
```

```text
\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC
```

Đây là nguồn ưu tiên. Ngày 17/12/2026 đã tìm thấy `01.12.2026 - TOÀN TÂM.pdf` trong thư mục. Mỗi lần làm đơn, tìm “Toàn Tâm”, “Toan Tam” hoặc tên công ty trong thư mục và các thư mục con có liên quan. Mở đúng bảng giá và kiểm ngày phát hành, hiệu lực, mã, ĐVT và điều kiện áp dụng. Ngày sửa tệp hỗ trợ tìm kiếm, còn ngày và hiệu lực trong báo giá quyết định bản áp dụng. Khi cả Z và UNC đều chưa truy cập được, lấy bản hiện hành do người phụ trách cung cấp. Bảng giá cục bộ từng dùng trên máy Lê Thu chỉ là nguồn lịch sử, trừ khi người phụ trách xác nhận còn hiệu lực.

### Nơi lưu PDF đơn mua

```text
Z:\07.DU LIEU THU MUA\00. DON MUA HANG <NĂM>\THANG <MM>.<NĂM>
```

Ví dụ thư mục tháng 12/2026 theo bảng quy trình LASA.

```text
Z:\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026
\\lasaserver\DATA\07.DU LIEU THU MUA\00. DON MUA HANG 2026\THANG 12.2026
```

Chọn năm và tháng theo kỳ lưu đơn của LASA, mặc định đối chiếu ngày trên DMH. Nếu Z không sẵn sàng, có thể giữ bản PDF đã kiểm trong thư mục `outputs` của workspace đang dùng. Báo đường dẫn thực tế và trạng thái chờ lưu server. Khi kết nối lại, đối chiếu tên và nội dung trước khi chép để tránh tạo bản lặp hoặc thay nhầm phiên bản.

### Nơi lưu gói kỹ năng

```text
Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-Toan Tam.zip
\\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-Toan Tam.zip
```

## Kiểm tra trên máy khác

1. Mở **File Explorer → This PC** và kiểm tra ổ **Z:** có hiện hay không. Dán đầy đủ đường dẫn báo giá và đường dẫn lưu đơn vào thanh địa chỉ. Nếu dùng PowerShell, kiểm bằng `Test-Path -LiteralPath '<đường dẫn đầy đủ>' -PathType Container`. Thấy thư mục chỉ xác nhận truy cập đến vị trí đó. Mở một báo giá hiện hành để kiểm quyền đọc. Xác minh quyền lưu bằng thao tác lưu PDF hoặc ZIP được giao.
2. Khi File Explorer không thấy Z, dùng đường dẫn UNC bên trên. Nếu cả UNC cũng không mở được, kiểm tra kết nối nội bộ LASA và quyền tài khoản với IT. Nếu File Explorer mở được nhưng phiên Codex không đọc hoặc ghi được, kiểm tra quyền của phiên đang thao tác hoặc dùng cơ chế cấp quyền cho đúng thư mục. Ngày 17/12/2026 đã xác minh ánh xạ, truy cập ba thư mục bằng UNC và ghi được gói ZIP tại đích từ phiên có quyền.
3. Giải nén ZIP, đặt nguyên thư mục `kiem-soat-dat-hang-toan-tam` vào `.agents/skills` của dự án Codex trên máy Kế toán. Mở chat mới trong dự án và gọi `$kiem-soat-dat-hang-toan-tam`. Nếu danh sách skill chưa cập nhật, mở lại dự án hoặc khởi động lại Codex.
4. Thử chỉ đọc với ID đã xử lý. Ví dụ “Dùng `$kiem-soat-dat-hang-toan-tam` rà ID 50810 và đối chiếu với DMH00601. Báo tình trạng các nguồn và dữ liệu thiếu. Chỉ tra soát.” Kiểm tra kỹ năng nhận đúng nhà cung cấp và dùng lại đơn đã có. Sau đó mở các trang và nhóm ở bảng trên để kiểm tra quyền của chính tài khoản Kế toán.
