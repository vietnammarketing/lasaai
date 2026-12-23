# File mẫu, cột và nơi lưu báo giá LASA

Đọc tài liệu này khi người dùng đã duyệt bảng sơ bộ và yêu cầu lập file. Dùng biểu mẫu chính thức hiện hành và đích lưu xác nhận từ bước kiểm tra máy.

## File mẫu và bản sao

- Gốc mẫu là `\\lasaserver\00. du lieu chung\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh`. Mẫu đang dùng `03.12.2026-BAO GIA SO 12014- LASA.AI - MAU CHUNG.xlsx`. Hướng dẫn trường và công thức ở `HUONG DAN BAO GIA LASA.xlsx` cùng thư mục. Khi LASA cung cấp mẫu chính thức thay thế, kiểm tra lại vị trí cột và dùng đúng mẫu đó.
- Dùng **Save As một lần** từ mẫu chung hoặc tạo một bản sao tương đương bằng công cụ Excel bảo toàn biểu mẫu. Chỉ thao tác trên bản sao. Bản Excel dùng để hạch toán và lưu nội bộ, giữ một sheet **Mẫu báo giá**, bảng phụ hiển thị trong Excel và nằm ngoài vùng in. Khi cần bản gửi khách, xuất PDF chỉ từ vùng in được duyệt. Nếu được yêu cầu gửi Excel, dùng bản riêng dành cho khách đã loại dữ liệu nội bộ theo quy trình LASA.
- Giữ nguyên heading, logo, phần điều khoản, chữ ký/dấu, bố cục chính và lời văn mẫu. Điền số/ ngày, người nhận, liên hệ, mã số thuế và thông tin nhân sự theo nguồn đã xác nhận. Trường chưa rõ để trống. Các ô khách và nhân sự ví dụ phải được thay hoặc xóa giá trị ví dụ trong bản sao.
- A là STT. B–D mô tả hàng và ghi **Size** thống nhất. Với cùng mã/mẫu, giá và điều kiện, có thể gộp Size, ví dụ `Size 40/2;Size 41/2;Size 42/1`. Khi giá hoặc điều kiện giao từng biến thể khác nhau, tách dòng thích hợp. E là ảnh đúng mã và màu, vừa ô và giữ tỷ lệ. F/G là SL và ĐVT. Cột J dùng cho thời gian giao riêng đã chốt. Dữ liệu nội bộ như tồn kho, nguồn giá, NCC và cảnh báo để từ K trở đi.
- H và I là đơn giá và thành tiền chưa VAT. Giữ công thức ROUND ở H và thành tiền theo SL ở I. Giữ ba dòng TỔNG, VAT và TỔNG CỘNG, căn sát phải các ô tiền cột I, in đậm ba dòng tổng. Giữ chữ và định dạng theo mẫu, Times New Roman cho phần nội dung. Các hàng điều khoản/footer có chiều cao 20 như mẫu. Khi thêm/bớt dòng, điều chỉnh phạm vi cộng, VAT, ảnh, và vùng in đến hết chữ ký/dấu. Dọn sạch mẫu thử cả bảng chính và bảng phụ. Tránh thêm hàng chữ “Bản nháp” vào vùng khách nhìn.

## Hạch toán theo từng dòng

Điền cả hàng LASA và hàng mua ngoài. Ghi giá nguồn, ngày và điều kiện trong bảng phụ.

| Cột hiện hành | Dữ liệu hoặc phép tính |
| --- | --- |
| K | Mã hàng, Size hoặc quy cách. |
| L và M | L giữ giá mua gồm VAT. M là giá nhập chưa VAT. Với hàng LASA dùng giá thương mại đúng mã để hạch toán nếu đó là cơ sở LASA đã xác nhận. Với NCC dùng giá mua đã xác minh. |
| N và O | N là hệ số. O là giá bán trước VAT. Chọn nhánh giá theo hướng dẫn bên dưới. |
| P | Tiền mua = M × SL. Giữ tổng tiền mua, lợi nhuận đơn và tỷ lệ chung dạng 1,xx như mẫu. |
| Q và R | Nguồn giá, tên NCC, ngày/hiệu lực, điều kiện, đối chiếu và ghi chú nội bộ. |
| S | Thuế suất dùng cho giá bán và dòng tổng VAT. |
| T và U | Chênh lệch trên cùng cơ sở trước VAT và cảnh báo. |
| V, W, X, Y, Z | Trạng thái, nguồn ảnh, giá gốc NCC chưa VAT, lưu ý kho, giá bán lẻ CRM gồm VAT. |

- **Giá mua chưa VAT.** Dùng nguồn ghi rõ chưa VAT hoặc quy đổi L với thuế suất mua đã được xác minh. Mẫu hiện tại có thể lấy M từ X đối với giá mua trước VAT của NCC. Nếu thuế suất mua và bán khác nhau, quy đổi giá mua bằng thuế suất mua trước, đưa giá mua chưa VAT có đối chiếu vào nhánh giá mua của bản sao, giữ S theo thuế suất bán. Ghi cơ sở quy đổi ở Q/R.
- **Giá bán lẻ CRM.** Nhập Z theo giá đúng mã đã gồm VAT và dùng S để O quy đổi về trước VAT. Với mã cần xây dựng giá bán lẻ, bỏ giá ví dụ ở Z, giữ nhánh N theo bậc của M rồi O = M × N.
- **Giá thương mại hoặc giá riêng đã duyệt.** Trên bản sao, để trống Z và điền giá bán trước VAT đã duyệt vào O. Ghi rõ nguồn và điều kiện ở Q/R. Nếu cần hiện hệ số thực tế thì dùng O / M khi có đủ hai giá. Giữ công thức ROUND ở H. Rà cảnh báo thương mại dưới 6% trên (H − M) / M. Mẫu bán lẻ đang dùng mức 12% trong U, nên điều chỉnh ngưỡng cảnh báo đúng loại giá trên bản sao nếu dùng cột này cho dòng thương mại. Giữ xử lý dòng thiếu giá mua hoặc giá bán và công thức các dòng khác. Với giá bán lẻ, ngưỡng cảnh báo là 12%.
- **Đơn giá, VAT và tổng.** Sau khi tính lại, so tiền trước VAT, VAT từng dòng, tổng cộng và các giả định với bảng sơ bộ đã duyệt. Giá hoặc thuế còn thiếu nên ghi là đang chờ ở bảng phụ và làm rõ với người yêu cầu. Với số chưa chốt, tránh in 0 như thể đó là giá chính thức. Chỉ xuất chính thức khi đủ căn cứ cho các dòng sẽ báo.

## Điều khoản thương mại

- Thanh toán và giao hàng chọn đúng biến trong danh sách K–L của mẫu hiện hành. Nếu Kinh doanh chưa chỉ định khác và thời gian giao đáp ứng, dùng **3.1** từ L29 và **5.1** từ L40 của mẫu hiện tại. 3.1 là tạm ứng 50%, thanh toán 50% còn lại trong 10 ngày sau khi nhận đủ hàng và hóa đơn. 5.1 là giao 5–7 ngày từ ngày đặt hàng. Nếu có lịch khác đã chốt cho một mặt hàng, nêu ở J. Nếu điều khoản chung không phù hợp, hỏi để chốt biến. Ưu tiên điều khoản đã duyệt đúng khách hoặc đơn, kể cả khi dùng mẫu cho khách thương mại.

## Lưu file, cấp số và kiểm tra

- Lưu mọi file báo giá phát sinh, gồm Excel, PDF và bản nháp, vào `10. DU LIEU CHUNG LASA\09. BÁO GIÁ` trên share dữ liệu chung LASA. Ví dụ đường dẫn trên máy dùng ổ Z là `Z:\10. DU LIEU CHUNG LASA\09. BÁO GIÁ`. Chọn ổ mà bước kiểm tra xác nhận đang gắn đúng share, ví dụ W:, hoặc UNC `\\lasaserver\00. du lieu chung\10. DU LIEU CHUNG LASA\09. BÁO GIÁ`. Chọn đúng thư mục năm rồi đến `TMM.YYYY` theo **ngày lập báo giá**. Nhánh đang dùng của tháng 12/2026 là `01. BÁO GIÁ NĂM 2026\T12.2026`.
- Ưu tiên thư mục năm/tháng đã có, giữ nguyên tên trên server. Khi lập báo giá cho kỳ chưa có thư mục, tạo nhánh đúng năm/tháng dưới gốc mới nếu được cấp quyền và xác định được quy ước. Tên năm mới có dạng `NN. BAO GIA NAM YYYY` theo tiền tố số thứ tự năm của thư mục, tên tháng có dạng `TMM.YYYY`. Nếu có nhiều nhánh trùng năm hoặc quy ước tiền tố chưa rõ, xác nhận nhánh với Kinh doanh. Dùng tiếng Việt không dấu cho tên thư mục mới.
- Khi đã được duyệt làm file và trước lúc điền ô **Báo giá số**, chạy [script kiểm tra server](../scripts/kiem-tra-server-bao-gia.ps1) với `-NgayLap` đúng ngày báo giá. Lấy **số lớn nhất của tháng** trong tên Excel/PDF hiện có, tính cả nháp, tên có dấu và không dấu, đồng thời tính các phiên bản Excel/PDF của một báo giá là một số. Mã số gồm hai chữ số tháng và ba chữ số thứ tự. Tháng mới chưa có số bắt đầu từ `001`, ví dụ tháng 01 là `01001`. Nếu có file nhưng chưa nhận diện được số hoặc đã tới `999`, nhờ Kinh doanh đối chiếu. Số của file mẫu chỉ là ví dụ.
- Kiểm tra lại số ngay trước khi lưu bản mới. Nếu số đã được dùng trong lúc làm, lấy số kế tiếp theo lần tra mới, cập nhật đồng bộ số trong Excel, tên Excel và tên PDF. Khi lưu xong, đối chiếu tên và số trong thư mục để phát hiện trùng trước khi bàn giao. Với bản chỉnh sửa hoặc phát hành lại của cùng báo giá, giữ số đã cấp theo hồ sơ đó.
- Tên file chính thức `DD.MM.YYYY-BAO GIA SO MMSSS- LASA.TEN KHACH HANG.xlsx`. Bản nháp thêm ` NHAP` trước đuôi file, cùng thư mục năm/tháng. PDF dùng cùng tên gốc và đuôi `.pdf`. Tên mới viết tiếng Việt không dấu. Khi phát hành cùng báo giá, giữ số đã cấp và cập nhật hậu tố theo trạng thái. Kiểm tra đúng tệp đích để bảo toàn báo giá khác.
- Mở lại file đã lưu. Kiểm tra số, ngày, người nhận/người báo giá, mã, Size, SL, giá, VAT, tổng, điều khoản, ảnh, chữ ký/dấu và vùng in. Nếu đã yêu cầu PDF, xuất từ vùng **A–J** đến hết chữ ký/dấu, chỉ hiện nội dung dành cho khách, rồi mở lại kiểm tra nội dung và số trang. Kiểm tra các tệp đã tạo được lưu đúng thư mục; báo rõ đường dẫn và các phần còn chờ nếu là bản nháp.
- Nếu máy thiếu quyền ghi vào thư mục báo giá hoặc thiếu công cụ sửa/đọc mẫu, nêu đúng đích và lỗi gặp. Chỉ xác nhận lưu thành công khi đã kiểm tra tệp tại đúng đích.
