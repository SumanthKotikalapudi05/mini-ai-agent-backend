import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.core.config import settings
from app.db.database import init_db

from app.api.routes import health, chats, models, personas

Path("./logs").mkdir(exist_ok=True)
logger.remove()
logger.add(sys.stdout, colorize=True,
           format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}",
           level=settings.LOG_LEVEL)
logger.add(settings.LOG_FILE, rotation="10 MB", retention="7 days", level="DEBUG")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await init_db()
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    logger.info("App ready at http://localhost:8000")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(status_code=500, content={"detail": str(exc)})


from app.api.routes import health, chats, models

app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(chats.router, prefix="/api/chats", tags=["Chats"])
app.include_router(models.router, prefix="/api/models", tags=["Models"])


@app.get("/")
async def root():
    return {"app": settings.APP_NAME, "docs": "/docs", "health": "/api/health"}


app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(chats.router, prefix="/api/chats", tags=["Chats"])
app.include_router(models.router, prefix="/api/models", tags=["Models"])
app.include_router(personas.router, prefix="/api", tags=["Personas"])