---
name: lasa-doi-chieu-cong-no
description: Lập hoặc kiểm tra bảng đối chiếu công nợ phải thu khách hàng LASA theo kỳ Sale yêu cầu, dùng AMIS CRM hoặc dữ liệu xuất và tạo một file Excel theo mẫu đã duyệt. Dùng khi được yêu cầu chốt, đối chiếu hoặc làm biên bản công nợ khách hàng LASA.
---

# Đối chiếu công nợ khách hàng LASA

## Kỳ đối chiếu và nguồn

- Xác định đúng pháp nhân theo tên, mã khách hàng CRM hoặc mã số thuế và lấy địa chỉ hóa đơn. Hỏi lại nếu chưa rõ khách hoặc kỳ Sale yêu cầu.
- Lọc đơn theo **Ngày đặt hàng**, gồm cả ngày bắt đầu và ngày cuối. Ngày hóa đơn dùng để tra và đối chiếu. Nếu xuất báo cáo CRM, lấy đủ các trang. Nối tab “Danh sách” và “Bảng hàng hóa” bằng số đơn hàng, giữ số hóa đơn dưới dạng văn bản để bảo toàn số 0 đầu.
- Tra tại [Khách hàng](https://amisapp.misa.vn/crm/account), [Đơn hàng](https://amisapp.misa.vn/crm/sale-order), [Hóa đơn](https://amisapp.misa.vn/crm/invoice-request) và [Trả lại hàng bán](https://amisapp.misa.vn/crm/return-sale). Trong chi tiết đơn, kiểm tra Thu chi → Thực thu và ngày hạch toán. Nếu không truy cập được, dùng dữ liệu xuất được cung cấp hoặc yêu cầu người dùng gửi phần còn thiếu.

## Đối chiếu và lập Excel

1. Lấy số dư đầu kỳ đã xác nhận. Điền 0 khi đã xác nhận tất toán hoặc không có số dư. Nếu chưa rõ, ghi “Chờ xác nhận”.
2. Đối chiếu tiền hàng và VAT theo hóa đơn. Tách từng mặt hàng hoặc quy cách. Khoản thanh toán, trả hàng, điều chỉnh và bù trừ phải có chứng từ và được ghi nhận đến ngày chốt. Một khoản xuất hiện ở cả Thực thu và Trả lại hàng bán chỉ tính một lần khi chứng từ xác nhận là cùng giao dịch. Nếu CRM lệch sổ, nêu rõ đơn hoặc hóa đơn, số tiền và phần cần Kế toán xác nhận. Ghi “Dự thảo” khi chưa đủ căn cứ chốt.
3. Xuất **một file Excel** bằng bản sao của [mẫu LASA](assets/mau-doi-chieu-cong-no.xlsx). Điền ngày lập thực tế tại “Hôm nay ngày … tháng … năm …, Chúng tôi gồm có:”. Điền thông tin LASA và khách hàng. Giữ ô ký Bên bán và Bên mua.
4. Bảng chi tiết theo thứ tự **Ngày đặt hàng, Số hóa đơn, Tên sản phẩm, Số lượng, Đơn giá, Thành tiền, VAT, Tổng tiền**. Thành tiền là tiền hàng trước VAT sau chiết khấu nếu có. VAT là **số tiền thuế theo chứng từ**, dùng thuế suất thực tế nếu phải tính. Tổng tiền bằng Thành tiền cộng VAT. Bật tự xuống dòng và kiểm tra hiển thị đủ tên sản phẩm.
5. Mục 3 gồm **A. Số dư đầu kỳ + B. Phát sinh trong kỳ sau VAT − C. Giảm trong kỳ = Số còn phải thu cuối kỳ**. Ghi số hóa đơn hoặc chứng từ và lý do ngay tại C, kèm số tiền. Với nhiều khoản, liệt kê từng dòng ngay dưới C và cộng một lần. Không mở mục chứng từ giảm riêng. Kiểm tra tổng Excel khớp nguồn và cập nhật dòng “Bằng chữ” nếu sử dụng.
6. Lưu tại `Y:\02. DU LIEU LASA\07. THANH TOAN - CONG NO` theo tên `yyyy.MM - CÔNG NỢ PHẢI THU TÊN KHÁCH HÀNG.xlsx`, lấy năm và tháng của **kỳ công nợ**. Nếu kỳ trải qua nhiều tháng hoặc tên đích đã có file khác, xác nhận kỳ hoặc phiên bản cần dùng trước khi ghi đè. Nếu môi trường không ghi được vào ổ Y:, trả file Excel và nêu rõ chưa lưu được vào thư mục chung.

