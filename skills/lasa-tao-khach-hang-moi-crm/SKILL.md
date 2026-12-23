---
name: lasa-tao-khach-hang-moi-crm
description: Kiểm tra trùng và tạo hồ sơ khách hàng mới của LASA trong Mẫu tiêu chuẩn của AMIS CRM. Dùng khi nhân viên yêu cầu tạo khách hàng hoặc tra hồ sơ trước khi tạo.
---

# Tạo khách hàng mới trên AMIS CRM của LASA

## Tra hồ sơ trước khi tạo

1. Mở [Danh sách khách hàng AMIS CRM](https://amisapp.misa.vn/crm/account/list), chọn **Tất cả khách hàng** và nhập mã số thuế vào **Tìm kiếm thông minh**. Chọn gợi ý tìm kiếm nếu cần để áp dụng. Nếu thiếu mã số thuế hoặc tìm không thấy, tra thêm theo tên. Đối chiếu mã số thuế, tên pháp nhân hoặc chi nhánh và địa chỉ khi có hồ sơ gần giống.
2. Nếu khớp hồ sơ, dừng bước tạo và trả lại mã khách hàng cùng đường dẫn. Nếu dữ liệu mâu thuẫn hoặc có nhiều kết quả phù hợp, xác nhận đúng pháp nhân hay chi nhánh. Với yêu cầu chỉ tra cứu hoặc làm thử, trả kết quả kiểm tra hoặc dữ liệu dự kiến. Chỉ lưu bản ghi mới khi có yêu cầu thực sự tạo khách hàng.
3. Nếu chưa có hồ sơ phù hợp và người dùng yêu cầu tạo, chọn **Thêm** và kiểm tra **Mẫu tiêu chuẩn**.

## Điền biểu mẫu

- **Thông tin chung**. Nhập tên, mã số thuế nếu có, số điện thoại và email khách hàng. Chọn **Nguồn gốc** và **Loại khách hàng** theo dữ liệu xác nhận. Dùng mã CRM tự sinh trừ khi có mã riêng được chỉ định.
- **Liên hệ**. Điền tên, số điện thoại và email của người phụ trách giao dịch khi có. Giữ đúng vai trò khi dữ liệu có cả người đại diện, đầu mối liên hệ và người nhận hàng.
- **Hóa đơn**. Nhập địa chỉ xuất hóa đơn và **Email nhận hóa đơn** theo dữ liệu đã xác nhận. Dùng chung email khách hàng khi đã rõ đây cũng là địa chỉ nhận hóa đơn.
- **Giao hàng**. Điền **Người nhận hàng** và **Địa chỉ (Giao hàng)**. Dùng **Sao chép địa chỉ hóa đơn** khi đã xác nhận cùng địa chỉ và kiểm tra kết quả.
- **Bổ sung**. Nhập tài khoản ngân hàng nếu có. Kiểm tra **Loại điều khoản TT** theo giá trị biểu mẫu và thông tin đã chốt. Nếu có điều khoản riêng chưa rõ, xác nhận với người phụ trách.

Dựa vào dấu bắt buộc và trạng thái thực tế của biểu mẫu. Gom các điểm làm cản trở việc lưu hoặc có thể nhập sai vào một lượt hỏi, chẳng hạn nguồn gốc, loại khách, email nhận hóa đơn hoặc địa chỉ giao hàng. Nếu chưa rõ cách dùng một số điện thoại, email hay địa chỉ, chỉ hỏi về các trường còn liên quan đến hồ sơ.

## Lưu và báo kết quả

1. Đối chiếu tên, mã số thuế, thông tin liên hệ, email hóa đơn và thông tin giao hàng với dữ liệu đầu vào, rồi chọn **Lưu**.
2. Nếu CRM báo trùng, mở kết quả được báo để đối chiếu. Nếu lần lưu bị gián đoạn hoặc chưa rõ kết quả, tra CRM theo mã số thuế hoặc tên để xác định trạng thái trước khi thử lưu lại.
3. Mở hồ sơ đã lưu để xác minh tên, mã số thuế nếu có, mã khách hàng và đường dẫn. Trả kết quả theo trạng thái thực tế **đã tạo**, **đã có hồ sơ** hoặc **chưa lưu** kèm lý do và dữ liệu còn thiếu nếu có. Khi thiếu quyền truy cập, dùng thông tin đã có để xác định phần còn thiếu và báo rõ việc chưa thực hiện được trên CRM.
