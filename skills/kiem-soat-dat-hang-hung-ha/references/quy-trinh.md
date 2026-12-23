# Quy trình đặt hàng Hưng Hà

## 1. Tra yêu cầu trên AMIS

1. Mở [LASA - THU MUA ĐẶT HÀNG](https://amisapp.misa.vn/process/execute/view/1150) và tìm theo **ID**. Mở đúng lượt chạy có tiêu đề **ĐẶT HÀNG HƯNG HÀ**, đối chiếu bước hiện tại là **THU MUA ĐẶT HÀNG**. Có thể dùng [liên kết theo dõi Hưng Hà](https://amisapp.misa.vn/process/execute/custom/3748) nếu tài khoản có quyền mở bộ lọc đó.
2. Đọc tiêu đề, phần **Chi tiết hàng hóa**, tệp đính kèm, **Hoạt động** và **Bình luận**. Ghi ID, người yêu cầu, ngày lên yêu cầu, ngày cần hàng, số đơn bán, kho/người nhận, chỉ dẫn giao hàng, mã MISA, model, màu, size, đơn vị tính và số lượng từng dòng. Ưu tiên nội dung yêu cầu và thông tin đã xác nhận trong hồ sơ. Nếu phần tóm tắt tự động diễn giải khác, mở nội dung gốc để đối chiếu.
3. Ghi nhận riêng từng biến thể. Với nhiều size, dùng mỗi mã/size một dòng. Nếu yêu cầu còn ở bước **SET UP MÃ**, báo bước hiện tại. Nếu thiếu số lượng, mã hoặc nơi giao có ảnh hưởng đến đơn, tra nguồn liên quan đã được phép truy cập và hỏi đúng điểm còn thiếu.

## 2. Đối chiếu mã, giá và thuế

1. Mở thư mục báo giá đang cập nhật trong [Đường dẫn truy cập](truy-cap.md). Tìm tên **Hưng Hà** hoặc **Hung Ha**, kể cả trong thư mục con. Kiểm tra tên nhà cung cấp, ngày hiệu lực trong tài liệu và phạm vi mã/model trước khi chọn bản. Ngày sửa hoặc ngày trong tên tệp hỗ trợ tìm kiếm. Nếu các bản cùng hiệu lực ghi khác nhau, xác minh dòng giá cần dùng.
2. Áp dụng giá của cột **Giá buôn/Đơn giá bán buôn** theo đúng model và khoảng size. Mức giá lẻ hoặc thỏa thuận riêng chỉ áp dụng cho đúng đơn hoặc phạm vi người phụ trách đã xác nhận. Mã MISA có thể khác mã báo giá. Đối chiếu mô tả và biến thể, đặc biệt giữa loại chỉ có mũi thép và loại có cả mũi/lót thép.
3. Nếu báo giá không có mặt hàng, dùng **giá mua đã thiết lập cho đúng mã** khi xác minh được, hoặc giá riêng được người phụ trách chốt cho yêu cầu. Giá hiện sẵn ở ô Đơn giá cần được đối chiếu với nguồn áp dụng. Nếu thiếu nguồn giá vì mất quyền truy cập, ghi rõ và dùng mức giá đã xác minh khác chỉ khi quy trình cho phép.
4. Nhập giá chưa VAT. Kiểm tra thuế suất theo báo giá hoặc hồ sơ của từng dòng và đối chiếu tiền thuế, tổng trước VAT, tổng sau VAT. Báo giá Hưng Hà từng ghi VAT **8%**. Thuế suất trên đơn mới lấy theo nguồn áp dụng của đơn đó. Giá đã gồm VAT chỉ quy đổi khi thuế suất được xác minh.

## 3. Lập đơn trên MISA Kế toán

1. Mở [Mua hàng → Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList), chọn CSDL **2024 - lasa (CT)**. Tìm ID trong danh sách. Nếu đơn đã có, mở chứng từ, đối chiếu với yêu cầu và tiếp tục ở PDF, lưu hồ sơ hoặc gửi. Nếu dữ liệu đơn cũ bị lệch, nêu rõ trường lệch trước khi xử lý tiếp.
2. Chọn **Thêm** khi chưa có đơn trùng. Chọn nhà cung cấp `KH003732` và đối chiếu tên pháp nhân. Điền các trường sau từ AMIS.

| Nguồn | Trường MISA |
| --- | --- |
| Người lên yêu cầu | Nhân viên mua hàng |
| Ngày lên yêu cầu | Ngày đơn hàng |
| Ngày cần hàng | Ngày giao hàng |
| Số đơn bán | MÃ ĐƠN HÀNG BÁN, giữ nguyên số 0 đầu |
| ID lượt chạy | ID QUY TRÌNH và cột ID đặt hàng của từng dòng nếu biểu mẫu có trường đó |
| Kho nhận | Kho trên từng dòng và KHO NHẬP HÀNG ở phần thông tin mở rộng |
| Người nhận/kho chi tiết, giao thẳng, vận đơn hoặc chành xe có ghi trong hồ sơ | TÌNH TRẠNG VẬN CHUYỂN, giữ nguyên thông tin cần để giao đúng |

3. Ánh xạ theo kho đã tra trong MISA. Ví dụ **KHO HÀ NỘI > HÒE** dùng mã `HN`, tên **Kho HN**, và giữ chi tiết **Kho Hà Nội > Hòe** trong ghi chú giao nhận. **KHO NCC** dùng mã `NCC`, tên **Kho NCC**, và giữ thông tin giao thẳng nếu yêu cầu có ghi. Với kho khác, chọn đúng mục trên danh mục MISA.
4. Chọn mã hàng từ danh mục. Kiểm tra tên, màu, size và đơn vị tính sau khi chọn. Với tên danh mục rút gọn, ghi đủ quy cách đã xác nhận ở tên diễn giải trên dòng khi mẫu in chỉ hiển thị tên hàng. Nhập số lượng, giá và % VAT từng dòng. Kiểm tra dòng trống hoặc phát sinh do thao tác bàn phím.
5. Đối chiếu lại ID, nhà cung cấp, ngày, đơn bán, kho, dòng hàng và tổng tiền. Tra ID lần nữa ngay trước khi **Cất**. Sau khi cất, ghi số **DMH** và mở chứng từ đã lưu để kiểm tra. Khi phản hồi lưu không rõ, tra lại ID để tránh tạo trùng.

## 4. Xuất và lưu phiếu PDF

1. Trong đơn đã lưu, chọn **In → MauDonMuaHang → Xuất file → Xuất PDF**. Kiểm tra bản tải xuống mới khớp ID và DMH. Bản in có thể mang tiêu đề **PHIẾU NHẬP KHO**. Mở PDF và đối chiếu các trường hiển thị với MISA, gồm NCC, nhân viên, kho, quy cách, số lượng và ngày giao. Đối chiếu đơn giá và VAT trên chứng từ MISA nếu mẫu PDF chỉ in tên hàng và số lượng.
2. Đặt tên theo v1.1 `ID-Số đơn mua - Nhân viên mua hàng - Kho nhận.pdf`. Ví dụ tên tệp `51000-DMH00600 - Nguyễn Văn A - Kho HN.pdf` minh họa cách đặt dấu cách.
3. Lưu vào thư mục mua hàng đúng năm/tháng trong [Đường dẫn truy cập](truy-cap.md). Mở lại tệp ở đích và đối chiếu số DMH. Nếu ổ mạng bị gián đoạn, giữ bản PDF đã đặt tên trong thư mục làm việc được phép, ghi rõ đường dẫn tạm và đánh dấu **chờ lưu ổ mạng**. Tiếp tục các bước độc lập đã được giao nếu có đúng bản PDF đã kiểm tra.

## 5. Gửi Zalo và xác nhận

1. Mở [Zalo Web](https://chat.zalo.me/) với tài khoản Kế toán có quyền vào hai nhóm. Tìm chính xác **LASA - HƯNG HÀ (KINH DOANH)** và **ĐƠN HÀNG MUA AI**. Trong từng nhóm, tìm **ID** hoặc **DMH** trong lịch sử, kể cả tên tệp theo mẫu cũ. Nếu PDF đã gửi, dùng kết quả đã xác minh và chỉ bổ sung phần được giao còn thiếu.
2. Trong nhóm **LASA - HƯNG HÀ (KINH DOANH)**, dùng **Đính kèm File, Sản phẩm → Chọn File** để gửi đúng PDF. Chọn đúng người từ danh sách `@` là **Bảo Hộ Hưng Hà**. Gửi nội dung `LASA gửi đơn hàng mua ạ.` cùng thẻ thật. Có thể gửi tin nhắn ngay sau tệp nếu trình chọn tệp gửi tự động.
3. Gửi cùng PDF trong nhóm **ĐƠN HÀNG MUA AI**. Kiểm tra tệp theo đúng ID, DMH và trạng thái gửi của từng nhóm. Trong nhóm Hưng Hà, kiểm tra lời nhắn và thẻ đã xuất hiện.
4. Nếu phiên Zalo mất kết nối, kiểm tra lại lịch sử trước mỗi lần gửi lại. Có thể kiểm tra lại sau khoảng 5 phút khi lỗi tạm thời. Nếu cần đăng nhập hoặc vẫn không thể xác minh, ghi nhóm còn chờ và tiếp tục từ chứng từ/PDF hiện có ở lượt sau.
