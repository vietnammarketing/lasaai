# HƯỚNG DẪN NHÂN VIÊN KINH DOANH (SALE) LẬP BÁO GIÁ TRÊN LASA - AI CENTER

> **Mục tiêu:** Giúp Sale tạo file báo giá Excel đúng **mẫu chuẩn LASA** *(có Logo, Dấu đỏ, Chữ ký, công thức cột I, điều khoản 3.1 / 5.1)* và **đồng bộ đúng thông tin khách hàng + thuế VAT từ AMIS CRM** chỉ trong 1–2 phút.

---

## 1. Chuẩn bị lần đầu *(chỉ làm 1 lần duy nhất)*

1. **Đăng nhập LASA - AI CENTER** bằng tài khoản được phòng Nhân sự cấp.
2. **Kết nối AMIS CRM cá nhân:**
   - Bấm nút **`🔗 Kết nối CRM`** ở thanh trên cùng *(hoặc trong Menu tài khoản)*.
   - Nhập **Email / SĐT** và **Mật khẩu MISA AMIS** của chính bạn → bấm **`🔐 Đăng nhập & Lưu phiên CRM`**.
   - Nếu tài khoản bật bảo mật 2 lớp, nhập **mã OTP 6 số** ngay trên màn hình.
   - Khi nút chuyển sang **`🟢 AMIS CRM`** là xong. Các lần sau không cần đăng nhập lại.
   - *(Lưu ý bảo mật: Mật khẩu AMIS được **lưu dạng mã hóa** trên máy chủ LASAAI để tự đăng nhập lại khi phiên hết hạn. Bấm ngắt kết nối CRM thì mật khẩu đã lưu bị xóa.)*

---

## 2. Các bước tạo báo giá hằng ngày

1. Chọn **`📊 Kinh doanh`** → tab **`🤖 Báo giá AI`** → chọn **`🦺 Báo giá BHLĐ (LASA)`**.
2. **Nhập trực tiếp yêu cầu vào ô chat** *(xem công thức & mẫu câu ở mục 3 bên dưới)* → nhấn **Enter**. *(Người báo giá được tự động lấy theo tài khoản đang đăng nhập và tra SĐT/Email từ danh bạ Kinh doanh.)*
3. Nếu AI hỏi bổ sung thông tin còn thiếu (Mã KH, Size, Số lượng, Màu...), **nhắn trả lời ngay trong cùng khung chat** — hệ thống sẽ tiếp tục hoàn thiện báo giá.
4. Kiểm tra bảng sơ bộ, điều khoản, số lượng, tồn kho và VAT. Nếu cần sửa, gửi thay đổi để nhận bảng mới.
5. Khi đồng ý với bảng, gõ **Xuất Excel** hoặc **Xuất PDF** (hoặc nhấn Tab nếu ô chat đang gợi ý sẵn). Mỗi lần xuất là một số báo giá mới. Cần bản chính thức thì ghi rõ, ví dụ "xuất PDF bản chính thức".
6. Excel chứa giá vốn và thông tin nội bộ. Chỉ gửi khách PDF đã kiểm tra và được phép phát hành.

---

## 3. Công thức nhập để AI tạo báo giá CHUẨN NGAY LƯỢT ĐẦU

Để hệ thống **không phải hỏi lại** và **không tra nhầm khách trên AMIS CRM**, hãy luôn ghi rõ **4 ý** sau:

```text
[Đầu ra] + [Khách hàng (ưu tiên kèm Mã KH hoặc MST)] + [Tên/Mã SP + Size/Màu + Số lượng] + [Loại giá hoặc Đơn giá chốt (chưa VAT / gồm VAT)] + [Kho giao]
```

### So sánh cách nhập

| ❌ Tránh nhập quá ngắn (AI phải hỏi lại / dễ tra nhầm) | ✅ Nên nhập rõ ràng (ra file chuẩn ngay lượt 1) |
|---|---|
| `Tạo báo giá cho Nhật Thành` | `Lập file Excel báo giá thương mại cho Công ty TNHH Điện Tự Động Thuận Nhật (KH003567): 20 đôi Jogger Dakar Đen size 42, giao kho HCM.` |
| `Báo giá giày Dakar giá 860k` | `Lập file báo giá nháp cho Công ty Thuận Nhật (MST 3702142667): Jogger Dakar 860.000 chưa VAT, Jogger Aura 780.000 chưa VAT, xuất bản tính xem thử.` |
| `Tính giá mũ 3M và găng tay` | `Tính nhanh tổng tiền trong chat (giá bán lẻ): 30 cái mũ 3M H-700 màu trắng, 50 đôi găng tay chống cắt 3M size L, giao kho HN.` |

> **Mẹo vàng tra đúng khách CRM:** Luôn ưu tiên ghi **Mã KH** (vd: `KH003567`) hoặc **MST** (vd: `3702142667`). Nếu chỉ ghi tên ngắn không dấu, AMIS CRM có thể trả về công ty khác có chuỗi chữ tương tự.

---

## 4. 5 mẫu câu copy – dùng ngay cho từng tình huống

### Mẫu 1: Báo giá theo đơn giá Sale tự chốt *(chưa có số lượng/size, chỉ xem sơ bộ)*
> *Tra giá sơ bộ cho Công ty Thuận Nhật (KH003567): Jogger Dakar giá 860.000 chưa VAT, Jogger Aura giá 780.000 chưa VAT. Tên công ty, địa chỉ, MST lấy từ AMIS CRM, trình đơn giá trong chat để tôi bổ sung Size và số lượng trước khi duyệt file.*

### Mẫu 2: Báo giá Thương mại đầy đủ số lượng & size
> *Lập file báo giá Excel (giá thương mại) cho Công ty [Tên công ty / Mã KH]: 20 đôi giày Jogger Bestrun S3 size 42, 30 cái mũ bảo hộ 3M H-700 màu trắng. Giao kho HCM.*

### Mẫu 3: Báo giá Bán lẻ theo giá AMIS CRM
> *Lập file báo giá Excel (giá bán lẻ) cho khách [Tên công ty / MST]: 10 đôi giày Jogger Dakar Đen size 41, 10 đôi size 42, giao kho HN.*

### Mẫu 4: Chỉ tính nhanh tổng tiền gửi khách qua Zalo *(không cần xuất file)*
> *Tính nhanh tổng tiền trong chat (giá bán lẻ) cho 50 áo phản quang và 50 đôi găng tay chống cắt 3M size L, báo rõ VAT và tổng cộng.*

### Mẫu 5: Gửi kèm danh sách hàng / ảnh chụp / file mẫu Excel riêng
> Bấm biểu tượng **📎 Đính kèm** ở góc trái ô chat, chọn file (`.xlsx`, `.pdf`, `.png`, `.jpg`) rồi nhắn:
> *Lập báo giá theo danh sách hàng trong tệp đính kèm cho Công ty [Tên công ty / Mã KH], áp giá thương mại, xuất file Excel.*

---

## 5. Checklist 30 giây trước khi gửi báo giá cho khách

Hệ thống **mặc định lập bản nháp**, **KHÔNG tự gửi cho khách** và **KHÔNG tự bấm Lưu trên AMIS CRM**. Trước khi gửi khách, Sale kiểm tra nhanh 5 mục:

- [ ] **Thông tin khách hàng:** Đúng tên pháp lý, Địa chỉ, MST theo AMIS CRM.
- [ ] **Sản phẩm & Quy cách:** Đúng mã hàng, Size, Màu sắc, Số lượng.
- [ ] **Đơn giá & VAT:** Đúng đơn giá *(chưa VAT hay gồm VAT)*, đúng thuế suất VAT (`8%` / `10%`), kiểm tra 3 dòng tổng ở **cột I**.
- [ ] **Điều khoản mặc định:** Thanh toán **3.1** *(tạm ứng 50%, phần còn lại trong 10 ngày sau giao đủ hàng & hóa đơn)* và Giao hàng **5.1** *(5–7 ngày)* — nếu khách yêu cầu khác, nhắn AI đổi đúng điều khoản.
- [ ] **Thông tin người báo giá & hình thức:** Đúng tên, SĐT, email Sale, có đủ Logo, Dấu đỏ và Chữ ký LASA.

---

## 6. Xử lý nhanh các tình huống thường gặp

| Tình huống | Cách xử lý |
|---|---|
| **Trạng thái CRM báo chưa kết nối / hết hạn** | Bấm **`🔗 Kết nối CRM`** ở góc trên → đăng nhập lại MISA AMIS (1 lần). |
| **AI báo tên khách CRM không khớp** | Nhắn bổ sung **Mã KH (`KH...`)** hoặc **Mã số thuế** ngay trong khung chat để AI điền lại chính xác. |
| **Muốn sửa lại giá, số lượng hoặc điều khoản** | Không cần tạo phiên mới — nhắn trực tiếp trong cùng khung chat (vd: *"Sửa SL Dakar thành 15 đôi size 42, đổi giao hàng sang 3 ngày"*). |
| **Muốn dừng giữa chừng khi AI đang chạy** | Bấm nút **Dừng** hoặc gõ `HỦY`. |
