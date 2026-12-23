# Tra nguồn và trình bảng báo giá LASA

## Kiểm tra máy khi cài kỹ năng

1. Khi được yêu cầu kiểm tra sau khi cài hoặc khi dùng kỹ năng lần đầu trên một máy Windows của Kinh doanh, chạy PowerShell bằng tài khoản đang dùng Codex trên máy đó. Gọi script bằng đường dẫn thực của bản cài, ví dụ `& '<thu muc ky nang>\scripts\kiem-tra-server-bao-gia.ps1' -KiemTraGhi`. Nếu đang được giao một báo giá có ngày lập cụ thể, truyền `-NgayLap` theo ngày đó, ví dụ `-NgayLap '2027-01-04'`. Nếu chưa xác minh được máy đang dùng, thực hiện lại bước kiểm tra khi cần. Khi chạy chỉ để kiểm tra cài đặt, trả kết quả kiểm tra cho Kinh doanh.
2. Script dò ký tự ổ Windows đang gắn dữ liệu chung LASA qua ánh xạ share `\\lasaserver\00. du lieu chung`, rồi thử UNC trực tiếp nếu cần. Nếu máy dùng bí danh server khác đã được LASA xác nhận, có thể truyền `-GocDuLieuChung '<goc du lieu chung>'`. Xác nhận `GocBaoGia`, năm/tháng, `SoLonNhat` và quyền ghi. `-KiemTraGhi` thử ghi bằng tệp tạm tự xóa trong thư mục tháng hiện hữu. Kết quả `SoTiepTheoThamKhao` chỉ phản ánh thời điểm quét. Lần kiểm tra này không cấp số, không tạo thư mục năm/tháng hay file báo giá.
3. Kiểm tra đọc được mẫu chung và nguồn giá cần dùng theo các đường dẫn bên dưới. Với tác vụ cần CRM, kiểm tra trình duyệt vào đúng doanh nghiệp LASA bằng phiên của nhân viên. Nếu nguồn nào thiếu quyền, báo đúng nguồn và lỗi. Vẫn làm phần sơ bộ có dữ liệu, hoặc dùng nguồn do Kinh doanh xác nhận khi phù hợp. Nếu chưa vào được thư mục đích, chờ kết nối hoặc quyền để cấp số và lưu file.

4. Nếu máy chặn chạy tệp PowerShell, dùng thao tác kiểm tra trực tiếp với quyền sẵn có. Chạy `Get-PSDrive -PSProvider FileSystem | Select-Object Name,Root,DisplayRoot` để tìm ổ trỏ về share LASA, hoặc mở đường dẫn UNC trong File Explorer. Mở đúng nhánh năm/tháng của gốc báo giá, xem Excel/PDF và đối chiếu số lớn nhất theo mục lưu file. Khi cần xác minh quyền ghi, thử tạo và xóa riêng một tệp `.tmp` có tên ngẫu nhiên trong thư mục tháng. Báo quyền chưa xác minh nếu thao tác thử bị từ chối.

## Tiếp nhận và hỏi những gì còn thiếu

| Thông tin | Khi nào phải làm rõ |
| --- | --- |
| Nhóm khách và loại giá | Nhóm hoặc loại giá chưa được Kinh doanh bàn giao và có thể làm đổi giá. Khách dùng trực tiếp mua cho nhân sự của đơn vị. Khách thương mại mua để bán lại hoặc phân phối. Khách lẻ mua để dùng cá nhân hoặc gia đình. Việc định danh khách doanh nghiệp mới theo mã số thuế và ngành nghề thuộc bước phân loại riêng. |
| Hồ sơ CRM | Kinh doanh cho biết đã có hồ sơ hay chưa. Nếu hồ sơ trùng tên hoặc dữ liệu thay đổi, hỏi mã hồ sơ/mã số thuế để dùng đúng bản ghi. Với khách chưa có hồ sơ, dùng thông tin được cung cấp và để trống phần chưa xác nhận. |
| Mặt hàng | Nếu tên quá tắt, gần giống nhiều mẫu, có lỗi chính tả hoặc không khớp mã, nêu ứng viên đã tra và hỏi lại trước khi dùng giá. Chốt mã, thương hiệu, phiên bản, Size, màu, quy cách, SL và ĐVT. Đọc kỹ số lượng theo Size và quy đổi quy cách đóng gói nếu nguồn ghi theo thùng, bộ hoặc đôi. |
| Tồn và giao hàng | Hỏi kho ưu tiên, nơi giao, thời hạn, phí hoặc phương án nhận khi ảnh hưởng đến báo giá. Nếu thiếu hàng, xác định số thiếu từng mã/Size và hỏi có chấp nhận chờ, chuyển kho, tách giao hoặc mẫu thay thế. Chỉ dùng phương án khác sau khi được đồng ý. |
| Giá, VAT và phí | Hỏi mức được duyệt khi thiếu nguồn, giá có dấu hiệu quá hạn, mâu thuẫn cùng điều kiện hoặc chênh có thể gây thiệt hại. Xác minh giá trước/sau VAT, thuế suất, chiết khấu, phí và MOQ nếu có. |
| Đầu ra và điều khoản | Nêu đầu ra cần chốt nếu chưa rõ là báo nhanh hay làm file. Với file, xác nhận người báo giá và điều khoản riêng nếu có. Dùng điều khoản mặc định của mẫu khi Kinh doanh chưa chỉ định khác và dự kiến giao đáp ứng. |

Tra song song phần đã đủ dữ liệu. Gộp câu hỏi vào một lượt và ghi cụ thể dòng bị vướng. Báo giá theo đúng số lượng khách cần, ghi rõ phần đang thiếu ở chỗ dành cho người phụ trách. Khi người yêu cầu xác nhận chỉ báo số có sẵn, cập nhật lại SL và tổng.

## Trình duyệt trên máy nhân viên

1. Dùng trình duyệt được cấp quyền và tài khoản AMIS của nhân viên. Nếu tab AMIS đã mở, chọn tab đó. Kiểm tra đúng doanh nghiệp LASA trước khi đọc dữ liệu. Nếu chưa đăng nhập, để người dùng hoàn tất đăng nhập theo giao diện. Khi phiên làm việc thiếu công cụ trình duyệt hoặc quyền CRM, xin bản trích xuất đã xác nhận cho đúng mã/kho và nêu phần chưa tra được.
2. Nếu Kinh doanh nói khách đã có trên CRM, mở **Khách hàng**, tìm theo mã CRM/mã số thuế/tên đầy đủ và mở đúng bản ghi. Đối chiếu tên pháp nhân, liên hệ và địa chỉ nhận cần báo giá với đầu vào. Nếu người dùng giao tra báo giá cũ, mở **Báo giá** và đối chiếu khách, ngày, số lượng và giá đã áp dụng. Báo giá cũ là căn cứ tham chiếu để kiểm tra hiệu lực. [Khách hàng AMIS](https://amisapp.misa.vn/crm/account) · [Danh sách báo giá AMIS](https://amisapp.misa.vn/crm/quote/list)
3. Mở **Hàng hóa**, tìm theo mã hoặc tên. Đọc tên, mã, biến thể, ĐVT, đơn giá, thuế suất và thông tin nguồn đúng loại giá. Giá hiện trong cột **Đơn giá bán** phải được xác định thuộc loại giá nào trước khi dùng cho khách thương mại. [Hàng hóa AMIS](https://amisapp.misa.vn/crm/product/list)
4. Mở **Tra cứu hàng tồn kho**, thường ở biểu tượng kiện hàng có kính lúp trên thanh trên cùng. Nhập mã đầy đủ hoặc tiền tố đã xác minh cho nhiều Size, chọn đúng kho (ví dụ HCM hoặc HN) và đọc cột **SL có thể đặt** theo từng mã. Xem hết các trang kết quả. Ghi kho, thời điểm tra và số có thể đặt; dùng số đã cam kết đặt hàng để giải thích khi cần. Khi chọn kho khác, xác minh bộ lọc mới trước khi lấy số. Trường trống hoặc lỗi truy vấn là chưa xác minh, giá trị chính thức 0 là hết khả dụng tại kho đó.
5. Với yêu cầu giao qua Zalo, chỉ mở đúng cuộc chat người dùng chỉ định khi họ giao đọc nội dung. Xác định tin chốt và biến thể từ ảnh hoặc tin nhắn. Khi không có phiên Zalo, dùng ảnh hoặc nội dung người dùng cung cấp. Kỹ năng chuẩn bị đoạn văn để nhân viên gửi. Việc thực hiện thao tác gửi hoặc tạo/sửa bản ghi CRM cần yêu cầu riêng.

## Nguồn hàng và bảng giá trên máy chủ

Dùng gốc dữ liệu chung tìm được khi kiểm tra máy, hoặc UNC nếu cần. Quyền máy chủ và quyền AMIS được cấp theo tài khoản công ty.

Đường dẫn gốc tài liệu nguồn Kinh doanh trên dữ liệu chung LASA.
```text
\\lasaserver\00. du lieu chung\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh
```

- **Bắt đầu phần tra nhà cung cấp bằng bảng Excel hiện hành** trên share dữ liệu chung LASA. Dùng ổ đã xác minh đang gắn share (Z:, W: hoặc ký tự khác), hoặc dùng UNC bên dưới.

`\\lasaserver\00. du lieu chung\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC\0. Cap nhat tu dong bao gia NCC hang tuan\Tong hop bao gia NCC\LASA - TRA CUU BAO GIA NCC.xlsx`

1. Mở sheet **Tra cứu giá**, tìm theo mã chính xác trước, rồi theo tên hoặc nhà cung cấp khi cần. Khớp màu, Size, quy cách, ĐVT, mức số lượng hoặc MOQ. Với cùng mã khác màu, giữ từng màu theo dòng nguồn. Đọc đúng cột **Giá chưa VAT**, **Giá gồm VAT** hoặc **Giá chưa rõ VAT**, cùng ngày áp dụng, hiệu lực và trạng thái. Nếu nhiều bản cùng điều kiện, ưu tiên bản đang có hiệu lực với ngày áp dụng mới nhất. Dòng hết hạn, chưa rõ VAT hoặc có mâu thuẫn cần xác minh trước khi chốt. Dùng ngày áp dụng trong báo giá để đánh giá hiệu lực, còn ngày sửa tệp giúp phát hiện bản mới.
2. Để lấy ảnh, xác minh điều kiện hoặc đối chiếu báo giá mới chưa vào bảng, lấy **Mã nguồn** và **Trang / dòng nguồn** của mặt hàng, rồi tìm tên tệp trong sheet **Tệp nguồn**. Mở đúng PDF/Excel gốc trong `2026.1124 TỔNG HỢP BÁO GIÁ NCC` và đúng trang hoặc dòng. Lấy ảnh đúng mã, màu và biến thể. Với bộ sản phẩm, xác nhận ảnh thể hiện đúng cấu hình báo. Ghi tệp, trang hoặc dòng, và ngày nguồn trong bảng phụ nếu lập file. Khi tên tệp đã đổi, dùng nhà cung cấp, ngày và mã hàng để xác định lại tệp trước khi dùng.
3. Nếu bảng có dòng khớp rõ ràng, hiệu lực phù hợp, giá và VAT đã xác định, dùng dòng đó làm căn cứ tra nhanh. Mở gốc theo mục đích khi cần ảnh, chi tiết đóng gói, điều kiện giao, xác nhận VAT, giá xung đột hoặc có dấu hiệu có bản cập nhật chưa nhập. Nếu Excel thiếu mã hoặc môi trường hiện tại thiếu quyền vào share, tra tệp gốc đúng NCC nếu tiếp cận được, hoặc dùng bản trích xuất/tệp nguồn do Kinh doanh cung cấp và xác nhận. Ghi rõ phần đang chờ khi chưa đủ căn cứ. Bảng tra phục vụ tra giá nguồn và ảnh; tồn kho LASA và lịch giao vẫn kiểm tra riêng.
- Quy định hệ số bán lẻ là `2026 QUY ĐỊNH XÂY DỰNG GIÁ BÁN LẺ LASA.docx` ở gốc tài liệu nguồn Kinh doanh. Dùng bản được công ty xác nhận có hiệu lực.
- **Tra bảng giá thương mại LASA ngoài CRM** tại file Excel trên Dữ liệu chung dưới đây. Dùng ổ đã xác minh trỏ về Dữ liệu chung hoặc đường dẫn UNC.

`\\lasaserver\00. du lieu chung\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.2112 BAO GIA THUONG MAI LASA\Tong hop bao gia thuong mai\LASA - TRA CUU BAO GIA THUONG MAI.xlsx`

  - Trong sheet **Tra cứu giá**, đối chiếu hãng, mã, màu/Size, đơn vị, quy cách, mức số lượng, VAT và ngày áp dụng. Xem điều kiện đặt hàng và các dòng cảnh báo hoặc thiếu giá trước khi sử dụng.
  - Khi cần xác minh, xem sheet **Tệp nguồn** rồi mở đúng PDF gốc trong thư mục `\\lasaserver\00. du lieu chung\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.2112 BAO GIA THUONG MAI LASA`. Nếu CRM và bảng thương mại cùng điều kiện cho giá khác nhau, xác nhận với Kinh doanh. Khi thiếu nguồn, dùng giá thương mại CRM đã xác minh hoặc nguồn do Kinh doanh xác nhận.
  - Với khách thương mại, dùng bảng này khi cần nguồn giá thương mại ngoài CRM. Với khách trực tiếp và khách lẻ, tra bảng khi cần đối chiếu loại giá thương mại đã được duyệt hoặc làm căn cứ giá đầu vào cho hàng LASA. Áp giá bán theo đúng nhóm khách và quy tắc hiện hành của từng kỹ năng.
- Ưu tiên ảnh LASA tại `\\lasaserver\00. du lieu chung\10. DU LIEU CHUNG LASA\02. HINH ANH SAN PHAM`. Với hàng mua ngoài hoặc khi thư viện LASA thiếu ảnh, lấy ảnh đúng biến thể từ tệp gốc đã xác định qua bảng Excel hoặc nguồn sản phẩm xác minh được. Nếu chưa có ảnh chính xác, báo thiếu ảnh.
- Thông tin người báo giá ở `\\lasaserver\00. du lieu chung\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\03. Danh sách email, số điện thoại Bộ phận kinh doanh.xlsx`. Chọn đúng nhân sự đã được bàn giao.

## Giá và VAT

- **Giá bán đã được ấn định.** Lấy theo loại giá đã xác nhận và định mức cho đúng khách/số lượng. Khi giá nguồn đã gồm VAT, chia cho `1 + thuế suất` để đối chiếu trước VAT. Có sẵn giá lẻ CRM đúng mã thì ưu tiên giá đó trong nhánh bán lẻ. Với thương mại, dùng mức thương mại xác minh được ở CRM hoặc bảng LASA đã duyệt. Hai nguồn phải so cùng loại giá, hiệu lực, nhóm khách, SL và VAT.
- **Xây dựng giá bán lẻ khi chưa có giá CRM.** Dùng giá mua chưa VAT, trực tiếp từ nguồn hoặc quy đổi bằng thuế suất đầu vào xác minh được. Các bậc đang dùng trong mẫu là trên 1.000.000 đ × 1,12, từ 500.000 đến 1.000.000 đ × 1,15, từ 100.000 đến dưới 500.000 đ × 1,20, từ 50.000 đến dưới 100.000 đ × 1,25, từ 20.000 đến dưới 50.000 đ × 1,30, từ 10.000 đến dưới 20.000 đ × 1,35, dưới 10.000 đ × 1,40. Kiểm tra văn bản hiện hành và xác nhận của Kinh doanh khi có tình huống đặc biệt.
- **Ngưỡng cảnh báo nội bộ.** So tỷ lệ `(đơn giá bán trước VAT − giá vốn trước VAT) / giá vốn trước VAT` theo giá vốn đã xác nhận. Bán lẻ dưới 12% và thương mại dưới 6% cần báo Kinh doanh để chốt. Nếu thiếu giá vốn, ghi thiếu căn cứ kiểm tra. Khi lập file, tính trên đơn giá sẽ in sau làm tròn. Giữ cảnh báo, giá vốn và nguồn trong phần nội bộ.
- **Báo giá luôn thể hiện VAT.** Kiểm tra mức thuế theo nguồn đáng tin cậy cho từng mã. Phí giao, chiết khấu và điều kiện riêng dùng dữ liệu đã duyệt. Nếu chỉ trả giá lẻ đã gồm VAT trên CRM, có thể báo thẳng đúng giá đó trong tin nhắn. Khi báo miệng giá lẻ xây từ giá mua, tính từ giá chưa VAT theo quy định và áp cách làm tròn riêng cho kênh này nếu LASA đã quy định. Nếu dự kiến lập file, dùng cách làm tròn của mẫu ngay trong bản sơ bộ để khớp số sẽ in. Nêu chênh làm tròn nếu nó làm thay đổi số tiền so với giá khách đã được báo.
- Khi lập file, mẫu hiện hành làm tròn O trước VAT thành H. Trên 100.000 đ làm tròn đến nghìn, từ 10.000 đến 100.000 đ làm tròn đến trăm, dưới 10.000 đ làm tròn đến chục. Tiền hàng là tổng H × SL. VAT là tổng tiền từng dòng nhân mức thuế dòng đó rồi làm tròn đến đồng, và tổng cộng bằng tiền hàng cộng VAT. Đối chiếu công thức trong bản mẫu thực tế trước khi dùng.

## Trình bảng báo giá trước khi tạo file

1. Nêu người nhận, nhóm khách, loại giá và kho/địa điểm áp dụng nếu đã biết. Ghi rõ đây là báo sơ bộ. Dùng cột phù hợp với bảng chính Excel và cắt bớt cột trống cho báo nhanh. Với bản sơ bộ dự kiến in Excel, hiển thị giá chưa VAT. Với báo nhanh lẻ có thể gọn theo số tiền đã gồm VAT, ghi rõ cơ sở.
2. Trình bảng. Trong mô tả ghi mã chính xác, tên, phiên bản và Size/SL khi có nhiều Size. Nếu đã tra ảnh, có thể dẫn hoặc hiển thị ảnh đúng biến thể khi nó giúp chốt hàng. Khi còn thiếu, ghi “Chờ xác nhận” hoặc “Chờ giá”. Ghi chú dành cho khách chỉ gồm thông tin có thể nói với khách, như thời gian giao riêng đã chốt.

   | STT | Mô tả hàng hóa, mã, Size | Hình ảnh | SL | ĐVT | Đơn giá chưa VAT | Thành tiền chưa VAT | Ghi chú giao hàng |
   | ---: | --- | --- | ---: | --- | ---: | ---: | --- |

3. Dưới bảng ghi **tiền hàng chưa VAT**, **VAT theo mức áp dụng**, **tổng đã gồm VAT**, phí giao đã xác nhận nếu có và tổng phải trả nếu đủ dữ liệu. Khi còn dòng thiếu giá hoặc VAT, chỉ gọi phần cộng được là **tạm tính cho các dòng đã xác minh**. Ghi rõ dòng nào chưa vào tổng và phí nào đang chờ. Giữ số lượng yêu cầu và số giao được riêng để người yêu cầu quyết định.
4. Sau bảng, nêu cho nhân sự các dòng thiếu tồn, điều khoản đề xuất, ngày/nguồn giá, mã cần chốt, chi phí chờ xác minh và câu hỏi còn thiếu. Với khách lẻ, thêm một đoạn văn ngắn có thể dán vào Zalo dựa trên các dữ liệu đã xác nhận. Nếu phí giao chưa chốt nhưng đã đủ giá hàng và VAT, có thể báo tiền hàng gồm VAT và nói phí giao sẽ xác nhận. Chỉ xác nhận tổng phải trả khi đã đủ cả phần phí liên quan.
5. Dừng ở bước sơ bộ. Khi đang xử lý yêu cầu lập file, chờ người dùng duyệt và cho lệnh tạo Excel/PDF. Nếu đã trình đầy đủ một phương án và người dùng chọn đúng phương án đó rồi yêu cầu lập file, tiếp tục theo phương án đã chọn. Nếu người dùng chỉ muốn trả giá hoặc nhắn Zalo, bảng hoặc đoạn văn là kết quả hoàn chỉnh của yêu cầu đó.

Quy trình và mẫu hiện hành do LASA duy trì trong Không gian chung. [Quy trình lập báo giá Kinh doanh LASA](https://chatgpt.com/space/page_9a3be47630a8819191ff1369b52c6b1f)
