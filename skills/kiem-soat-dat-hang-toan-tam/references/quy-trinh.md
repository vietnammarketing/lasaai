# Xử lý đơn Toàn Tâm

## 1. Tra soát yêu cầu và đơn bán

1. Mở **LASA - THU MUA ĐẶT HÀNG**, tìm theo ID hoặc tên NCC trong tiêu đề. Mở chi tiết và xác minh đúng `KH003737` cùng bước hiện tại. Đọc **Chi tiết hàng hóa (text/file)**, **Hoạt động**, **Bình luận** và tệp đính kèm. Dùng mã MISA do người phụ trách ghi tại **SET UP MÃ** và kiểm tên hàng tương ứng. Khi tên hoặc mã trên báo giá, đơn bán và danh mục mua khác nhau, đối chiếu bằng model, quy cách và ĐVT.
2. Kiểm **Người lên yêu cầu**, ngày yêu cầu, ngày dự kiến giao, kho nhận, số đơn bán gồm số 0 đầu, hàng hóa, số lượng, màu, size và phương thức giao. Với kho NCC hoặc giao thẳng, giữ hướng dẫn vận chuyển thực tế từ ID. Giữ ngày giao đã xác nhận. Nếu ngày trên ID đã qua mà có yêu cầu lập đơn mới, kiểm bình luận hoặc đơn bán để xác minh ngày mới. Nếu vẫn thiếu, nêu đúng ngày đang chờ xác nhận.
3. Mở **CRM → Đơn hàng** để kiểm đơn bán khi yêu cầu thiếu chi tiết hoặc cần đối chiếu. Tìm đúng số đơn và khách hàng rồi xem bảng **Hàng hóa**, cột **GHI CHÚ SP**, ghi chú kinh doanh và tệp nếu có. Giá bán và kho trên CRM chỉ dùng để đối chiếu. Đơn giá mua theo báo giá và kho nhận theo yêu cầu đặt hàng. Khi tổng trên CRM có thể bao gồm số lượng từ tồn kho hoặc NCC khác, xác minh phần thực sự cần đặt trước khi cất.

## 2. Tra giá mua

1. Dùng nguồn báo giá mới nhất còn hiệu lực trong [thư mục báo giá dùng chung](truy-cap.md#báo-giá-toàn-tâm-cập-nhật-liên-tục). Đối chiếu **Mã Sản Phẩm**, model, biến thể và **ĐVT**. Với bảng Toàn Tâm có cột **Giá VND**, dùng giá tại cột đó làm **đơn giá trước VAT**, theo xác nhận của LASA. Kiểm tra thuế suất theo mã và chứng từ hiện hành. Ghi tên tệp, ngày báo giá, trang hoặc dòng khi cần truy vết.
2. Khi đã xác minh mặt hàng không có báo giá áp dụng, dùng giá mua do người dùng đã thiết lập theo đúng mã nếu xác minh được. Nếu chưa mở được thư mục hoặc không rõ bản nào áp dụng, ghi rõ điểm thiếu trước khi dùng một nguồn thay thế. Khi giá báo và giá tự điền trên MISA khác nhau, cập nhật theo nguồn mua đã xác nhận và kiểm lại đơn vị.

## 3. Lập hoặc dùng lại đơn mua trong MISA

1. Tại **Mua hàng → Đơn mua hàng**, tìm ID trong danh sách. Kiểm đúng cột **ID QUY TRÌNH** trên chứng từ và xác nhận NCC, số đơn bán cùng nội dung. Khi có một DMH khớp, tiếp tục phần còn thiếu trên DMH đó. Khi thấy nhiều DMH hoặc dữ liệu mâu thuẫn, báo các số đang thấy và xác minh đơn dùng để xuất hoặc gửi.
2. Mở **Thêm** khi được giao lập và đã xác minh chưa có đơn. Chọn NCC `KH003737`. Điền theo hồ sơ nguồn.

| Trường trên MISA | Lấy từ |
| --- | --- |
| Nhân viên mua hàng | Người lên yêu cầu trên AMIS, đối chiếu hồ sơ nhân viên. |
| Ngày đơn hàng | Ngày lên yêu cầu theo luồng chung, trừ ngày đã chốt riêng cho ID. |
| Ngày giao hàng | Ngày cần hàng hoặc ngày giao được xác nhận cho ID. |
| MÃ ĐƠN HÀNG BÁN | Số đơn bán, giữ nguyên số 0 đầu. |
| ID QUY TRÌNH | ID hiển thị trên AMIS. |
| KHO NHẬP HÀNG và Kho từng dòng | Kho nhận theo AMIS. Ví dụ **KHO NCC > LIÊN** dùng mã `NCC`. |
| TÌNH TRẠNG VẬN CHUYỂN và Địa điểm giao hàng | Hướng dẫn giao thực tế. Đối chiếu địa chỉ nếu MISA tự điền hoặc yêu cầu giao thẳng. |
| Dòng hàng | Mã đã set và tên tương ứng trên MISA, ĐVT, tổng số lượng, đơn giá trước VAT và VAT riêng. |

3. **Mã chung, size đã có trong yêu cầu.** Giữ dòng hàng theo mã chung. Bấm **Thêm ghi chú** dưới bảng **Hàng tiền**. Ở dòng ghi chú ngay dưới mặt hàng, điền vào ô **Tên hàng** số đôi theo từng size. Ví dụ “Size 39: 12 đôi | Size 40: 20 đôi”. Tổng ghi chú phải khớp số lượng của dòng hàng. Nếu hàng được quản lý bằng mã riêng theo size, dùng đúng mã từng size. Nếu thiếu phân bổ size ảnh hưởng đặt hàng, xác minh nguồn hoặc hỏi người phụ trách trước khi cất.
4. Trước khi bấm **Cất**, kiểm lại trùng ID, NCC, nhân viên, ngày giao, kho, địa chỉ, mã, size, ĐVT, số lượng, giá, VAT và tổng. Sau khi cất, xác minh số DMH và ID trên đơn đã lưu.

## 4. Xuất PDF và lưu

1. Mở DMH đã cất. Chọn mũi tên cạnh **In → MauDonMuaHang → Xuất file → Xuất PDF**. Mẫu có thể hiển thị tiêu đề **PHIẾU NHẬP KHO**. Nếu trình duyệt chưa hiện đường dẫn tải, kiểm tra danh sách tải về và xác định đúng tệp bằng nội dung.
2. Mở PDF và so với DMH về ID, DMH, NCC, nhân viên, kho, địa chỉ/giao nhận, hàng hóa, ghi chú size và số lượng. Đối chiếu đơn giá, tổng tiền và nội dung tài chính với các trường mà mẫu in thể hiện. Nếu mẫu thiếu thông tin giao cần thiết, xác minh bản gửi với người phụ trách.
3. Đặt tên `ID-Số đơn mua-Tên nhân viên mua hàng-Kho nhận.pdf`. Ví dụ đã dùng `50810-DMH00601-Vũ Thị Liên-Kho NCC.pdf`. Lưu đúng [thư mục năm/tháng](truy-cap.md#nơi-lưu-pdf-đơn-mua) và mở kiểm tra bản tại đích trước khi đính kèm.

## 5. Gửi Zalo và bàn giao

- Với luồng bàn giao đầy đủ, dùng **ĐƠN HÀNG MUA AI** cho nội bộ và **LASA - TOÀN TÂM (KINH DOANH)** cho NCC. Nếu yêu cầu chỉ định một nhóm hoặc chỉ giao xuất/lưu, thao tác theo đúng phạm vi đó.
- Tra **ID hoặc DMH** trong lịch sử từng nhóm, kể cả tên tệp cũ. Dùng **Đính kèm File, Sản phẩm → Chọn File** và chọn đúng PDF đã kiểm. Một số phiên gửi ngay khi chọn tệp. Kiểm tên tệp trong nhóm và trạng thái gửi trước khi thử lại.
- Trong **LASA - TOÀN TÂM (KINH DOANH)**, dùng danh sách `@` để chọn **Thanh Hằng - Toàn Tâm Xnk** và **Lasa Trang Nguyễn (KT thu mua)**, với nội dung **“Lasa gửi đơn hàng.”** Trong lần gửi ID 50810, tài khoản phía NCC hiện là **Thanh Hằng Nguyễn**, đã đối chiếu qua vai trò xác nhận hàng trong nhóm. Khi chỉ thấy tên hiển thị khác, xác minh qua ngữ cảnh thành viên hoặc hỏi người phụ trách nếu có nhiều người trùng tên hoặc chưa đủ căn cứ.
- Kiểm PDF và tin nhắn có thẻ đã xuất hiện. Nếu đã gửi PDF mà còn thiếu lời nhắn, chỉ bổ sung lời nhắn khi được giao. Nếu mạng hoặc Zalo gián đoạn, giữ DMH/PDF rồi kiểm lịch sử trước khi thử lại. Khi phiên đăng nhập hoặc điều kiện kỹ thuật cản trở, báo đúng phần đang chờ. Chỉ bình luận hoàn tất trên AMIS khi việc đó thuộc phạm vi được giao.
