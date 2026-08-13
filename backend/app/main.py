from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.candles import router as candles_router
from app.api.ws import router as ws_router
from app.config import settings

app = FastAPI(title="Trading Analysis Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(candles_router)
app.include_router(ws_router)


@app.get("/api/health")
async def health() -> dict:
    return {
        "status": "ok",
        "data_source": settings.DATA_SOURCE,
        "dry_run": settings.DRY_RUN,
    }
