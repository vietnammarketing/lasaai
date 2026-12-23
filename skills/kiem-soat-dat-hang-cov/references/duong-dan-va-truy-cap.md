# Đường dẫn và kiểm tra quyền trên máy kế toán

## Mở trên trình duyệt

| Hệ thống | Đường dẫn | Dấu hiệu đã vào đúng nơi |
| --- | --- | --- |
| AMIS Quy trình | [Tất cả lượt chạy](https://amisapp.misa.vn/process/execute/1) | Công ty LASA, có mục Tất cả lượt chạy và bộ lọc Quy trình. |
| AMIS Quy trình | [Thiết kế quy trình ĐẶT HÀNG COV](https://amisapp.misa.vn/process/definition/detail/09ab337e-65ae-46af-b202-96b28819f3d4) | Tiêu đề ĐẶT HÀNG COV. Dùng để đối chiếu nếu có tên cũ hoặc trùng tên. Nếu tài khoản chỉ có quyền xem lượt chạy, dùng danh sách lượt chạy để làm việc. |
| MISA Kế toán | [Đơn mua hàng](https://actapp.misa.vn/app/PU/PUOrder/PUOrderList) | Công ty LASA, phân hệ Mua hàng → Đơn mua hàng, cơ sở dữ liệu **2024 - lasa (CT)**. |
| Zalo | [Zalo Web](https://chat.zalo.me/) | Tài khoản công việc của người thao tác mở được lịch sử của nhóm **ĐƠN HÀNG MUA AI** và **LASA - COV (KINH DOANH)**. Tìm nhóm theo đúng tên. |

## Mở trong File Explorer

- **Thư mục báo giá chính, luôn tra lại tại thời điểm xử lý**

  ```text
  Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC
  ```

- **Cùng thư mục qua đường dẫn mạng, dùng khi máy không gắn ổ Z:**

  ```text
  \\lasaserver\DATA\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\02. Dữ liệu chung BP Kinh doanh\2026.1124 TỔNG HỢP BÁO GIÁ NCC
  ```

  Tệp đã thấy khi kiểm tra là **2026.06 - COV - BÁO GIÁ DÂY AN TOÀN VÀ NÓN COV.pdf**. Khi có nhiều bản, đối chiếu ngày hiệu lực hoặc ghi chú của người phụ trách. Bản cục bộ từng dùng là `D:\00. BANG GIA NCC\22.05.2026 - COV.pdf`. Chỉ dùng bản cục bộ khi xác minh được bản đó vẫn áp dụng cho yêu cầu.

- **Nơi lưu PDF đơn mua** là **Desktop** của tài khoản Windows đang thao tác. Mở **Desktop** ở thanh bên File Explorer để gặp đúng thư mục, kể cả khi Desktop chuyển sang OneDrive. Chrome có thể tải PDF vào **Downloads** trước. Sau khi mở và kiểm tra, đổi tên rồi lưu sang Desktop. Không dùng đường dẫn gắn với tài khoản của người soạn kỹ năng.
- **Nơi nhận ZIP kỹ năng**

  ```text
  Z:\00. DU LIEU CHUNG\00. DATA AI, TRIỂN KHAI AI CHO TOÀN CÔNG TY\01. Dữ liệu đầu vào chung công ty\0. Các kỹ năng AI\2. BP Kế toán\Kiem-soat-dat-hang-COV.zip
  ```

  Khi máy không gắn ổ Z:, thay `Z:\` bằng `\\lasaserver\DATA\` và giữ phần đường dẫn còn lại.

## Lần đầu trên máy khác

1. Mở ZIP từ máy chủ và giải nén thư mục `kiem-soat-dat-hang-cov` vào thư mục kỹ năng mà Codex của nhân sự đang dùng, ví dụ `%USERPROFILE%\.codex\skills` nếu dùng cấu hình mặc định. Thư mục kỹ năng cần chứa trực tiếp `SKILL.md` và thư mục `references`. Tải lại Codex nếu danh sách kỹ năng chưa cập nhật. Có thể gọi bằng `$kiem-soat-dat-hang-cov`. Nhân sự thao tác thủ công có thể mở các tệp Markdown trong ZIP đã giải nén.
2. Dùng tài khoản được cấp trên máy đó. Mở thư mục báo giá bằng File Explorer, mở thử PDF COV và kiểm tra đọc được tiêu đề cột giá. Nếu ổ Z: không hiện trong công cụ dòng lệnh, thử File Explorer bằng đường dẫn UNC. Nếu cả hai cách báo lỗi, nhờ phụ trách hệ thống kiểm tra kết nối mạng nội bộ và quyền thư mục.
3. Mở AMIS, thử áp dụng bộ lọc **ĐẶT HÀNG COV**. Mở MISA, kiểm tra đúng cơ sở dữ liệu, rồi tìm thử một số đơn đã lưu. Mở Zalo, kiểm tra quyền xem lịch sử hai nhóm. Thử nghiệm truy cập bằng thao tác đọc, nhất là trước khi lập hoặc gửi đơn thật. Dùng một tệp kiểm tra cục bộ nếu cần xác nhận Desktop ghi được.
4. Báo quyền nào còn thiếu theo từng nơi. Truy cập thành công trên máy người soạn chỉ xác nhận đường dẫn hoạt động ở phiên đó. Quyền xem, cất đơn, xuất PDF và gửi Zalo phụ thuộc tài khoản người thao tác.
