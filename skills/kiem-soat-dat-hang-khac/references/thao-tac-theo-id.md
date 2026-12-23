# Quy trình thao tác từ AMIS đến Zalo

## 1. Tiếp nhận và đọc ID

- Mở AMIS, tìm đúng ID, mở chi tiết và đối chiếu nhà cung cấp ở trường **Nhà cung cấp**. Trong tiêu đề có thể có cả tên khách mua và tên NCC. Dùng mã NCC, pháp nhân và MST nếu có để chọn đúng hồ sơ MISA.
- Xem **THU MUA ĐẶT HÀNG**, nội dung yêu cầu, ảnh và tệp đính kèm, **Hoạt động → Tất cả/Bình luận**, ghi chú tại **SET UP MÃ** và thông tin đơn mua đã ghi nhận. Nếu thấy `done` hoặc một số DMH, ưu tiên tra chứng từ trước khi làm tiếp. Nếu Kinh doanh báo tự làm, dừng phần lập/gửi đang được loại khỏi phạm vi.
- Ghi nhận người tạo yêu cầu, ngày yêu cầu, ngày cần hàng, số đơn bán, kho, cách giao, mã vận đơn, địa chỉ hoặc đầu mối nhận đã xác nhận, ghi chú xuất hóa đơn và điều khoản đã chốt. Ghi lại từng dòng theo mã, tên/model, size/màu/quy cách, ĐVT và số lượng.
- Nếu thiếu mã, tra lịch sử mua đúng NCC, so khớp đầy đủ biến thể và lưu số DMH cũ làm căn cứ. Nếu một ID có yêu cầu tách đơn, giữ cùng ID tham chiếu và ghi rõ số chứng từ theo từng phần, kiểm tra đủ dòng và số lượng trước khi kết thúc.

## 2. Đối chiếu giá

1. Dùng giá đã chốt riêng cho ID hoặc ngoại lệ đang áp dụng đúng model, NCC và ngày hiệu lực. Xác nhận việc giá là trước hay sau VAT và ĐVT của giá.
2. Khi không có giá riêng, tra báo giá NCC dùng chung. Ưu tiên cột giá mua/giá đại lý thực sự áp dụng. Nếu không có báo giá phù hợp, dùng giá mua được thiết lập cho đúng mã trong MISA khi có căn cứ cho đúng NCC và ĐVT. Khi nguồn giá lệch hoặc hết hạn mà chưa có xác nhận thay thế, hỏi dữ liệu còn thiếu trước khi cất.
3. Nhập đơn giá **chưa VAT** và thuế từng dòng. Nếu giá đã gồm VAT, chỉ quy đổi sau khi xác nhận thuế suất, theo công thức giá trước VAT = giá gồm VAT / (1 + thuế suất). Kiểm số lượng tối thiểu và quy cách đóng gói khi báo giá yêu cầu.

## 3. Lập và cất đơn trong MISA

Mở **2024 - lasa (CT) → Mua hàng → Đơn mua hàng**. Tìm theo ID quy trình, kể cả trong kết quả ngoài khoảng ngày mặc định nếu ngày đơn cũ. So khớp chứng từ đã có với NCC, ID, các dòng hàng và ngày. Khi tạo mới, giữ đủ số 0 đầu trong số đơn bán.

| Trên AMIS | Trên đơn mua MISA |
| --- | --- |
| Nhà cung cấp đã xác minh | Mã và tên NCC theo hồ sơ MISA, đối chiếu MST nếu có |
| Người lên yêu cầu | Nhân viên mua hàng |
| Ngày lên yêu cầu | Ngày đơn hàng |
| Ngày cần hàng hoặc ngày giao đã được chốt lại | Ngày giao hàng |
| Số đơn bán | MÃ ĐƠN HÀNG BÁN |
| Kho nhận | **Kho** trên từng dòng và **KHO NHẬP HÀNG** giống nhau, dùng mã **HN, HCM, KA hoặc NCC** |
| Cách giao, mã Viettel Post, chành xe và lưu ý giao | **TÌNH TRẠNG VẬN CHUYỂN**. Ghi nguyên mã vận đơn có trên yêu cầu. Phân biệt mã vận đơn với mã đơn bán có tiền tố VTP. |
| Địa điểm và đầu mối nhận | **Địa điểm giao hàng**, lấy đúng nơi đã xác nhận. Nếu hồ sơ tự điền nhiều địa chỉ, dùng địa điểm phù hợp được ghi trên ID. |
| Thông tin thanh toán/hóa đơn đã chốt | Trường điều khoản/ghi chú phù hợp, đối chiếu với yêu cầu. Nếu chỉ ghi “đặt cọc”, ghi nhận yêu cầu và xác nhận thêm khi cần số tiền hoặc tỷ lệ. |
| ID AMIS | ID QUY TRÌNH |

Kiểm lại pháp nhân, các trường trên, mã và biến thể, ĐVT, số lượng, giá chưa thuế, VAT và tổng thanh toán. Tìm lại ID trước khi cất. Sau khi cất, xác nhận số DMH và kiểm tra chứng từ lưu đúng ID. Khi kết quả cất không rõ, tìm lại ID và số DMH trước khi thử tạo thêm.

## 4. Xuất và lưu PDF

1. Mở đúng DMH, chọn **In → MauDonMuaHang → Xuất file → Xuất PDF**. Trong thư mục tải xuống có thể có nhiều PDF trùng tên mẫu, mở tệp và xác nhận số DMH.
2. Đối chiếu số đơn, ID, NCC, MST/địa chỉ, nhân viên, kho nhận, ngày giao, tên hàng/biến thể, ĐVT, số lượng và ghi chú nhìn thấy trên mẫu. Kiểm đơn giá, VAT và tổng trên chứng từ MISA nếu mẫu PDF không hiển thị giá. Nếu thông tin bắt buộc cho chuyến hàng không hiện trên PDF, xác minh lại trước khi gửi.
3. Đặt tên `[ID]-[DMH] - [Nhân viên mua hàng] - Kho [mã kho].pdf`. Nếu tách đơn, mỗi DMH có một PDF. Lưu đúng thư mục năm/tháng trên server và xác nhận mở lại PDF. Nếu trùng tên và nội dung khác, đối chiếu phiên bản trước khi thay thế.

## 5. Gửi theo chỉ dẫn và đánh dấu hoàn tất

- Xác định từng nhóm, người cần tag và lời nhắn theo chỉ dẫn hiện hành của đúng NCC/ID. Nhóm nội bộ mặc định là **ĐƠN HÀNG MUA AI** khi phạm vi có gửi nội bộ. Khi lời giao chỉ ghi “lên đơn và gửi”, dùng tuyến đã được chốt cho NCC đó. Nếu chưa có tuyến đã chốt, hỏi Kinh doanh về nơi nhận và có cần gửi bản nội bộ hay không.
- Nếu chưa rõ tuyến gửi, hỏi **Kinh doanh đã tạo ID** qua đầu mối làm việc được phép sử dụng. Ví dụ “ID [số] nhờ bạn xác nhận đơn gửi cho nhà cung cấp nào, người nhận hoặc cần tag ai và gửi qua nhóm/kênh nào.” Nếu chưa có kênh được phép để hỏi trực tiếp, báo người giao việc chuyển câu hỏi tới Kinh doanh. Nếu Kinh doanh chỉ định Kế toán thu mua chuyển tiếp, xác nhận nhóm và người được giao rồi gửi theo chỉ dẫn. Nếu mới xong phần đơn/PDF, báo rõ phần gửi đang chờ.
- Trên Zalo Web, mở đúng nhóm, tìm theo ID và DMH trước khi gửi, kể cả tệp mang tên cũ. Dùng **Đính kèm File → Chọn File** và chọn PDF đã kiểm tra. Chọn đúng tài khoản từ danh sách `@`, sau đó gửi lời nhắn theo chỉ dẫn. Xác nhận tệp xuất hiện và trạng thái gửi đã hoàn tất, kiểm tra thẻ trong tin nhắn đã gửi. Nếu tệp đã có thì chỉ bổ sung lời nhắn còn thiếu. Khi mất kết nối, chờ kết nối ổn định và tra lịch sử lại trước khi thử gửi.
- Khi đã gửi đủ các nơi được giao, trở lại AMIS, mở đúng ID, kiểm mục Bình luận. Nếu chưa có dấu xác nhận hoàn tất, đăng đúng `done` và xác nhận bình luận xuất hiện. Sau đó báo ID, DMH, vị trí PDF, từng nhóm đã gửi và phần còn chờ nếu có.

### Các nhóm đã được hướng dẫn

Đối chiếu NCC và yêu cầu hiện hành của ID trước khi dùng. Cột nhóm NCC chỉ hướng dẫn nơi gửi ra ngoài. Gửi nhóm nội bộ theo tuyến đã chốt hoặc phạm vi đã giao.

| NCC | Nhóm Zalo | Người được tag | Lời nhắn |
| --- | --- | --- | --- |
| I.T.C (KH000121) | LASA - ITC | @Itcvietnam - Mai | LASA gửi đơn nhé |
| Toàn Tâm (KH003737) | LASA - TOÀN TÂM (KINH DOANH) | @Thanh Hằng - Toàn Tâm Xnk | Lasa gửi đơn mua em nhé |
| Takumi (KH003824) | KINH DOANH LASA - TAKUMI | @Takumi Trang - QL CN Miền Nam | LASA gửi đơn hàng nhé. |
| Eco3D | ECO3D - LASA (ECO3D XUẤT) | @ECO3D - Hội | LASA gửi đơn em nhé |
| Quyền Huy (KH003086) | LASA - QUYỀN HUY | @DTB Dat | LASA gửi đơn mua nhé ạ. |

Tuyến I.T.C và Quyền Huy đã được hướng dẫn gửi kèm nhóm **ĐƠN HÀNG MUA AI**. Với NCC chưa có trong bảng hoặc khi chỉ dẫn hiện tại khác bảng, dùng xác nhận theo ID và hỏi Kinh doanh nếu địa chỉ gửi còn thiếu.
