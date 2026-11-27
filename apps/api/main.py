"""Entrypoint da API FastAPI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from trading_intelligence import __version__
from trading_intelligence.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=__version__,
    description="Backend de Inteligência Quantitativa e Suporte ao Trader",
    docs_url=f"{settings.API_PREFIX}/docs",
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(f"{settings.API_PREFIX}/health", tags=["Monitoramento"])
async def health_check():
    """Endpoint de checagem de saúde da aplicação."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": __version__,
        "environment": settings.ENVIRONMENT,
    }
