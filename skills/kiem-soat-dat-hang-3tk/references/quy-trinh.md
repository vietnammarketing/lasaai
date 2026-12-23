# Quy trình xử lý đơn 3TK

## 1. Chọn và đối chiếu yêu cầu

1. Tại danh sách **LASA - THU MUA ĐẶT HÀNG**, tìm tiêu đề chứa **ĐẶT HÀNG 3TK** và lọc bước hiện tại **THU MUA ĐẶT HÀNG**. Khi giao một ID cụ thể, tìm theo ID rồi kiểm tra tên và bước trên dòng trước khi mở. Chỉ mở dòng đúng bước. Xác minh người dùng đã kiểm tra qua nhật ký chuyển bước của người phụ trách (ví dụ Lê Thu) hoặc xác nhận rõ theo ID. Chờ khi còn ở **SET UP MÃ** hoặc chưa có xác nhận.
2. Trong chi tiết vào **Hoạt động → Tất cả** để xem ghi chú chuyển **SET UP MÃ → THU MUA ĐẶT HÀNG**, hoặc **Bình luận**, lấy đúng mã MISA. Đọc cả ảnh và tệp kèm theo nếu chi tiết hàng chỉ nằm trong đó. So từng dòng với model, biến thể, size, số lượng, ĐVT, ngày cần hàng, mã đơn bán, kho nhận và nội dung giao nhận của sale. Khi mã chưa thể hiện size thì ghi size vào tên dòng, trừ khi người dùng xác nhận ID hoặc mặt hàng đó không cần size.
3. Nếu kho HN, đặt tại 3TK HN. Nếu kho HCM, đặt tại 3TK HCM. Với kho KA, kho NCC hoặc giao thẳng, xác minh chi nhánh 3TK từ yêu cầu, bình luận hoặc xác nhận của người phụ trách trước khi gửi. Khi sale chỉ ghi cách giao, chẳng hạn “đi qua VTP”, dùng nguyên ý ngắn đó. Với địa chỉ, cách giao hoặc mã vận đơn đã có và áp dụng cho ID, chép thông tin chính xác. Khi dữ liệu quan trọng còn thiếu hoặc mâu thuẫn, báo cụ thể theo ID và xử lý các ID đủ điều kiện.

## 2. Chọn giá theo hiệu lực

Mở báo giá từ [đường dẫn dùng chung](truy-cap-va-du-lieu.md#máy-chủ-và-thư-mục). Chọn báo giá đúng model, biến thể, ĐVT và ngày hiệu lực, bao gồm báo giá riêng nếu báo giá đó thay thế giá tổng quan cho model. Phân biệt giá trước và sau VAT. Khi giá đã gồm VAT, lấy giá gồm VAT chia cho \(1+\text{thuế suất}\) để ra đơn giá trước VAT. Nhập thuế suất đúng từng dòng và đối chiếu lại với báo giá. Nếu chưa có giá đã xác minh đúng mã và ĐVT, báo ID, model và nguồn còn thiếu.

Báo giá riêng có hiệu lực từ 02/12/2026 ghi giá trước VAT 8% cho các model dưới đây. Dùng đến khi có báo giá mới được xác nhận thay thế chính model đó.

| Model | Giá trước VAT | ĐVT |
| --- | ---: | --- |
| GLE36-00/08 | 880.000 đ | đôi |
| GLE41-3/09 | 2.310.000 đ | đôi |
| GLE41-4/10 | 3.360.000 đ | đôi |
| KleenGuard G10-FLEX | 89.000 đ | hộp |

## 3. Lập và xác minh đơn mua

1. Vào **Mua hàng → Đơn mua hàng** trên **2024 - lasa (CT)**. Tra **ID QUY TRÌNH** với phạm vi ngày phù hợp trước khi tạo. Nếu có đơn, xem NCC, ID, mã đơn bán và hàng hóa. Nếu khớp, tiếp tục từ số DMH hiện có. Nếu không khớp, ghi điểm lệch để người phụ trách xử lý.
2. Khi được giao lập và chưa có đơn, chọn NCC **KH002505** và nhập theo bảng dưới đây. Tra sale phụ trách từ đơn bán liên kết hoặc yêu cầu đã đối chiếu để đặt tên PDF.

| Trường của đơn mua | Cách điền |
| --- | --- |
| Nhân viên mua hàng | Người lên yêu cầu |
| Ngày đơn hàng | Ngày lập chứng từ mặc định của AMIS |
| Ngày giao hàng | Ngày cần hàng trên yêu cầu, có tính đến xác nhận mới nhất theo ID |
| MÃ ĐƠN HÀNG BÁN | Số đơn bán, giữ số 0 đầu |
| ID QUY TRÌNH | ID AMIS đã kiểm tra |
| Kho từng dòng và KHO NHẬP HÀNG | Cùng mã ngắn HN, HCM, KA hoặc NCC |
| Địa điểm giao hàng | Địa chỉ giao cuối đã đối chiếu khi có |
| TÌNH TRẠNG VẬN CHUYỂN | Nội dung của sale, gồm phương thức và mã vận đơn nếu có |
| Hàng hóa | Mã MISA đã xác nhận, mô tả và size cần thiết, ĐVT, số lượng, giá trước VAT, thuế theo dòng |

3. So lại nhà cung cấp, ID, mã đơn bán, ngày, kho, hàng, giao nhận, thành tiền, VAT và tổng. Tra lại ID ngay trước khi bấm **Cất**, nhất là khi có người hoặc lịch khác cùng xử lý. Sau khi cất, xác minh đơn xuất hiện với số DMH, đúng ID và trạng thái. Nếu kết quả cất chưa rõ, tìm lại theo ID trước khi thử tiếp.

## 4. Xuất, kiểm và lưu PDF

1. Trên đơn đã cất, chọn **In → MauDonMuaHang → Xuất file → Xuất PDF**. Nếu không thấy thông báo tải xong, kiểm tra thư mục tải xuống thực tế của Chrome ở nền. Dùng tệp tải sau lần xuất và mở kiểm nội dung. Khi đã có PDF đúng phiên bản từ lượt trước, tiếp tục với bản đó.
2. So ID, số DMH, hàng, size, số lượng, kho, ngày giao và thông tin giao nhận hiển thị. Khi mẫu PDF không hiện giá hoặc thuế, dựa vào phần đối chiếu trên AMIS ở bước trước. Đặt tên `ID-Số đơn mua-Tên sale-Kho nhận.pdf`, viết sát dấu gạch nối. Ví dụ `50602-DMH00572-Tuyết Thanh-Kho NCC.pdf`. Dùng sale phụ trách hoặc tên gọi ngắn đã được xác nhận. Ghi đúng `Kho HN`, `Kho HCM`, `Kho KA` hoặc `Kho NCC`.
3. Lưu theo tháng của **Ngày đơn hàng** vào [thư mục mua hàng](truy-cap-va-du-lieu.md#máy-chủ-và-thư-mục), dùng nơi dự phòng trong bảng khi cần. Mở lại bản lưu, hoặc đối chiếu mã băm với bản xuất sau khi đã kiểm nội dung. Nếu trùng tên, kiểm phiên bản và ID trước khi thay thế. Nếu chưa có PDF hợp lệ, báo ID, số DMH và công đoạn chưa xong.

## 5. Gửi Zalo và xác nhận hoàn tất

Gửi khi đã được giao gửi. Dùng cùng một bản PDF cho nhóm nội bộ **ĐƠN HÀNG MUA AI** và đúng một nhóm NCC. Tra lịch sử riêng của từng nhóm bằng ID và DMH trước khi gửi, kể cả khi tệp từng dùng tên khác. Khi người dùng đã xác nhận gửi, dùng thông tin đó để tránh gửi lại. Nếu chưa rõ nhóm nào đã nhận thì đối chiếu lịch sử từng nhóm trước khi bổ sung.

| Chi nhánh | Nhóm nhà cung cấp | Người được tag |
| --- | --- | --- |
| 3TK HN | LASA - 3TK HN (HỎI GIÁ) | @Trịnh Vân |
| 3TK HCM | LASA - 3TK HCM (HỎI GIÁ) | @3Tk Thanh |

1. So đúng tên hội thoại, ID, DMH, tên tệp và người được tag. Đính kèm PDF qua Zalo Web bằng bộ chọn tệp của trình duyệt. Một số cách chọn tệp có thể gửi ngay nên kiểm tra nhóm trước khi đính kèm. Nhóm nội bộ nhận PDF. Ở nhóm NCC, chọn thành viên thật trong gợi ý **@** và nhắn đúng **“LASA gửi đơn ạ.”** cùng PDF nếu giao diện hỗ trợ, hoặc ngay sau PDF trong cùng hội thoại.
2. Kiểm tra PDF xuất hiện ở cả hai nhóm và tag xuất hiện trong nhóm NCC. Khi làm tiếp, chỉ bổ sung phần thiếu. Khi Zalo mất kết nối hoặc báo mở ở tab khác, giữ chứng từ và PDF, chờ đủ 5 phút rồi kiểm tra lại. Dùng lại phiên đã đăng nhập khi tab được giải phóng. Nếu lỗi tạm thời tiếp diễn, lặp theo chu kỳ 5 phút khi lượt còn chạy. Khi bắt buộc người dùng đăng nhập, quét QR, cấp quyền hoặc phiên làm việc kết thúc, ghi đúng ID, DMH, nhóm và phần còn chờ. Tra lịch sử từng nhóm trước khi gửi lại.
3. Kết quả bàn giao ghi rõ ID, số DMH, nơi lưu PDF thực tế và trạng thái từng nhóm. Báo lỗi hoặc dữ liệu cần người phụ trách xử lý. PDF được gửi vào các nhóm đã chỉ định theo quy trình.

