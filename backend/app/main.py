
from fastapi import FastAPI

from app.config import settings
from app.routes.scan import router as scan_router
from app.routes.auth import router as auth_router

app = FastAPI(
    title=settings.app_name,
    description="AI-assisted code security analysis and fix validation platform",
    version="0.1.0",
)

# Register API routers
app.include_router(scan_router)
app.include_router(auth_router)



@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "codetrace-api",
        "environment": settings.environment,
    }
