import os
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.services.separation_service import process_audio
from app.services.eval_service import evaluate_model

# =====================
# Router с /api префиксом
# =====================
api_router = APIRouter(prefix="/api")

UPLOAD_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "input")
)

OUTPUT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "output")
)


# =====================
# API: separation
# =====================
@api_router.post("/separate")
async def separate(
    file: UploadFile = File(...),
    format: str = Form("wav")
):
    try:
        return process_audio(
            file=file,
            upload_dir=UPLOAD_DIR,
            output_dir=OUTPUT_DIR,
            format=format
        )
    except ValueError as e:
        raise HTTPException(status_code=413, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================
# API: evaluate
# =====================
@api_router.get("/evaluate")
def evaluate():
    return evaluate_model(5).to_dict(orient="records")


# =====================
# FRONTEND (SPA)
# =====================
FRONTEND_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
)

# статика
static_router = APIRouter()
static_router.mount(
    "/assets",
    StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")),
    name="assets"
)


@static_router.get("/")
def serve_frontend():
    index_path = os.path.join(FRONTEND_DIR, "index.html")

    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="Frontend not built")

    return FileResponse(index_path)


# SPA fallback (React/Vue router support)
@static_router.get("/{full_path:path}")
def spa_fallback(full_path: str):
    file_path = os.path.join(FRONTEND_DIR, full_path)

    if os.path.exists(file_path):
        return FileResponse(file_path)

    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))