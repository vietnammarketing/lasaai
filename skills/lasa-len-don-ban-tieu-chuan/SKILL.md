---
name: lasa-len-don-ban-tieu-chuan
description: Lên đơn bán mẫu tiêu chuẩn LASA trên AMIS CRM, lưu phiếu không giá và lập yêu cầu đặt bổ sung hàng thiếu trên AMIS Quy trình. Hỗ trợ kho HCM, HN và KA, gửi phiếu qua Zalo khi được yêu cầu.
---

# Lên đơn bán mẫu tiêu chuẩn LASA

Dùng **Mẫu tiêu chuẩn** trên AMIS CRM, còn gọi là mẫu cơ bản. Đơn theo mẫu VTP và Ahamove dùng quy trình riêng. Nhân viên có thể làm theo các bước dưới đây hoặc gửi file này kèm yêu cầu cho AI có quyền thao tác trên CRM. Cần quyền truy cập Zalo hoặc kênh gửi tương ứng khi thực hiện bước gửi file.

## 1. Nhận yêu cầu lên đơn

Nhân viên cung cấp ba thông tin bắt buộc:

| Thông tin | Cần cung cấp |
|---|---|
| Khách hàng | Tên hoặc mã khách hàng trên CRM |
| Kho xuất | HCM, HN hoặc KA |
| Hàng hóa | Mã hoặc tên từng mặt hàng, size hoặc quy cách nếu có, và số lượng từng dòng |

Gửi thêm thông tin riêng nếu đã chốt, chẳng hạn đơn giá, hạn giao, phương thức giao, người nhận, số điện thoại hoặc địa chỉ giao hàng. Nếu CRM có nhiều hồ sơ hoặc mã hàng phù hợp, xác nhận đúng bản ghi. Sau khi dùng thông tin CRM tự điền và áp dụng quy tắc giao hàng, chỉ hỏi thêm các trường bắt buộc còn thiếu hoặc thông tin cần đối chiếu.

**Ví dụ yêu cầu** — Lên đơn Mẫu tiêu chuẩn cho Ga Ran, kho HCM, giày X0600 size 39 × 5 đôi, size 40 × 5 đôi, size 41 × 10 đôi, size 42 × 10 đôi.

## 2. Nhập đơn trong AMIS CRM

1. Mở [Danh sách đơn hàng AMIS CRM](https://amisapp.misa.vn/crm/sale-order/list), chọn **Thêm**, kiểm tra **Mẫu tiêu chuẩn**, rồi chọn đúng khách hàng.
2. Điền **Xuất kho** và **Đơn vị** theo bảng. Chọn đúng **Kho** tương ứng trên từng dòng hàng của đơn.

   | Xuất kho | Đơn vị | Kho trên từng dòng hàng |
   |---|---|---|
   | HCM | LASA Hồ Chí Minh | HCM - Kho HCM |
   | HN | LASA Hà Nội | HN - Kho HN |
   | KA | LASA Kỳ Anh | KA - Kho Kỳ Anh |

3. Vào **Thông tin hàng hóa → Chọn hàng hóa**. Chọn đúng mã cho từng size hoặc quy cách, rồi nhập số lượng từng dòng. Bộ lọc kho trong cửa sổ chọn hàng dùng để tra tồn. Kiểm tra cột **Kho** sau khi thêm hàng và điền đúng bộ kho nếu ô còn trống hoặc sai.
4. Dùng **đơn giá theo chính sách giá đã cài trên CRM**. Kiểm tra đơn giá từng dòng và tổng giá trị đơn. Nếu CRM chưa áp được giá hoặc giá khác với mức đã chốt được cung cấp, xác nhận với nhân viên trước khi lưu.
5. Điền **Hạn giao hàng** theo giờ lên đơn tại Việt Nam. Đơn lên buổi sáng có hạn giao vào chiều cùng ngày. Đơn lên buổi chiều có hạn giao vào ngày hôm sau. Nếu CRM chỉ nhận ngày, nhập ngày tương ứng.
6. Chọn **Phương thức giao nhận** theo tổng giá trị đơn hiển thị trên CRM.

   | Tổng giá trị đơn | Phương thức giao nhận |
   |---|---|
   | Từ 4.000.000 đ trở lên | Kho chủ động sắp xếp giao hàng |
   | Dưới 4.000.000 đ | Khách tự sắp xếp lấy hàng |

## 3. Kiểm tra và lưu

Đối chiếu khách hàng, bộ **Xuất kho – Đơn vị – Kho** trên từng dòng, mã hàng, size, số lượng, đơn giá, tổng tiền, hạn giao và phương thức giao nhận. Chọn **Lưu**, mở đơn đã lưu để kiểm tra đúng nội dung, rồi ghi lại số đơn và trạng thái thực tế trên CRM.

Khi tiếp tục một đơn đang làm hoặc kết quả lưu chưa rõ, kiểm tra danh sách CRM và đối chiếu khách hàng, kho, mã hàng và số lượng trước khi tạo hoặc lưu lại để tránh trùng đơn. Nếu chưa xác minh được số đơn, báo rõ tình trạng đang chờ kiểm tra.

## 4. Xuất và đặt tên file đơn

Sau khi tạo đơn thành công trên CRM, mặc định xuất PDF theo mẫu **PGH KO CÓ ĐƠN GIÁ** và lưu vào dữ liệu nội bộ tại `E:\DU LIEU ĐAT HANG\08. PHIẾU XUẤT HÀNG & ĐNTT`. Áp dụng cả khi nhân viên chỉ yêu cầu lên đơn. Làm theo chỉ dẫn riêng nếu nhân viên yêu cầu cách lưu khác.

Xuất file từ đúng đơn đã lưu. Dùng nút **In** trên đơn nếu phù hợp để lấy bản gửi. Mở file và đối chiếu số đơn, khách hàng, mặt hàng và số lượng với CRM.

Khi lưu file hoặc gửi cho kho, dùng mẫu **`YYYY.MMDD - Số đơn hàng - Tên khách hàng`**. Dùng ngày lên đơn trên CRM, viết tháng và ngày liền nhau, mỗi phần hai chữ số. Giữ nguyên số đơn trên CRM, kể cả số 0 đứng đầu, và giữ phần mở rộng của file.

**Ví dụ** — `2026.1214 - 46521 - Garan` cho đơn số 46521 lên ngày 14/12/2026. Với thư mục phiếu xuất hàng trên ổ E, dùng quy cách tại thư mục như ví dụ ở mục 5. Nếu nhân viên yêu cầu lưu thêm bản có giá, thêm hậu tố **- CG** trước phần mở rộng.

## 5. Hỏi trước khi gửi file

Khi nhân viên yêu cầu gửi đơn vào nhóm khách, hoàn tất cả hai lượt gửi trong cùng lần xử lý: gửi bản có giá vào đúng nhóm khách được chỉ định và gửi bản không giá vào đúng nhóm kho. Nếu nhân viên dặn chỉ gửi cho một bên, làm theo chỉ định. Nếu chưa có yêu cầu gửi, báo số đơn và hỏi trước. Nếu nhân viên chỉ yêu cầu lưu file, dừng sau khi lưu và báo vị trí file.

- **Gửi cho khách** — Xác nhận đúng nhóm Zalo hoặc người nhận được chỉ định. Khi được yêu cầu gửi đơn cho khách, mở mẫu **PGH CÓ ĐƠN GIÁ** của đúng đơn, cắt ảnh vừa khung phiếu và đối chiếu số đơn, tên khách, mặt hàng, số lượng, giá, tổng tiền và địa chỉ giao. Có thể dùng ảnh nhân viên đã cắt sẵn nếu khớp đơn. Gửi ảnh phiếu có đơn giá với lời nhắn mặc định **“Trang gửi đơn nhé”**.
- **Gửi cho kho** — Xuất PDF theo mẫu **PGH KO CÓ ĐƠN GIÁ**. Lưu vào thư mục phiếu xuất hàng được chỉ định rồi gửi bản đã kiểm tra vào nhóm Zalo tương ứng với kho và phương thức giao nhận. Với thư mục `E:\DU LIEU ĐAT HANG\08. PHIẾU XUẤT HÀNG & ĐNTT`, dùng quy cách tên tại thư mục, ví dụ `2026.1214 - XHĐ - 2575 - VĨNH MỘC.pdf` cho đơn CRM 0002575. Với kho HN và HCM, chọn đúng người phụ trách kho trong danh sách nhắc tên của Zalo. Nếu chưa xác định được đúng người, hỏi nhân viên trước khi gửi. Dùng lời nhắn mặc định theo bảng. Với KA, dùng lời nhắn được chỉ định nếu có.

  | Kho | Kho sắp xếp giao hàng | Khách tự sắp xếp lấy hàng | Lời nhắn mặc định cho kho |
  |---|---|---|---|
  | HCM | LASA HCM (Xuất kho) | LASA HCM (Hàng lẻ) | Em gửi đơn nhé |
  | HN | LASA HN (Xuất kho) | LASA HÀ NỘI (Hàng lẻ) | Chị gửi đơn nhé |
  | KA | LASA KỲ ANH (XUẤT KHO + LẺ) | LASA KỲ ANH (XUẤT KHO + LẺ) | Theo chỉ định nếu có |

Nếu nhân viên chỉ định lời nhắn khác cho đơn cụ thể, dùng nguyên văn lời nhắn đó. Mọi đơn của kho KA dùng nhóm duy nhất trong bảng. Với HCM hoặc HN, nếu phương thức giao nhận nằm ngoài hai trường hợp trên, hỏi nhân viên chọn nhóm. Sau khi gửi, kiểm tra ảnh hoặc file và lời nhắn đã xuất hiện trong đúng cuộc trò chuyện. Khi đã hoàn tất, báo ngắn gọn đã xong, kèm số đơn và nơi nhận nếu cần. Không đính kèm lại ảnh hoặc file vào cuộc trò chuyện với nhân viên, trừ khi nhân viên yêu cầu.

## 6. Đặt bổ sung hàng thiếu

Khi nhân viên yêu cầu lên yêu cầu đặt hàng cho phần thiếu của đơn bán, mở **AMIS Quy trình → Chạy quy trình** và chọn theo nhóm hàng.

| Nhóm hàng | Nhà cung cấp và quy trình |
|---|---|
| Giày Hans | Hans · **ĐẶT HÀNG HANS** |
| Giày Sami | Uy Thái · **THEO DÕI ĐẶT HÀNG & TT UY THÁI** |
| Mũ và dây an toàn COV | COV · **ĐẶT HÀNG COV** |

Với mặt hàng khác, hỏi nhân viên chọn nhà cung cấp. Đối chiếu đơn bán đã lưu, số lượng khả dụng tại kho theo từng size và phần còn thiếu. Tại bước **LÊN YÊU CẦU**, điền **ĐẶT VỀ KHO** và **Số đơn hàng bán** theo đơn cần bổ sung. Trong **Chi tiết hàng hóa**, mỗi mặt hàng ghi một dòng gồm tên sản phẩm, size và/hoặc màu nếu có, rồi số lượng kèm đơn vị tính. Ví dụ `Giày BHLĐ Hans HS60 size 36 (230): 3 đôi`. Chỉ thêm đơn giá khi nhân viên cung cấp đơn giá cho yêu cầu đặt hàng. Điền **Ngày lên yêu cầu** và nhập ngày cần hàng vào **Ngày giao hàng** của quy trình. Ưu tiên ngày nhân viên chỉ định. Nếu lấy ngày theo hạn giao của đơn bán, ghi rõ đây là ngày cần hàng dự kiến. Khi nhân viên yêu cầu làm thử hoặc lưu nháp, chọn **Lưu nháp** và kiểm tra yêu cầu trong danh sách **Nháp**. Nếu nhân viên yêu cầu gửi bản nháp, mở lại đúng yêu cầu và đối chiếu số đơn bán, kho nhận và chi tiết hàng hóa.

Khi nhân viên yêu cầu gửi, chọn **Gửi**. Nếu AMIS mở hộp thoại chuyển bước, kiểm tra bước tiếp theo và người thực hiện hiển thị rồi chọn **Gửi** trong hộp thoại. Sau đó, mở **Tất cả lượt chạy** hoặc chi tiết lượt chạy, xác minh yêu cầu đã được gửi, sao chép **ID lượt chạy** và báo lại ID cho nhân viên.
