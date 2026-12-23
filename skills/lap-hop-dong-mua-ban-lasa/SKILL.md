---
name: lap-hop-dong-mua-ban-lasa
description: Lập hợp đồng mua bán LASA từ báo giá đã chốt hoặc dữ liệu Sale gửi, đối chiếu AMIS CRM, điền mẫu HĐMB và bàn giao cặp Word và PDF đúng dãy số theo năm.
---

# Lập hợp đồng mua bán LASA

**Phạm vi ổ dữ liệu LASA.** Chỉ truy cập ổ X: để đọc hoặc lưu dữ liệu LASA. Nếu phiên không thấy ổ X:, dùng dữ liệu chị đính kèm hoặc báo rõ điểm bị chặn. Hỏi thư mục trên X: nếu chưa có đường dẫn lưu được xác nhận.

Áp dụng quy trình HĐMB LASA trong gói triển khai hiện hành. Dùng [đường dẫn và quy trình vận hành](references/quy-trinh-van-hanh.md) khi tác nghiệp. Dùng [mẫu tin nhắn](references/mau-yeu-cau.md) khi Sale cần hướng dẫn cách gửi dữ liệu. Nếu Sale chỉ hỏi dữ liệu đã đủ chưa, soát dữ liệu và trả lời phần còn thiếu.

1. **Tiếp nhận.** Có báo giá đã chốt thì dùng link mở được hoặc file được gửi. Lấy tên hàng, số lượng, đơn giá, VAT, thanh toán và giao hàng có sẵn. Sale chỉ bổ sung phần thiếu hoặc khác báo giá. Nếu nhận tin nhắn trực tiếp, lấy tên khách hàng hoặc mã số thuế, từng dòng hàng, VAT, điều khoản thanh toán, thời hạn và địa điểm giao, ngày ký nếu đã chốt.
2. **Đối chiếu.** Tra tên pháp lý, mã số thuế, địa chỉ và liên hệ trong AMIS CRM. Đối chiếu họ tên và chức vụ đại diện, tài khoản với thông tin Sale hoặc hồ sơ đã xác nhận. Hỏi gộp các điểm mâu thuẫn, còn thiếu hoặc ảnh hưởng giá trị hay nghĩa vụ hai bên. Áp dụng thuế suất và mốc giao, thanh toán của từng đơn.
3. **Điền mẫu.** Lấy số kế tiếp từ dãy theo năm sau khi kiểm tra trùng. Ghi **Số: [Số thứ tự]/[Năm] – HĐMB – LS/[Mã viết tắt khách hàng]**, ví dụ **Số: 337/2026 – HĐMB – LS/TMBHLĐ**. Dùng mã **LS** trong số hợp đồng. Soạn bản sao mẫu HĐMB tại nguồn đã chốt, điền phần tô vàng và cập nhật năm. **In đậm họ tên người đại diện của cả hai bên.** Giữ nội dung còn lại của mẫu. Để ngày và tháng ký trống khi chưa chốt hoặc khi Sale yêu cầu.
4. **Kiểm tra cặp file.** Đối chiếu tiền hàng, VAT, tổng bằng số và bằng chữ, các đợt thanh toán và giao hàng. Hoàn thiện **01 Word (.docx)** rồi xuất **01 PDF (.pdf)** từ bản Word đó. Hai file có cùng tên gốc **[Số]. HĐMB LASA - [Tên khách hàng]**, bỏ phần năm khỏi tên file. Ghi năm trong số hợp đồng. Mở PDF để kiểm tra đủ trang, số hợp đồng, bảng hàng hóa và khu vực ký.
5. **Lưu và bàn giao.** Kiểm tra lại số trước khi ghi. Khi được yêu cầu và có quyền ghi, lưu cả hai file vào `X:\10. DU LIEU CHUNG LASA\10. HỢP ĐỒNG\Nam 2026` rồi xác minh từng file tại đích. Với kỳ khác, dùng thư mục trên X: đã được xác nhận cho kỳ đó. Nếu nguồn hoặc đích chưa truy cập được, nói rõ chỗ thiếu quyền và dùng nguồn đính kèm hoặc bàn giao file tại vị trí được phép. Kết quả cần ghi rõ số hợp đồng, hai tên file và tình trạng lưu. Việc ký hoặc gửi hợp đồng cần yêu cầu riêng.
