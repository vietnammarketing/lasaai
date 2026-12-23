---
name: cham-cong-misa
description: Tổng hợp chấm công tháng của LASA từ MISA AMIS vào tab mới trong file Excel gốc trên Google Drive, theo tab MẪU hiện hành. Dùng khi người dùng yêu cầu xuất bảng công hoặc đối chiếu ngày nghỉ, đi đúng giờ, đi muộn và về sớm.
---

# Tổng hợp chấm công LASA

Chỉ xuất khi người dùng yêu cầu. Dùng tháng và năm trong yêu cầu, theo giờ Việt Nam. Lịch xuất tự động đã dừng.

## Đọc mẫu và chọn kỳ

1. Mở [Bảng tổng hợp chấm công.xlsx](https://docs.google.com/spreadsheets/d/1jKC2kKjfGGcjduelAk0PCGRwf9DXCa5i/edit) trong thư mục CHẤM CÔNG. Đọc lại tab **MẪU** ngay trước mỗi lần xuất, gồm tiêu đề gộp, tiêu đề con, mã nhân viên, công thức và dòng tổng. Xác định các cột theo tên hiện tại vì mẫu có thể thay đổi.
2. Vào [MISA AMIS](https://amisapp.misa.vn/home/) → **Chấm công → Chấm công → Bảng chấm công chi tiết**. Chọn đúng công ty và kỳ từ đầu đến cuối tháng. Kiểm tra những bảng khác cùng kỳ nếu công ty chia theo đơn vị. Ghi nhận trạng thái khóa và phạm vi nhân viên.
3. Mở **Bảng chấm công tổng hợp → Bảng chính** cùng kỳ và báo cáo cần dùng. Kiểm tra ngày đầu, ngày cuối, bộ lọc đơn vị và loại báo cáo sau khi áp dụng. Ở các bảng cuộn hoặc phân trang, thu đủ dòng theo tổng số MISA hiển thị. Kiểm tra cả những dòng chỉ xuất hiện sau khi cuộn.

## Tính chỉ tiêu theo mã nhân viên

| Chỉ tiêu | Cách tổng hợp và đối chiếu |
|---|---|
| Các loại nghỉ | Lấy số ngày công quy đổi theo từng loại trên Bảng chính. Đối chiếu bảng chi tiết và báo cáo **Danh sách nhân viên nghỉ, làm thêm, đi công tác theo đơn** với loại đơn Nghỉ, trạng thái Đã duyệt và ngày nghỉ thuộc kỳ. Phân bổ các đơn giao tháng theo phần nghỉ thực tế trong kỳ. Giữ phần ngày lẻ và độ chính xác của MISA. |
| Tổng ngày nghỉ | Cộng một lần các loại phát sinh, gồm nghỉ không lương, nghỉ trừ phép, kết hôn, tang và các loại khác. Đối chiếu theo mã, ngày, ca và phần ngày. Đơn duyệt dùng để kiểm tra số công đã ghi nhận. Với cột có thể là tổng cha như “Nghỉ phép”, kiểm tra quan hệ với các cột con trước khi cộng. Nếu có loại nghỉ ngoài các cột con của mẫu, bổ sung cột có tên tương ứng trong tab kết quả và đưa vào công thức tổng. |
| Ngày nghỉ lễ | Theo cách đã dùng cho LASA, đếm ngày có ký hiệu lễ trên bảng chi tiết mà nhân viên không có lượt đi làm ngày đó. Giữ riêng nếu mẫu có cột nghỉ lễ riêng. Xác định ngày lễ từ dữ liệu của kỳ đang xuất. |
| Ngày đi đúng giờ | Tạo tập ngày đi làm duy nhất theo mã nhân viên và ngày. Loại các ngày có ít nhất một lượt đi muộn hoặc về sớm. Một ngày có cả hai vi phạm chỉ bị trừ một lần. |
| Lần và phút đi muộn, về sớm | Dùng báo cáo **Tổng hợp tình hình đi muộn, về sớm của nhân viên**. Chọn “Xem theo nhân viên”, lấy riêng hai chế độ “Đi muộn” và “Về sớm”. Đối chiếu tổng phút với bảng chi tiết. Đơn vị của từng chỉ tiêu là lần hoặc phút. |

Khi bảng tổng hợp thiếu một mã, tra bảng chi tiết và đơn đã duyệt để bổ sung các chỉ tiêu có bằng chứng. Khi hai nguồn khác nhau, kiểm tra ngày cập nhật, phần ngày và ca. Nếu còn chênh lệch, ghi rõ chỉ tiêu và mã cần đối chiếu. Không tự cập nhật hoặc khóa kỳ công trên MISA.

## Xuất và kiểm tra

- Ghép bằng mã nhân viên, giữ thứ tự mẫu. Thêm nhân viên có trong nguồn nhưng còn thiếu trong mẫu. Với mã thiếu dữ liệu, để trống các chỉ tiêu chưa xác minh và ghi chú. Chỉ dùng số 0 khi nguồn đủ để kết luận không phát sinh.
- Nhân bản tab MẪU trong chính file gốc, đặt tên có tháng và năm. Nếu người dùng yêu cầu xuất lại thành tab mới, đặt tên phân biệt với bản trước. Khi tiếp tục một lần ghi bị gián đoạn, tìm tab đã tạo và kiểm tra phần đã ghi trước khi tiếp tục.
- Giữ định dạng, công thức và kiểu số của mẫu. Ghi ngày công lẻ dưới dạng số theo thiết lập vùng của file. Tạo công thức tổng các loại nghỉ và kiểm tra công thức bao phủ cả loại mới phát sinh. Chỉ đưa vào file các thông tin cần cho bảng tổng hợp.
- Đọc lại vùng kết quả, kiểm tra từng mã, từng cột, dòng tổng và các ô trống có ghi chú. Xác nhận Drive đã lưu rồi trả liên kết trực tiếp tới tab mới. Nêu chênh lệch còn lại và cách tính cần thiết để người dùng đọc đúng số liệu.
