from fastapi import FastAPI
from app.config import settings

app = FastAPI(
    title=settings.app_name,
    description="AI-assisted code security analysis and fix validation platform",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "codetrace-api",
         "environment": settings.environment,
    }