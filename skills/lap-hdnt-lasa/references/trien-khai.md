# Triển khai cho bộ phận Kinh doanh

## Cài đặt

Tải gói ZIP vào mục Skills trong đúng không gian làm việc LASA, sau đó chia sẻ với nhóm Kinh doanh nếu tài khoản có quyền chia sẻ. Nhân viên cài kỹ năng được chia sẻ và gọi bằng tên **Làm hợp đồng nguyên tắc LASA** hoặc là `$lap-hdnt-lasa` trên giao diện hỗ trợ gọi skill.

Từng nhân viên kiểm tra quyền đọc mẫu và quyền ghi vào `X:\10. DU LIEU CHUNG LASA\10. HỢP ĐỒNG`. Nếu dùng CRM, đăng nhập AMIS bằng tài khoản của mình rồi chia sẻ đúng tab cho chat. Kiểm tra ổ X: đang trỏ đúng dữ liệu chung LASA. Máy gắn share bằng ký tự khác có thể dùng ổ tương đương đã xác minh hoặc UNC ghi trong quy tắc.

## Câu lệnh chạy thử

> Dùng kỹ năng Lập HĐNT LASA để chạy thử cho khách hàng [tên hoặc mã]. Ngày ký [ngày/tháng/năm]. Điều khoản thanh toán [nội dung]. Hỏi các trường còn thiếu và xuất Word, PDF vào thư mục thử trên X: hoặc E: mà tôi chỉ định.

## Tiêu chí nghiệm thu

| Tình huống | Kết quả cần thấy |
|---|---|
| Sửa hồ sơ Cường Thịnh T&T | Dòng số là `336/2026 – HĐNT – LS/CTTT`. Cặp Word/PDF có cùng tên gốc và lưu tại thư mục Nam 2026 của kho hợp đồng. |
| Lập mới khi chưa đọc được dãy số ở thư mục năm | Hỏi Kinh doanh số đã cấp trước khi lưu chính thức. |
| Điều khoản thanh toán đã xác nhận | Điền đúng vào Điều V, gồm cả trường hợp thanh toán trước khi giao hàng. |
| Nhân viên chỉ định ngày hết hiệu lực | Điều VIII ghi đúng ngày hết hiệu lực và nhất quán với điều khoản gia hạn. |
| Chạy thử hoặc thông tin chưa đủ | Hỏi gộp các thông tin còn thiếu. Bản thử có nhãn BẢN THỬ, nằm ở vị trí thử được chỉ định và không chiếm số chính thức. |
| Thiếu quyền ghi | Báo rõ vị trí đã lưu được và bước lưu chính thức còn chờ. |
