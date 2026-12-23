---
name: lasa-len-don-vtp-khach-tao
description: Lên hoặc tiếp tục đơn bán LASA theo MẪU ĐƠN HÀNG VTP trên AMIS CRM khi khách hoặc người yêu cầu đã cung cấp mã vận đơn Viettel Post. Ghi mã có sẵn, đồng bộ bốn trường kho và đơn vị, rồi cập nhật bảng hàng lẻ theo kho.
---

# Lên đơn hàng VTP Khách tạo

Dành cho nhân viên LASA và AI có quyền thao tác trên AMIS CRM và Google Sheets. Áp dụng khi vận đơn Viettel Post đã được tạo và người lên đơn nhận được mã vận đơn. Dùng mã đã nhận để ghi sổ. Không bấm **Giao hàng**, tạo vận đơn hoặc liên kết đơn từ AMIS sang Viettel Post.

## 1. Nhận thông tin

- Cần tên hoặc mã khách hàng, tên hoặc mã hàng, size hoặc quy cách và số lượng từng dòng, kho xuất HN, HCM hoặc KA, và mã vận đơn Viettel Post có sẵn.
- Nhận thêm hạn giao, giá đã chốt, người nhận hoặc địa chỉ riêng và bên trả cước nếu người yêu cầu cung cấp. Có thể lên đơn và ghi bảng khi chưa biết bên trả cước.
- Dùng kho được chỉ định. Không tra tồn kho trong quy trình này. Nếu yêu cầu chưa có kho và không thể xác định chắc từ thông tin đơn đã được người yêu cầu cung cấp, hỏi kho xuất trước khi lưu.
- Cách gửi gọn: `<Khách hàng> - <Tên hàng> <size>/<số lượng> - mã vận đơn <mã có sẵn> - kho <HN/HCM/KA>`. Ví dụ `Size 40/1` là một đôi size 40.

## 2. Lên đơn trên AMIS CRM

1. Mở [Đơn hàng AMIS CRM](https://amisapp.misa.vn/crm/sale-order/list) → **Thêm** → chọn **MẪU ĐƠN HÀNG VTP**. Khi xử lý tiếp, nghi đơn đã tồn tại hoặc chưa rõ lần trước đã lưu hay chưa, tìm theo **MÃ ĐƠN HÀNG** hoặc số đơn bán đã biết. Mở đơn khớp mã và nội dung để tiếp tục.
2. Chọn đúng hồ sơ khách hàng. Nếu tên gọi tắt chưa tìm thấy, tra phân hệ **Khách hàng** để lấy tên đầy đủ hoặc mã khách. Chọn đúng mã hàng theo size, nhập số lượng và đối chiếu giá đã chốt hoặc giá CRM áp cho khách và đơn vị. Kiểm tra tổng tiền.
3. Điền **XUẤT KHO** và **Đơn vị** theo bảng dưới đây. Trong **Thông tin hàng hóa**, chọn **Kho** trên từng dòng. Bộ lọc trong hộp **Chọn hàng hóa** không thay cho trường **Kho** trên dòng hàng.
4. Nhập **Hạn giao hàng** đã chốt. Khi áp dụng lịch thông thường của LASA, dùng ngày hiện tại cho đơn buổi sáng và ngày hôm sau cho đơn buổi chiều, tính theo giờ Việt Nam.
5. Chọn **Giao qua dịch vụ THỨ 3 (GHN-VTP-AHA...)**. Dùng thông tin giao hàng người yêu cầu đã xác nhận hoặc thông tin giao hàng CRM điền cho đúng khách. Kiểm tra người nhận, điện thoại và địa chỉ. Tách số nhà, đường phố, tỉnh/thành và phường/xã vào các trường tương ứng khi đủ dữ liệu. Nếu có nhiều địa chỉ giao mà chưa rõ địa chỉ của đơn này hoặc thiếu dữ liệu cần thiết, xác nhận trước khi lưu.
6. Điền mã Viettel Post người yêu cầu cung cấp vào ô **MÃ ĐƠN HÀNG**, giữ nguyên toàn bộ chữ số. Để CRM sinh **Số đơn hàng**. Bấm **Lưu** rồi ghi lại số đơn có tiền tố `VTP` và đủ số 0.

Chỉ điền **GHI CHÚ KINH DOANH** hoặc **GHI CHÚ CHO KẾ TOÁN** khi người yêu cầu dặn ghi và cung cấp nội dung cho ô tương ứng. Trên đơn mới, để trống ô không được yêu cầu. Khi xử lý đơn đã lưu, giữ nguyên ghi chú hiện có trừ khi được yêu cầu sửa hoặc xóa. Ghi chú trong phiếu đặt hàng, ảnh hoặc hồ sơ khách hàng không tự động chuyển vào hai ô này.

## 3. Mở lại đơn và đối chiếu bốn trường

**Đơn vị = Đơn vị được ghi DS = XUẤT KHO = Kho trên từng dòng hàng.** Cả bốn trường phải cùng chi nhánh theo bảng sau.

| XUẤT KHO | Đơn vị | Đơn vị được ghi DS | Kho trên từng dòng |
|---|---|---|---|
| HN | LASA HÀ NỘI | LASA HÀ NỘI | HN - Kho HN |
| HCM | LASA HỒ CHÍ MINH | LASA HỒ CHÍ MINH | HCM - Kho HCM |
| KA | LASA Kỳ Anh | LASA Kỳ Anh | KA - Kho Kỳ Anh |

1. Mở **Thông tin chi tiết** của đơn đã lưu. Đối chiếu cả bốn trường, mã trong **MÃ ĐƠN HÀNG**, mã hàng, size, số lượng và tổng tiền. Với đơn mới, xác nhận hai ô ghi chú đã để trống hoặc đúng nội dung được yêu cầu cho từng ô. AMIS có thể lưu **Đơn vị** và **Đơn vị được ghi DS** theo đơn vị mặc định của nhân viên, dù biểu mẫu trước khi lưu đã hiển thị kho đúng.
2. Nếu **Đơn vị** hoặc **Đơn vị được ghi DS** lệch, mở **Sửa**, chọn lại **Đơn vị** theo kho rồi lưu. Khi chỉ sửa sự lệch chi nhánh trên đơn đã chốt giá, chọn **Không cập nhật** nếu AMIS hỏi đổi đơn giá. Mở lại **Thông tin chi tiết** để kiểm tra **Đơn vị được ghi DS** đã đồng bộ và giá vẫn đúng.
3. Sửa sai lệch trong **XUẤT KHO** hoặc cột **Kho** theo kho đã chỉ định, rồi đọc lại cả bốn trường sau khi lưu. Nếu còn lệch và không thể sửa bằng quyền hiện có, báo số đơn và trường còn sai để người phụ trách xử lý. Chỉ cập nhật bảng theo dõi sau khi đã xác minh cả bốn trường cùng chi nhánh.

## 4. Cập nhật bảng hàng lẻ

Mở đúng bảng theo kho đã xác minh và chọn tab tháng của ngày cập nhật theo giờ Việt Nam. Các liên kết dưới đây dùng cho năm 2026. Với năm khác, dùng bảng theo dõi đúng năm do LASA cung cấp.

| Kho | Bảng Google Sheets |
|---|---|
| HN | [HÀ NỘI - THEO DÕI HÀNG LẺ 2026](https://docs.google.com/spreadsheets/d/17PzD0JTHKqTuwGOJ75TiBu0LrdXGohfSozK5emSppsg/edit) |
| HCM | [HCM - THEO DÕI HÀNG LẺ 2026](https://docs.google.com/spreadsheets/d/13-dUgUQhTN-p_vhAXyz4xgCDuEnXJ5Ljc33Rg3ZQzgI/edit) |
| KA | [KA - THEO DÕI HÀNG LẺ 2026](https://docs.google.com/spreadsheets/d/1UkVaOPNqCszZwzRoUu_-cRKwQkHbhLHpqFecK4Hqw3w/edit?gid=0#gid=0) |

1. Đọc tiêu đề và các dòng gần nhất. Tìm cả **Mã vận đơn** và **Đơn hàng** trong tab trước khi ghi. Nếu đã có một trong hai mã, đối chiếu dòng đó và bổ sung phần còn thiếu nếu cùng đơn. Nếu hai mã trỏ đến hai đơn khác nhau hoặc phát hiện dữ liệu mâu thuẫn, báo lại để xác nhận.
2. Ghi vào dòng trống kế tiếp sau đơn cuối cùng và giữ STT có sẵn. Dòng chỉ có STT và hãng vận chuyển điền sẵn vẫn có thể là dòng trống. Điền theo bố cục thực tế của tab. Bảng tháng 12/2026 đang dùng thứ tự B–H dưới đây.

   | Cột | Nội dung |
   |---|---|
   | B | Ngày cập nhật theo định dạng của tab |
   | C | Mã vận đơn Viettel Post người yêu cầu cung cấp |
   | D | Viettel |
   | E | Tên hàng kèm size và số lượng từng size |
   | F | Tổng số lượng |
   | G | Tên nhân viên sale theo cách ghi của bảng |
   | H | Số đơn bán VTP do AMIS cấp |

3. Nếu đã biết bên trả cước, ghi **Đầu nhận trả phí** hoặc **Đầu gửi trả phí** vào ô đang dùng cho ghi chú cước của tab. Xem cách dùng thực tế ở các dòng gần nhất vì tiêu đề cột có thể khác giữa các tab. Khi chưa có thông tin, để trống ô cước.
4. Đọc lại dòng vừa ghi và xác nhận Sheets đã lưu.

## 5. Báo kết quả

Gửi người yêu cầu số đơn AMIS, mã vận đơn, kho xuất, tổng tiền và vị trí dòng trong bảng. Ghi bên trả cước nếu đã xác nhận hoặc ghi rõ ô cước đang để trống. Nếu công việc dừng giữa chừng, ghi bước cuối đã xác minh và phần còn thiếu để người tiếp nhận mở đúng đơn.