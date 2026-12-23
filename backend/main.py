"""LASAAI Backend — FastAPI Entrypoint (Serves API + Built React/Capacitor WebApp)"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.auth import require_token
from backend.config import WEBAPP_DIST_DIR
from backend.routers import bhld, quote, system, users
from backend.services.crm_session_service import start_crm_keepalive_worker, stop_crm_keepalive_worker
from backend.services.esim_scraper import close_browser


@asynccontextmanager
async def lifespan(_app: FastAPI):
    start_crm_keepalive_worker(interval_minutes=25)
    yield
    stop_crm_keepalive_worker()
    await close_browser()


app = FastAPI(
    title="LASAAI API",
    version="1.0.0",
    description="Hệ thống Trợ lý Nghiệp vụ LASAAI (WebApp + Mobile App Ready)",
    lifespan=lifespan,
)

# Kiểm tra mã truy cập. Thêm TRƯỚC CORS: middleware thêm sau sẽ bọc ngoài,
# nên lỗi 401 vẫn có header CORS để app đọc được.
app.middleware("http")(require_token)

# CORS sẵn sàng cho cả Vite Dev Server lẫn Capacitor iOS / Android Mobile App
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:9090",
        "capacitor://localhost",
        "ionic://localhost",
        "http://localhost",
        "https://localhost",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(system.router)
app.include_router(quote.router)
app.include_router(bhld.router)

# Phục vụ trực tiếp WebApp đã build (webapp/dist) trên cùng port 9090
if (WEBAPP_DIST_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(WEBAPP_DIST_DIR / "assets")), name="assets")


@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    dist_dir = WEBAPP_DIST_DIR.resolve()
    try:
        target = (dist_dir / full_path).resolve()
        if target.is_relative_to(dist_dir) and target.is_file():
            return FileResponse(target)
    except (OSError, ValueError):
        pass
    index_file = WEBAPP_DIST_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return JSONResponse(
        {"message": "LASAAI Backend đang chạy. Hãy chạy `cd webapp && npm run build` để tạo giao diện WebApp."}
    )
