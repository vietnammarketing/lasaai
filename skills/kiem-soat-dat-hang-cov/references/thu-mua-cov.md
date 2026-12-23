# Các bước tra soát, lên đơn và gửi PDF COV

## 1. Đọc yêu cầu và chốt giá

1. Trong AMIS Quy trình, vào **Tất cả lượt chạy → Bộ lọc → Quy trình → ĐẶT HÀNG COV → Áp dụng**. Tên cũ từng thấy là **ĐẶT HÀNG COV VINA**. Xác nhận bộ lọc thực sự áp dụng và kiểm tra các trang nếu danh sách có nhiều trang. Chỉ mở ID đang ở bước **THU MUA ĐẶT HÀNG**. Với ID được chỉ định riêng, tìm theo số ID và xác minh hồ sơ trước khi làm.
2. Trong chi tiết ID, đọc nội dung hàng, ảnh hoặc tệp của sale, **Hoạt động** và **Bình luận**. Lấy mã chính xác từ **SET UP MÃ** hoặc xác nhận sau cùng. Ghi lại số lượng từng mã, ĐVT, quy cách, người lên yêu cầu, ngày đặt, ngày giao, kho và người nhận, cách giao, số đơn bán nếu có. Nếu phần yêu cầu và ghi chú có số lượng khác nhau, dùng bản đã được xác nhận cho ID hoặc hỏi người phụ trách.
3. Mở báo giá COV áp dụng từ [thư mục báo giá chính](duong-dan-va-truy-cap.md#mở-trong-file-explorer). Đọc STT trên ảnh sale và đối chiếu đúng trang hoặc nhóm hàng, quy cách và ĐVT. Nếu ảnh thuộc bản báo giá khác, xác minh dòng tương ứng trước khi dùng giá. Điền **GIÁ MỚI** của dòng đó. Nếu ô trống, dùng **GIÁ CŨ** cùng dòng. Ghi nhận tên hoặc ngày báo giá, trang, STT, cột đã dùng và đơn giá chưa VAT để có thể tra lại.
4. Nếu thiếu ảnh hoặc STT và chưa xác định được dòng giá, xin ảnh, STT hoặc xác nhận giá. Khi không có báo giá áp dụng, dùng giá mua đã được người phụ trách thiết lập đúng mã nếu có căn cứ giá đó áp dụng cho ID hiện tại. Giá MISA tự điền và giá của đơn trước là dữ liệu đối chiếu. Nếu chưa rõ hiệu lực hoặc có giá lệch nhau, hỏi trước khi cất. Tránh lấy giá của mã gần giống. Nếu MISA báo mã ngừng sử dụng, báo mã và chờ người có thẩm quyền quyết định việc bật lại.

## 2. Tìm và lập đơn trên MISA Kế toán

1. Vào **Mua hàng → Đơn mua hàng**, chọn dữ liệu **2024 - lasa (CT)**. Tìm theo **ID QUY TRÌNH**. Nếu tìm nhanh không cho kết quả rõ, dùng bộ lọc **Trường mở rộng 4** và kỳ ngày phù hợp. Có thể tìm thêm theo NCC, ngày và số đơn bán để phát hiện đơn có khả năng trùng. Chỉ dùng lại đơn có đúng ID, NCC và dữ liệu đã chốt. Nếu có nhiều kết quả, ID bị bỏ trống trên đơn có khả năng trùng hoặc đơn đã lưu bị lệch, xác minh trước khi tạo, sửa hoặc gửi.
2. Bấm **Thêm**, chọn NCC theo mã **KH003789** và đối chiếu tên **CÔNG TY TRÁCH NHIỆM HỮU HẠN COV VINA**, MST **3502322736**. Chọn mã hàng đúng nguyên văn. MISA tự hiển thị tên hàng, ĐVT và có thể tự điền giá hoặc thuế. Đối chiếu trước khi dùng giá mặc định.

| Nguồn AMIS | Trường MISA |
| --- | --- |
| Người lên yêu cầu | Nhân viên mua hàng |
| Ngày lên yêu cầu hoặc ngày đặt đã chốt | Ngày đơn hàng |
| Ngày dự kiến giao hoặc ngày cần hàng đã chốt | Ngày giao hàng |
| Số đơn bán | **MÃ ĐƠN HÀNG BÁN**, giữ các số 0 đầu |
| Kho nhận | Kho từng dòng và **KHO NHẬP HÀNG**, theo mã trong MISA như HCM, HN, KA hoặc NCC |
| Người nhận, địa điểm giao đã ghi | Địa điểm giao hàng. Kiểm tra giá trị mặc định vì có thể là địa chỉ NCC. |
| Hình thức giao, chành xe hoặc mã vận đơn nếu có | **TÌNH TRẠNG VẬN CHUYỂN** |
| Số ID AMIS | **ID QUY TRÌNH** |

3. Nhập số lượng và giá chưa VAT từng dòng. Kiểm tra thuế GTGT theo mã và chứng từ áp dụng. Trước khi cất, đối chiếu lại NCC, mã hàng, số lượng, ĐVT, kho, ngày giao, địa điểm, đơn bán, ID, tiền hàng, VAT và tổng. Tìm lại ID ngay trước khi cất. Nếu biết có người hoặc lịch khác đang xử lý cùng ID, thống nhất một người cất đơn. Bấm **Cất** rồi xác minh đơn xuất hiện trong danh sách cùng ID. Nếu lần cất chưa rõ kết quả, tìm lại ID trước khi thử lại.

## 3. Xuất PDF, lưu Desktop và gửi Zalo

1. Từ đơn đã lưu, chọn **In → MauDonMuaHang → Xuất file → Xuất PDF**. Nếu Chrome không hiện hộp thoại lưu, xem **Downloads** hoặc lịch sử tải xuống. MISA có thể xuất các tên tự tăng như `MauDonMuaHang (n).pdf`. Xác định tệp bằng thời điểm tải và mở tệp kiểm tra nội dung.
2. Đối chiếu ID, số đơn mua, NCC, người đặt, hàng hóa, ĐVT, số lượng, kho và ngày giao trong PDF. Có phiên bản mẫu **MauDonMuaHang** in tiêu đề **PHIẾU NHẬP KHO** và chỉ in số lượng. Với mẫu này, đối chiếu giá, VAT và thông tin bổ sung trực tiếp trên đơn MISA. Nếu nội dung hoặc mẫu không đúng yêu cầu gửi, xác minh trước khi gửi.
3. Lưu bản đã kiểm tra vào **Desktop** theo `ID-Số đơn mua-Tên sale-Kho nhận.pdf`. Ví dụ `50602-DMH00572-Tuyết Thanh-Kho NCC.pdf`. Mở lại đúng tệp trên Desktop trước khi đính kèm. Nếu đã có tệp trùng tên, so sánh nội dung trước khi thay thế hoặc dùng lại.
4. Trong từng nhóm được giao, tìm theo **ID** và **số DMH**, kiểm tra cả tệp mang tên cũ. Với tệp đã đăng, đối chiếu bản PDF với đơn đúng ID và kiểm tra lời nhắn đi kèm. Nếu Zalo Web chỉ tìm được một phần lịch sử, kiểm tra đoạn còn thiếu trên Zalo PC trước khi gửi lại. Khi xác minh chưa có đơn, chọn **Đính kèm File → Chọn File**, tải PDF đã lưu. Nếu đã có đúng tệp, chỉ bổ sung lời nhắn còn thiếu. Với nhóm **LASA - COV (KINH DOANH)**, nhập `@COV`, chọn **COV Anh Thái** từ danh sách gợi ý và gửi nội dung **LASA gửi đơn hàng ạ**. Nếu chỉ định thêm người được tag cho ID, chọn các tài khoản đó theo chỉ định.
5. Xác minh PDF đã xuất hiện với đúng tên trong từng nhóm và lời nhắn của nhóm COV có thẻ bấm được. Nếu gửi bị lỗi hoặc trạng thái chưa rõ, giữ PDF đã lưu, tìm lại lịch sử trước khi thử gửi. Báo ID, số đơn mua, nơi đã lưu và nhóm đã xác minh. Với phần còn chờ, nêu chính xác điểm vướng. Không chuyển bước, phê duyệt hoặc thanh toán trên AMIS.
