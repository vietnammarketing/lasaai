# Quy trình thực hiện GARAN

## 1. Tra yêu cầu và đối chiếu hồ sơ

1. Mở danh sách **LASA - THU MUA ĐẶT HÀNG**, tìm **ĐẶT HÀNG GA RAN**, kiểm tra hết các trang của kết quả. Chỉ xử lý khi tiêu đề chứa cụm đó và cột **Công việc** là **THU MUA ĐẶT HÀNG**. Nếu bộ lọc không hiển thị ổn định, vào **Tất cả lượt chạy**, tra theo tên NCC rồi kiểm lại tiêu đề và bước của từng kết quả. ID ở **SET UP MÃ** chờ người phụ trách. ID đã sang **NHẬP KHO** chỉ ghi nhận trạng thái trong lượt tra soát.
2. Đọc chi tiết yêu cầu, ghi chú bàn giao bước, Hoạt động, Bình luận và tệp hoặc ảnh đính kèm. Xác nhận ID, nhân viên yêu cầu, kho, ngày lên yêu cầu, ngày cần hàng, số đơn bán, mã hàng, model, màu, size, ĐVT, số lượng và cách giao.
3. Khi AMIS dẫn sang đơn bán, tìm **đúng số đơn** trong **Tìm kiếm thông minh** của AMIS CRM. Mở chi tiết và chỉ lấy các dòng khớp các mã, biến thể và phạm vi yêu cầu mua trong AMIS. Dùng số lượng được yêu cầu trên AMIS hoặc số lượng của dòng khớp trong CRM khi hồ sơ dẫn rõ sang đơn đó và không có chỉ dẫn mua một phần. Nếu chênh lệch hoặc chưa rõ số lượng cần mua, báo đúng ID và dòng hàng để xác nhận. Giá bán CRM hỗ trợ đối chiếu hồ sơ và không dùng làm giá mua.

## 2. Chốt giá và VAT theo mã

Dùng quy tắc theo ID nếu người phụ trách đã xác nhận riêng. Với các model sau, áp dụng mức giá riêng của LASA trước VAT cho đúng model và hiệu lực hiện hành.

| Model | Giá chưa VAT (₫/đôi) |
| --- | ---: |
| BESTRUN | 315.000 |
| BESTBOY | 315.000 |
| YUKON | 380.000 |
| BESTLIGHT1 | 245.000 |
| TURBO | 900.000 |
| NORDIC | 1.210.000 |

- YUKON áp dụng cho cả đen và xanh. Đối chiếu tên model và biến thể của BESTLIGHT1 và NORDIC với MISA vì mã trên báo giá có thể khác cách đặt mã nội bộ. Giá theo một ID khác chỉ được dùng nếu người phụ trách xác nhận phạm vi áp dụng.
- Với model khác, tra báo giá GARAN đang hiệu lực tại [thư mục báo giá chung](truy-cap-va-du-lieu.md#máy-chủ-và-thư-mục). Kiểm ngày hiệu lực trong tài liệu, mã và tên hàng, ĐVT, số lượng hoặc quy cách tối thiểu, giá trước VAT và điều kiện giá. Bản **BÁO GIÁ GA RAN 06.2026** đã hết hiệu lực ngày **30/09/2026**.
- Khi không có báo giá hiện hành, dùng giá mua mà người phụ trách đã thiết lập cho đúng mã nếu có căn cứ trong hồ sơ hoặc quy tắc hiện hành. Đối chiếu với MISA và ghi nguồn. Giá mua gần nhất là căn cứ tham khảo khi chưa xác minh được phạm vi áp dụng. Nếu nguồn mâu thuẫn hoặc thiếu căn cứ giá, hỏi đúng ID, mã hàng và mức giá cần xác nhận.
- Kiểm VAT từng mã trong danh mục hoặc hồ sơ đã xác nhận. Chỉ quy đổi giá đã gồm VAT khi biết thuế suất của dòng. Nếu chưa rõ VAT, báo trường cần xác nhận. Tiếp tục xử lý các ID còn lại đủ dữ liệu.

## 3. Lập đơn mua trong MISA Kế toán

1. Chọn **2024 - lasa (CT) → Mua hàng → Đơn mua hàng**. Tìm theo **ID QUY TRÌNH**. Nếu có một đơn đúng ID thì mở và đối chiếu NCC, mã, số lượng, ngày và kho. Dùng đơn đó cho phần còn thiếu khi thông tin khớp. Nếu có nhiều đơn cùng ID hoặc hồ sơ đã cất bị lệch, báo số DMH và điểm cần xác minh.
2. Nếu chưa có đơn, bấm **Thêm** và chọn **KH002508 – CÔNG TY TNHH GA RAN**. Nhập các trường sau.

| Từ hồ sơ | Điền vào MISA |
| --- | --- |
| Người lên yêu cầu | **Nhân viên mua hàng**. Chọn đúng hồ sơ nhân viên. |
| Ngày lên yêu cầu | **Ngày đơn hàng** |
| Ngày cần hàng | **Ngày giao hàng** theo yêu cầu của sale |
| Số đơn bán | **MÃ ĐƠN HÀNG BÁN**. Giữ tiền tố và số 0 đầu. |
| ID AMIS | **ID QUY TRÌNH** |
| Kho nhận | **Kho** ở từng dòng và **KHO NHẬP HÀNG** ở chứng từ. Dùng mã kho xác nhận trong MISA, ví dụ HCM, HN, NCC hoặc KA khi phù hợp hồ sơ. |
| Mã vận đơn hoặc thông tin chành | **TÌNH TRẠNG VẬN CHUYỂN**. Ví dụ “Mã Viettel Post 160046420690”. |
| Danh sách hàng mua | Chọn từng mã, đúng ĐVT, số lượng, đơn giá trước VAT và thuế suất theo hồ sơ. Nếu giao đặc biệt, đối chiếu điểm giao với yêu cầu. |

3. Đối chiếu NCC, nhân viên, ngày, kho, giao nhận, từng dòng, tiền hàng, tiền VAT và tổng. Kiểm lại ID trong danh sách đơn mua ngay trước **Cất**. Sau khi cất, xác nhận MISA hiển thị đơn đã lưu và ghi số **DMH**. Nếu lúc lưu bị gián đoạn, tra lại ID trước khi thử thêm hoặc cất lần nữa.

## 4. Xuất và lưu PDF

1. Từ đơn đã cất, chọn **In → MauDonMuaHang → Xuất file → Xuất PDF**. Mở bản đã xuất. Mẫu có thể mang tiêu đề **PHIẾU NHẬP KHO**. Đối chiếu ID, DMH, NCC, nhân viên, kho, ngày, thông tin vận chuyển, tên hàng, size, ĐVT và số lượng. Nếu mẫu in không có cột mã, đơn giá hoặc VAT, đối chiếu các trường đó trên đơn MISA.
2. Đặt tên **`<ID>-<Số DMH> - <Tên nhân viên mua hàng> - <Kho nhận>.pdf`**. Ví dụ **`51114-DMH00649 - Lê Thị Lý - Kho NCC.pdf`**. Lưu vào [thư mục mua hàng đúng tháng và năm](truy-cap-va-du-lieu.md#máy-chủ-và-thư-mục). Nếu thấy tệp cùng tên, mở cả bản trên server và bản xuất để xác minh trước khi thay thế. Mở lại tệp đã lưu để kiểm đúng ID và DMH.

## 5. Gửi Zalo và báo kết quả

1. Xác minh căn cứ ủy quyền gửi đặt mua và mức chi đã duyệt theo yêu cầu. Nếu chưa đủ, giữ đơn và PDF để bàn giao, báo đúng ID, DMH và tổng sau VAT để người phụ trách xác nhận.
2. Tra **ID và số DMH** trong lịch sử từng nhóm, kể cả tin hoặc tệp theo tên cũ. Nếu người phụ trách đã chốt cùng đơn, kiểm đúng ID và tránh gửi lặp. Gửi PDF vào **ĐƠN HÀNG MUA AI** để kho nhận thông tin và **LASA-GARAN (CHỐT ĐƠN)** để bàn giao đơn cho NCC.
3. Tại nhóm chốt đơn, chọn đúng tài khoản **@Garan C.Tuyển** từ danh sách gắn thẻ, gửi lời nhắn **“LASA gửi đơn ạ.”** và xác nhận Zalo đã ghi nhận tệp cùng lời nhắn. Ghi trạng thái gửi riêng cho mỗi nhóm.
4. Khi Zalo mất kết nối tạm thời, giữ đơn và PDF, chờ 5 phút rồi kiểm tra kết nối. Tra lại lịch sử trước khi gửi lại. Tiếp tục mỗi 5 phút trong lượt nếu kết nối vẫn tạm thời gián đoạn. Nếu cần đăng nhập, xác minh hoặc lượt chạy sắp kết thúc, báo nhóm và ID còn chờ để tiếp tục từ tệp sẵn có.
5. Báo ID, DMH, tổng sau VAT, vị trí PDF và nhóm đã nhận. Nêu thông tin còn thiếu hoặc lỗi truy cập mới. Khi tra soát theo lịch mà không có thay đổi cần xử lý, giữ im lặng.

Lịch tra soát đã chốt trong trao đổi là **mỗi 30 phút từ 08:00 đến 16:30, thứ Hai đến thứ Bảy, giờ Việt Nam**. Cài skill để dùng trên máy mới. Việc cài hoặc chuyển lịch tự động cần thiết lập riêng nếu người phụ trách yêu cầu.
