from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.config import settings
from app.database import Base, engine
from app.routers import auth, files, folders, friends, storage

# =============================
# Database
# =============================
Base.metadata.create_all(bind=engine)

# =============================
# App
# =============================
app = FastAPI(
    title="CloudBox API",
    description="Cloud Storage API with Social Features",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# =============================
# CORS
# =============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================
# STATIC FILES (CHỈ 1 FOLDER)
# =============================

# app/main.py -> parent = app/
APP_DIR = Path(__file__).resolve().parent

# app/data/uploads
UPLOAD_DIR = APP_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Serve ALL files (original + thumbnail)
app.mount(
    "/uploads",
    StaticFiles(directory=str(UPLOAD_DIR)),
    name="uploads",
)

# =============================
# Routers
# =============================
app.include_router(auth.router, prefix="/v1")
app.include_router(files.router, prefix="/v1")
app.include_router(folders.router, prefix="/v1")
app.include_router(friends.router, prefix="/v1")
app.include_router(storage.router, prefix="/v1")

from app.routers.friends import router as friends_router
app.include_router(friends_router, prefix="/v1/users", tags=["Users"])

# =============================
# Health & Root
# =============================
@app.get("/")
async def root():
    return {
        "message": "CloudBox API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# =============================
# Run
# =============================
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
    )
