# 🚀 LASAAI — Hệ thống Trợ lý Nghiệp vụ (FastAPI + React TypeScript WebApp)

Kiến trúc tách biệt **Backend API (`FastAPI`)** và **WebApp (`React + TypeScript + Vite`)** sẵn sàng đóng gói thẳng sang **Mobile App (iOS & Android)** bằng **Capacitor**.

## Cấu trúc dự án

```text
AI/
├── .env                        # Cấu hình Admin, AI_PROVIDER=codex
├── start.py                    # Khởi chạy FastAPI + WebApp tại port 9090 (--lan: mở cho Wi-Fi)
├── codex_schema.json           # JSON Schema chuẩn cho Codex CLI
├── zalo_web.py                 # Điều khiển Zalo Web chạy ngầm (headless)
├── backend/                    # Python FastAPI Backend
│   ├── main.py                 # FastAPI app + CORS (Web + Capacitor Mobile) + SPA
│   ├── config.py               # Đọc .env & đường dẫn
│   ├── schemas.py              # Pydantic models
│   ├── routers/
│   │   ├── system.py           # GET /api/system (danh sách phân hệ LASAAI)
│   │   └── quote.py            # POST /api/chat, GET /download/{file}, GET /screenshot
│   └── services/
│       ├── ai_parser.py        # Codex CLI -> Regex parser
│       ├── esim_scraper.py     # Playwright headless tra cứu sản phẩm
│       ├── excel_generator.py  # Xuất báo giá .xlsx
│       └── zalo_service.py     # Gửi tin nhắn & file qua Zalo Web
├── webapp/                     # React 19 + TypeScript + Vite (Capacitor-ready)
│   ├── capacitor.config.ts     # Cấu hình đóng gói App iOS & Android
│   ├── src/
│   │   ├── types/api.ts        # TypeScript interfaces khớp với FastAPI
│   │   ├── services/api.ts     # Tự nhận diện API_BASE_URL cho cả Web & Mobile
│   │   └── components/         # Sidebar, Topbar, Composer, MessageList
│   └── dist/                   # Bản build tĩnh được FastAPI phục vụ tự động
├── data/                       # Cookie phiên đăng nhập Admin & Zalo Web
└── output/                     # Các file báo giá .xlsx đã tạo
```

## Chạy hệ thống (Port 9090)

```bash
# 1. Build WebApp (khi có thay đổi giao diện trong webapp/src)
npm --prefix webapp run build

# 2. Chạy máy chủ LASAAI (gồm cả API + WebApp tại http://localhost:9090)
python3 start.py
```

- **WebApp:** http://localhost:9090
- **Tài liệu Swagger API:** http://localhost:9090/docs
- **Chế độ phát triển giao diện nóng (Hot Reload):** `npm --prefix webapp run dev` (chạy tại http://localhost:5173, tự proxy API sang `9090`).

## Chạy thử Mobile App trên iPhone / Android (cùng Wi-Fi)

Dự án native: `webapp/ios`, `webapp/android` (Capacitor 9, cần Xcode 27+ và macOS 26.6+).
App gọi server theo `VITE_MOBILE_API_URL` trong `webapp/.env` (IP máy Mac trong Wi-Fi);
đổi được ngay trong app bằng nút ⚙️ ở cuối thanh bên.

```bash
# 1. Mở server cho Wi-Fi nội bộ. Lần đầu tự tạo API_TOKEN trong .env và in ra địa chỉ + mã truy cập.
python3 start.py --lan

# 2. Build giao diện và chép vào dự án native (chạy lại mỗi khi sửa giao diện hoặc đổi IP)
cd webapp && npm run mobile:sync

# 3. iOS: cắm iPhone, chọn Team trong Signing & Capabilities, chọn iPhone rồi bấm Run
npx cap open ios
```

Trong app: bấm ⚙️, nhập địa chỉ server và mã truy cập in ở bước 1.

- Truy cập từ chính máy Mac (`localhost`) không cần mã. Thiết bị khác phải có mã; mọi `/api`,
  tải file, ảnh và `/docs` đều bị chặn nếu thiếu mã.
- Chế độ `--lan` dùng HTTP không mã hóa: chỉ bật ở mạng tin cậy, tắt bằng Ctrl+C khi thử xong.
  Chạy `python3 start.py` (không `--lan`) để trở về chỉ máy này truy cập.
- Muốn đổi mã: xóa dòng `API_TOKEN` trong `.env` rồi chạy lại `--lan`.
- Apple ID miễn phí: app hết hạn sau 7 ngày, chạy lại từ Xcode là dùng tiếp.

## Kỹ năng Kinh doanh

App nạp kỹ năng theo lựa chọn ở menu từ `skills/<id>/SKILL.md`. Ba kỹ năng báo giá dùng `quote_schema.json`. Codex chỉ trình bảng sơ bộ. Sau khi Sale gửi đúng lệnh duyệt của bảng hiện tại, backend xuất từ dữ liệu đã đối chiếu. Các kỹ năng khác dùng `bhld_schema.json`.
- Khi Codex hỏi lại (`need_info`), người dùng trả lời trong ô chat. Server chạy tiếp bằng `codex exec resume`, giữ nguyên ngữ cảnh.
- Các job chạy lần lượt để không cấp trùng số báo giá. Gõ `HỦY` hoặc bấm nút dừng để dừng.

Cài trên máy Windows:
1. Cài Python 3.11+ và Node.js. Chạy `pip install fastapi uvicorn openpyxl pypdf playwright` rồi `playwright install chromium`, `npm i -g @openai/codex`, rồi `codex login` (đăng nhập tài khoản ChatGPT).
2. Thêm vào `.env` (đường dẫn ví dụ):
   ```
   BHLD_CODEX_BIN=C:\Users\<user>\AppData\Roaming\npm\codex.cmd
   BHLD_SANDBOX=workspace-write
   LASA_QUOTES_ROOT=\\lasaserver\00. du lieu chung\10. DU LIEU CHUNG LASA\09. BÁO GIÁ
   # BHLD_REASONING=medium   BHLD_TIMEOUT=1800   BHLD_MODEL=
   # BHLD_CODEX_CONFIG=sandbox_workspace_write.network_access=true
   ```
   - `BHLD_WRITABLE_DIRS`: các thư mục Codex được ghi, cách nhau bởi `;`.
   - App chỉ cho tải file Excel/PDF nằm trong thư mục làm việc (`data/bhld_work`) và các thư mục này. Đặt `BHLD_FILE_ROOTS` nếu muốn khác.
   - Nếu sandbox trên Windows chặn đọc ổ mạng, dùng `BHLD_SANDBOX=danger-full-access`. Chỉ làm vậy trên máy văn phòng tin cậy.
3. Để Codex đọc AMIS CRM: bật plugin điều khiển máy tính hoặc trình duyệt của Codex (vd. Playwright MCP trong `~/.codex/config.toml`) và đăng nhập CRM sẵn. Nếu không đọc được, Codex ghi nguồn đó vào mục "Đang chờ xác nhận" và hỏi lấy bản trích xuất.
4. Chạy `python start.py`.

### Kiểm tra thư mục báo giá
Trên Mac, đặt LASA_DATA_ROOT=/Volumes/00. du lieu chung và LASA_QUOTES_ROOT=/Volumes/00. du lieu chung/10. DU LIEU CHUNG LASA/09. BÁO GIÁ trong .env. Trên Windows dùng UNC hoặc ổ đã gắn. Chạy `python3 backend/scripts/render_quote_excel.py --check` để đọc thư mục tháng và số dự kiến, không cấp số. Cần LibreOffice và pypdf để xuất và kiểm tra PDF. Nếu máy chủ dừng đột ngột, chỉ gỡ thư mục khóa .lasa-quote.lock sau khi kiểm tra không còn phiên xuất nào đang chạy.
