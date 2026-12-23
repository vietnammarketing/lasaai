# Quy trình lên đơn, lưu PDF và gửi Zalo

## 1. Đọc yêu cầu đủ điều kiện

- Áp dụng các điều kiện trong [SKILL.md](../SKILL.md) trước khi mở ID. Nếu có bộ lọc bước, dùng bộ lọc đó rồi lọc tiêu đề. Nếu giao diện chỉ có tìm kiếm tiêu đề, đọc cột bước hiện tại trên từng trang kết quả.
- Ghi ID quy trình, người **khởi tạo/lên yêu cầu**, ngày lên yêu cầu, ngày cần hàng, số đơn bán đầy đủ cả số 0 đầu, kho nhận, ghi chú vận chuyển, mã hoặc mô tả, biến thể, đơn vị tính và số lượng từng dòng. Xem ảnh, tệp đính kèm và nội dung chuyển bước khi cần để đọc đủ chi tiết. Người đang được giao bước và người tạo yêu cầu có thể khác nhau.
- Lấy mã kho theo yêu cầu (chẳng hạn **KHO HCM > QUYÊN** tương ứng kho **HCM**). Đưa ghi chú gom hàng vào trường vận chuyển khi có. Nếu kho, ngày, số lượng hoặc mã mâu thuẫn, hỏi lại người lên yêu cầu trước khi lưu đơn.

## 2. Tra đơn mua và đối chiếu báo giá

1. Trong **2024 - lasa (CT)**, tìm chính xác **ID quy trình** ở danh sách đơn mua trước khi bấm **Thêm**. Nếu có chứng từ, kiểm tra chứng từ với yêu cầu và thực hiện phần còn thiếu. Nếu thấy nhiều chứng từ hoặc nội dung khác yêu cầu, xác minh với Kế toán trước khi sửa, xuất hoặc gửi.
2. Chọn **CÔNG TY CỔ PHẦN A CHI SON**, mã **KH000590**. Đối chiếu cột **Code** trong [nguồn báo giá Achison](truy-cap.md#nguồn-báo-giá-achison) với mã hoạt động, tên, biến thể và đơn vị tính trong MISA. Mọi mã hàng nhập từ Achison kết thúc bằng `_ACS`. Dùng mã có sẵn đã xác minh. Ví dụ **3M - 1990 → 3M_1990_ACS**, **3M 340-4004 → 3M_4004_ACS**, **SF 401 (AF) → 3M_401AF_ACS**, **3M 3200 → 3M_MN_3200_ACS**, **3301K-100 → 3M_PL_3301_ACS**, **3M 9501 → 3M_KT_9501_ACS**.
3. Đối chiếu đơn giá, đơn vị, điều kiện số lượng tối thiểu và hiệu lực báo giá. Báo giá Achison đã dùng là giá chưa VAT. Với giá được xác nhận đã gồm VAT, xác minh thuế suất của mặt hàng rồi quy đổi đơn giá trước thuế và điền VAT riêng. Ví dụ mức từng xác nhận cho **3M 9501** là **8.100 đ/cái đã gồm VAT**. Nếu thuế suất hiện hành của mã được xác minh là 8%, đơn giá trước thuế là 7.500 đ/cái. Dùng xác nhận mới hơn khi có. Nếu báo giá ghi tối thiểu 144 cái còn yêu cầu chỉ có 5 cái, xác minh giá và khả năng bán 5 cái. Giữ số lượng theo yêu cầu trong lúc chờ xác nhận.
4. Khi dữ liệu đã khớp, điền người lên yêu cầu vào **Nhân viên mua hàng**, ID vào **ID QUY TRÌNH**, số đơn bán vào **MÃ ĐƠN HÀNG BÁN**, kho vào **KHO NHẬP HÀNG** và ở từng dòng hàng, ngày cần hàng vào **Ngày giao hàng**, cùng ghi chú vận chuyển nếu có. Nhập đủ mã, số lượng, đơn giá trước thuế và thuế ở cột riêng. Đối chiếu lại thông tin trước khi **Cất**. Xác nhận số đơn mua MISA cấp và ID chính xác sau khi lưu.

## 3. Xuất và lưu PDF

1. Trong chứng từ đã lưu, chọn **In → MauDonMuaHang → Xuất file → Xuất PDF**. Mẫu này có thể hiện tiêu đề **PHIẾU NHẬP KHO** và không in đơn giá. Đối chiếu giá trên chứng từ MISA và kiểm tra trên PDF các trường ID, số đơn mua, nhà cung cấp, người đặt, kho, mặt hàng và số lượng.
2. Lưu vào [thư mục mua hàng đúng tháng](truy-cap.md#nơi-lưu-pdf-đơn-mua). Tên file theo mẫu `ID-Số đơn mua-Tên sale-Kho nhận.pdf`. Dùng dấu gạch nối không có khoảng trắng hai bên. Ví dụ `50602-DMH00572-Tuyết Thanh-Kho NCC.pdf`. Dùng tên ngắn đã biết của người lên yêu cầu, hoặc tên hiển thị trên yêu cầu. Ghi kho nhận dạng **Kho NCC**, **Kho HCM** hoặc **Kho** kèm mã kho trên chứng từ.
3. Nếu đã có bản lưu cho ID, mở và đối chiếu trước khi dùng lại. Xác nhận bản đúng tại đường dẫn đích trước khi chọn tệp trên Zalo.

## 4. Gửi qua Zalo Web

1. Tìm và mở đúng từng nhóm. Kiểm tra tên nhóm trên khung soạn. Tìm theo **ID quy trình** trong chính nhóm đó trước khi đính kèm để nhận ra cả file đặt tên theo quy cách cũ. Nếu đã có PDF đúng, chỉ thực hiện bước còn thiếu.
2. Gửi đúng PDF đã lưu qua **Đính kèm → Chọn File** vào **ĐƠN HÀNG MUA AI** và **LASA - ACHISON (CHỐT ĐƠN)**. Trong nhóm Achison, dùng chức năng **@**, chọn đúng thành viên **Achison - Hoàng** rồi gửi **“LASA gửi đơn em nhé”** kèm file. Nếu chọn tệp làm Zalo tự gửi, ưu tiên dùng **Trả lời** đúng tin nhắn chứa PDF để gắn thẻ và gửi lời nhắn. Nhóm **ĐƠN HÀNG MUA AI** nhận PDF.
3. Xác nhận đúng file xuất hiện và đã gửi thành công trong từng nhóm. Xác nhận lời nhắn đã gắn thẻ đúng thành viên trong nhóm Achison. Khi báo kết quả trong Codex, dùng chữ và ghi ID, số đơn mua cùng bước còn chờ nếu có. PDF được gửi qua các nhóm Zalo đã xác nhận.
4. Khi mất kết nối hoặc chưa rõ kết quả gửi, ghi ID, số đơn, đường dẫn PDF, nhóm và bước còn chờ. Chờ 5 phút rồi kiểm tra lại trong cùng lượt, lặp lại mỗi 5 phút nếu gián đoạn là tạm thời. Có thể hoàn tất lượt đang chạy sau 16:30. Khi kết nối phục hồi, xác nhận lại ID còn đủ điều kiện trên MISA, rồi tra lại tin nhắn ở từng nhóm trước khi gửi phần thiếu. Nếu có người hoặc lượt khác đang xử lý cùng ID, đợi rồi kiểm tra kết quả. Nếu cần đăng nhập hoặc xác minh thủ công, hoặc phiên chạy bị ngắt, báo bước còn chờ để tiếp tục sau khi được hỗ trợ hoặc ở lượt sau.
