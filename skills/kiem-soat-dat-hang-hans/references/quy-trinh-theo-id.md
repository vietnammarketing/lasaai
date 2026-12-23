# Quy trình theo ID

## 1. Tra yêu cầu trên AMIS

1. Mở bộ lọc Hans hoặc danh sách chung theo [hướng dẫn truy cập](truy-cap-va-du-lieu.md). Nếu dùng danh sách chung, tìm theo ID được giao hoặc từ khóa **HANS**, lọc **Đang thực hiện**, xem hết các trang và xác minh cột **Công việc** đúng **THU MUA ĐẶT HÀNG**. Kiểm tra tiêu đề và chi tiết để phân biệt Hans là nhà cung cấp hay chỉ xuất hiện trong tên khách hàng hoặc nội dung khác.
2. Đọc thông tin yêu cầu, **Hoạt động**, **Bình luận**, ghi chú **SET UP MÃ**, ảnh và tệp đính kèm. Đối chiếu thay đổi đã được người giao việc xác nhận, đặc biệt khi size hoặc số lượng khác giữa các nguồn. Nếu đã ghi **done**, ghi số DMH hoặc người dùng báo đã cất, kiểm tra hồ sơ trước khi tiếp tục. Chỉ làm phần còn thiếu trong phạm vi được giao.
3. Ghi nhận người yêu cầu/sale, ngày lên yêu cầu, ngày cần hàng, số đơn bán nếu có, kho và cách giao, địa điểm và người nhận, mã Viettel Post hoặc chành xe nếu có. Với từng dòng hàng, ghi đủ model, mã MISA, size/màu/quy cách, ĐVT và số lượng. Giữ các dòng và biến thể riêng để đối chiếu với đơn mua.

Lịch tra soát đã dùng cho Hans chạy mỗi 60 phút từ 08:00 đến 16:00 trong khung 08:00–16:30, thứ Hai đến thứ Bảy theo giờ Việt Nam. Chế độ lịch chỉ đọc và báo ID mới đủ thông tin, ID có hai pháp nhân, ID thiếu dữ liệu hoặc có vướng mắc mới. Kết thúc yên lặng khi không có thay đổi. Việc cài hoặc sửa lịch cần yêu cầu riêng.

## 2. Xác minh mã, giá và pháp nhân

1. Trong **2024 - lasa (CT) → Mua hàng → Hàng hóa, dịch vụ**, lọc **Đang sử dụng**. Tìm theo model hoặc mã bắt đầu **HANS_**, chọn đúng mã đã có cho biến thể. Tra theo cách viết có hoặc bỏ gạch nối của model nếu cần, ví dụ **HS-60** và **HS60**. Đối chiếu tên hàng và size trên danh mục với yêu cầu. Ví dụ mã có thật theo cách đặt tên được cung cấp là `HANS_16LU_405`. Giữ nguyên hậu tố của mã danh mục, kể cả khi size có phần lẻ hoặc có nhiều quy cách cùng model. Nếu không thấy mã khớp hoặc có nhiều mã chưa phân biệt được, báo ID và dòng hàng cần xác nhận.
2. Mở nguồn báo giá hiện hành, vào **Trang tính1** (gid 0), tra **TÊN HÀNG** ở cột B, **NHÀ CUNG CẤP** ở cột C và **ĐƠN GIÁ CHƯA VAT** ở cột D. Đọc lại khi lên đơn vì bảng được cập nhật liên tục. Đối chiếu quy cách và ĐVT của giá. Giá riêng đã được xác nhận cho ID được áp dụng trong phạm vi của xác nhận. Nếu thiếu giá báo, chỉ dùng giá mua đã thiết lập cho đúng mã khi xác minh được NCC và ĐVT. Nếu thiếu giá/pháp nhân hoặc dữ liệu mâu thuẫn, hỏi trước bước cất.

| Giá trị cột C | Hồ sơ NCC trong MISA |
| --- | --- |
| HANS VIỆT NAM | **KH002062** · CÔNG TY TNHH MỘT THÀNH VIÊN HANS VIỆT NAM |
| HANS SAFETY | **KH003254** · CÔNG TY TNHH THƯƠNG MẠI DỊCH VỤ HANS SAFETY |

Ví dụ khi đối chiếu bảng giá, **HS-90** thuộc Hans Việt Nam và **HS-60** thuộc Hans Safety. Luôn xác định pháp nhân theo cột C của dòng hiện hành. Khi được giao lập đơn cho một ID có hàng của cả hai pháp nhân, chủ động gom dòng theo cột C, lập và **Cất** một đơn cho mỗi pháp nhân, giữ cùng **ID QUY TRÌNH** trên hai chứng từ rồi lưu mỗi DMH thành một PDF. Kiểm đủ dòng và số lượng trên cả hai đơn. Nếu một pháp nhân đã có đơn đúng, dùng lại DMH đó và chỉ lập phần còn thiếu. Khi thông tin NCC trên yêu cầu mâu thuẫn với cột C ở một dòng cụ thể, xác minh dòng đó trước khi cất đơn có dòng bị ảnh hưởng.

## 3. Lập và cất đơn mua trên MISA

1. Vào **Mua hàng → Đơn mua hàng** trong **2024 - lasa (CT)**. Tìm theo **ID QUY TRÌNH**, mở rộng khoảng ngày nếu cần. Kiểm tra cả DMH đã ghi nhận và NCC tương ứng. Nếu hồ sơ đã có và khớp, dùng số đơn đó để tiếp tục. Nếu hồ sơ lệch, xác minh với người phụ trách trước khi sửa hoặc tạo thêm.
2. Khi cần tạo, chọn **Thêm** và nhập theo bảng sau.

| Căn cứ trên yêu cầu | Trường MISA |
| --- | --- |
| Pháp nhân đã đối chiếu ở cột C | Mã và tên NCC theo bảng trên |
| Người lên yêu cầu | Nhân viên mua hàng |
| Ngày lên yêu cầu | Ngày đơn hàng |
| Ngày cần hàng hoặc ngày giao đã chốt lại | Ngày giao hàng |
| ID AMIS | ID QUY TRÌNH |
| Số đơn bán nếu có | MÃ ĐƠN HÀNG BÁN, giữ số 0 đầu |
| Kho nhận trên ID | **KHO NHẬP HÀNG** và **Kho** trên từng dòng, dùng mã hợp lệ **HN, HCM, KA, NCC** |
| Địa điểm và đầu mối nhận đã chốt | Địa điểm giao hàng và trường liên hệ nếu có |
| Cách giao, mã Viettel Post, chành xe, lưu ý giao | TÌNH TRẠNG VẬN CHUYỂN, giữ nguyên mã vận đơn và phân biệt với số đơn bán có tiền tố VTP |
| Mã hàng đã xác minh | Mã, ĐVT, số lượng, đơn giá chưa VAT và thuế suất áp dụng cho từng dòng |

3. Kiểm lại ID, pháp nhân, ngày, kho và địa chỉ giao, mã và biến thể, ĐVT, số lượng, giá chưa VAT, thành tiền, VAT và tổng. Xác định thuế suất theo chứng từ/quy định áp dụng hoặc xác nhận của kế toán khi chưa rõ. Tìm lại ID trước khi bấm **Cất** để tránh trùng khi xử lý đồng thời.
4. Bấm **Cất**, ghi số DMH thực tế và mở lại bản đã lưu trong danh sách để xác minh ID, NCC và các dòng chính. Nếu MISA hiển thị lỗi hoặc chưa rõ trạng thái, đọc thông báo, tra theo ID và số DMH trước khi thử cất lại. Dùng số sau khi lưu thành công vì số trên màn hình nhập có thể thay đổi.

## 4. Xuất, lưu và đối chiếu PDF

1. Mở chứng từ đã cất. Chọn **In → MauDonMuaHang → Xuất file → Xuất PDF**. Nếu Chrome tạo nhiều tệp có tên mẫu giống nhau, mở tệp và kiểm tra số DMH trong nội dung.
2. So với yêu cầu và đơn đã lưu, kiểm tra số DMH, NCC, kho/địa chỉ giao, mã hoặc tên hàng/biến thể, ĐVT, số lượng và ghi chú giao nhận. Kiểm ID, giá, VAT và tổng trên MISA nếu mẫu in không hiển thị các trường đó.
3. Đặt tên **`ID-Số đơn mua-Tên sale-Kho nhận.pdf`**. Dùng tên sale và kho nhận trên yêu cầu, giữ dấu và khoảng trắng trong mỗi trường, nối các trường bằng gạch ngang liền. Ví dụ **`50602-DMH00572-Tuyết Thanh-Kho NCC.pdf`**.
4. Lưu vào thư mục mua hàng đúng tháng/năm của **Ngày đơn hàng** trên máy chủ theo [bảng đường dẫn](truy-cap-va-du-lieu.md). Mở lại bản trên server và xác nhận đúng số DMH. Nếu chưa lưu được lên server, giữ tệp tạm, báo rõ vị trí và bước lưu còn chờ.

## 5. Gửi Zalo và bàn giao

1. Khi được giao gửi, áp dụng cùng tuyến cho Hans Việt Nam và Hans Safety. Tra trong từng nhóm theo ID và DMH, kể cả tệp mang tên cũ, để tránh gửi trùng.
2. Gửi PDF đã kiểm vào **ĐƠN HÀNG MUA AI**. Gửi cùng PDF vào **LASA - HANS**, chọn đúng **Giày HANs Kha** trong danh sách gắn thẻ bằng chức năng `@` của Zalo và gửi lời nhắn **LASA gửi đơn hàng.**
3. Xác nhận PDF hiển thị và gửi thành công ở từng nhóm, kiểm thẻ người nhận trong tin nhắn đã gửi. Nếu PDF đã có, chỉ bổ sung lời nhắn hoặc thẻ còn thiếu khi được giao. Nếu gián đoạn, tra lịch sử trước lần gửi lại. Nếu thiếu quyền nhóm, mất kết nối kéo dài hoặc chưa tìm được đúng người, báo nhóm và bước còn chờ.
4. Báo theo ID gồm số DMH theo pháp nhân, vị trí PDF đã lưu, tình trạng gửi từng nhóm và vướng mắc nếu có. Khi nhiệm vụ chỉ tra soát, báo trạng thái và thông tin cần bổ sung. Dùng đơn và PDF đã có để tiếp tục phần việc còn thiếu.
