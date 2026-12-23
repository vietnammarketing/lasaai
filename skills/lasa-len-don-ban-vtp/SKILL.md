---
name: lasa-len-don-ban-vtp
description: Lên đơn hàng bán LASA theo Mẫu đơn hàng VTP trên AMIS CRM, tạo vận đơn Viettel Post, ghi mã vận đơn vào MÃ ĐƠN HÀNG và cập nhật bảng hàng lẻ HN hoặc HCM. Dùng khi tạo mới hoặc tiếp tục xử lý đơn VTP.
---

# Lên đơn hàng bán mẫu VTP

Quy trình dành cho nhân viên và AI có quyền thao tác trên AMIS CRM và Google Sheets. Áp dụng cho đơn xuất kho Hà Nội hoặc Hồ Chí Minh theo **MẪU ĐƠN HÀNG VTP**.

## 1. Tạo đơn bán trên AMIS CRM

1. Nhận tên hoặc mã khách hàng, tên hoặc mã hàng, size và số lượng từng dòng. Dùng kho người tạo đơn chỉ định. Nếu chưa có kho, tra tồn theo từng size trong **Thông tin hàng hóa → Chọn hàng hóa**. Chọn kho đủ toàn bộ đơn nếu chỉ có một kho phù hợp và chỉ dẫn của người tạo cho phép. Hỏi người tạo nếu có nhiều phương án, cần chia hàng, hoặc kho được chỉ định thiếu hàng.
2. Mở [Đơn hàng AMIS CRM](https://amisapp.misa.vn/crm/sale-order/list) → **Thêm** → **MẪU ĐƠN HÀNG VTP**. Chọn đúng hồ sơ khách. Nếu tiếp tục một đơn đã lưu hoặc chưa rõ lần lưu trước có thành công, tìm và mở đơn phù hợp trước khi tạo mới.
3. Điền **XUẤT KHO**, chọn **Đơn vị** tương ứng và kiểm tra cột **Kho** trên từng dòng. Bộ lọc kho trong cửa sổ chọn hàng chỉ dùng để tra tồn. Nếu CRM hỏi cập nhật đơn giá khi đổi đơn vị, dùng giá theo chính sách của đơn vị đã chọn. Kiểm tra lại các dòng nếu có giá đã chốt.

   | XUẤT KHO | Đơn vị | Kho trên từng dòng |
   |---|---|---|
   | HN | LASA HÀ NỘI | HN - Kho HN |
   | HCM | LASA HỒ CHÍ MINH | HCM - Kho HCM |

4. Chọn đúng mã theo size hoặc quy cách. Nhập số lượng, kiểm tra đơn giá CRM và tổng tiền. Điền **Hạn giao hàng** theo ngày đã chốt. Nếu dùng mốc lên đơn thông thường của LASA, đơn buổi sáng lấy chiều cùng ngày, đơn buổi chiều lấy ngày hôm sau. Đây là hạn nhập trên CRM. Thời gian giao dự kiến của Viettel Post được xem riêng ở bước vận đơn.
5. Chọn **Giao qua dịch vụ THỨ 3 (GHN-VTP-AHA...)**. Rà soát người nhận, số điện thoại và địa chỉ giao. Dùng thông tin khách đã xác nhận hoặc CRM đã điền. Khi có thông tin địa chỉ đầy đủ, điền cả số nhà, đường phố, tỉnh/thành và phường/xã vào các trường tương ứng. Hỏi lại nếu địa chỉ giao có hai phiên bản hoặc thiếu thông tin cần thiết.
6. Lưu đơn rồi kiểm tra **Số đơn hàng** do CRM cấp, ví dụ `VTP0001234`. Ghi lại số đơn để dùng ở bảng theo dõi. Trường **MÃ ĐƠN HÀNG** sẽ điền sau khi có mã vận đơn.

## 2. Tạo vận đơn Viettel Post

1. Trên đơn đã lưu, mở menu **⋯** góc phải → **Giao hàng**. Nếu đơn đã có mã vận đơn, mở **Xem chi tiết vận đơn** để đối chiếu và tiếp tục từ bước 3.
2. Chọn gói Viettel Post theo **tổng số đôi giày trên đơn**. Tính trọng lượng riêng từ số lượng thực tế.

   | Tổng số đôi | Gói trên CRM | Trọng lượng nhập | Dịch vụ Cam kết sản lượng |
   |---|---|---|---|
   | 1–2 đôi | **DƯỚI 10 KG** | Số đôi × 2.000 g | **Cam kết sản lượng 07** |
   | Từ 3 đôi | **TRÊN 10 KG** | Số đôi × 2.000 g | **Cam kết sản lượng 06** |

   Ví dụ 3 đôi dùng gói **TRÊN 10 KG** và nhập **6.000 g**. Mốc chọn gói theo số đôi. Với đơn có hàng khác và chưa có quy ước cân nặng, hỏi người tạo đơn về cách tính phần hàng đó.
3. Sau khi đổi gói, kiểm tra lại **Người gửi** vì CRM có thể tự đổi sang kho khác. Chọn hồ sơ LASA khớp kho xuất trên đơn và gói Viettel Post. Ví dụ ở gói **TRÊN 10 KG**, đơn HN chọn **KHO LASA HN (nặng)**. Nhập kích thước tạm **5 × 5 × 5 cm** vào các ô **Dài**, **Rộng**, **Cao**. Kiểm tra dịch vụ, người nhận và cước CRM hiển thị. Chỉ nhập thu hộ khi có chỉ dẫn cho đơn đó.
4. Xác nhận với người tạo đơn **đầu gửi hay đầu nhận trả cước** trước khi lưu. Nếu người tạo đã chỉ định rõ cho đơn đang làm, chọn theo chỉ định. Trong mục **Người trả cước**, chọn **Người gửi** hoặc **Người nhận** tương ứng.
5. Bấm **Lưu** và xác minh CRM đã nhận **Mã vận đơn** cho đúng số đơn bán. Nếu đang chờ phản hồi, kiểm tra chi tiết đơn hoặc **Xem chi tiết vận đơn** trước khi thử lại. Khi Viettel Post trả lỗi, kiểm tra điện thoại, địa chỉ có cấu trúc, dịch vụ và cước. Ví dụ nếu địa chỉ chỉ có ở ô văn bản, bổ sung các trường địa giới từ địa chỉ đã xác nhận. Chỉ thử lại sau khi xác định lần trước thất bại và đã sửa dữ liệu liên quan. Nếu vẫn thiếu thông tin hoặc lỗi không rõ nguyên nhân, báo lại người tạo đơn.

## 3. Dán mã vận đơn vào MÃ ĐƠN HÀNG

Mở lại đơn bán đã có vận đơn. Sao chép đúng nội dung trường **Mã vận đơn** → **Sửa** → dán vào **MÃ ĐƠN HÀNG** → **Lưu**. Mở lại hoặc đọc màn hình sau khi lưu để đối chiếu hai mã trùng nhau. Giữ nguyên **Số đơn hàng** do CRM cấp.

## 4. Cập nhật bảng theo dõi hàng lẻ

Chọn tệp theo **kho xuất trên đơn bán** và mở tab đúng tháng của ngày cập nhật theo giờ Việt Nam.

| Kho | Google Sheets |
|---|---|
| HN | [HÀ NỘI - THEO DÕI HÀNG LẺ 2026](https://docs.google.com/spreadsheets/d/17PzD0JTHKqTuwGOJ75TiBu0LrdXGohfSozK5emSppsg/edit?gid=1174050725#gid=1174050725) |
| HCM | [HCM - THEO DÕI HÀNG LẺ 2026](https://docs.google.com/spreadsheets/d/13-dUgUQhTN-p_vhAXyz4xgCDuEnXJ5Ljc33Rg3ZQzgI/edit?gid=371753068#gid=371753068) |

1. Đọc tiêu đề và các dòng gần nhất của tab. Kiểm tra cả **MVĐ** và **Đơn hàng** để tránh nhập trùng. Nếu một trong hai mã đã có, đối chiếu dòng đó trước khi bổ sung dữ liệu. Dùng hàng trống kế tiếp và giữ nguyên STT có sẵn.
2. Dán theo thứ tự đang dùng trong tab. Ví dụ bảng HN tháng 12/2026 điền từ cột B đến I theo thứ tự sau.

   | Cột | Giá trị |
   |---|---|
   | B · Ngày | Ngày hiện tại tại Việt Nam, theo cách hiển thị của tab |
   | C · MVĐ | Mã vận đơn Viettel Post đã xác minh |
   | D · ĐVVC | Viettel |
   | E · Tên hàng hóa | Tên hàng và size/số lượng, ví dụ `Giày CADOR S3 MID size 42/1 + 43/2` |
   | F · Sl | Tổng số lượng, ví dụ `3` |
   | G · Sale | Nhân viên lên đơn, dùng cách ghi tên đang có trong bảng, ví dụ `Trang` cho Phan Trang |
   | H · Đơn hàng | Số đơn bán VTP do CRM cấp, giữ đủ tiền tố và số 0 |
   | I · Ghi chú cước | `Đầu nhận trả phí` hoặc `Đầu gửi trả phí` theo vận đơn |

3. Đọc lại dòng vừa dán và xác nhận Google Sheets đã lưu. Báo cho người tạo số đơn bán, mã vận đơn, bên trả cước và vị trí dòng trong bảng. Nếu dừng giữa chừng, báo bước cuối đã xác minh để lần tiếp theo mở đúng đơn và tiếp tục.
