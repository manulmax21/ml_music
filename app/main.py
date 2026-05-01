import os

from fastapi import HTTPException
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.api.routes import api_router  # важно: именно api_router

app = FastAPI()

# =====================
# CORS
# =====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================
# API ROUTES (/api)
# =====================
app.include_router(api_router)


# =====================
# FILES (результаты демикса)
# =====================
app.mount(
    "/files",
    StaticFiles(directory="data/output"),
    name="files"
)


# =====================
# FRONTEND
# =====================
FRONTEND_DIR = os.getenv("FRONTEND_DIST", "frontend/dist")

app.mount(
    "/assets",
    StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")),
    name="assets"
)


# =====================
# ROOT (/)
# =====================
@app.get("/")
def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


# =====================
# HTML PAGES (/tables, /about)
# =====================
@app.get("/{path:path}")
def serve_spa_fallback(path: str):
    # 1. сначала реальный файл (js/css/svg/etc)
    file_path = os.path.join(FRONTEND_DIR, path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)

    # 2. потом html страница (/tables → tables.html)
    html_path = os.path.join(FRONTEND_DIR, f"{path}.html")
    if os.path.isfile(html_path):
        return FileResponse(html_path)

    # 3. fallback
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))