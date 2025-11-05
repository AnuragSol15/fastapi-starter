from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import configure_logging
from app.api.v1.etl import router as etl_router
from app.api.v1.items import router as items_router


def create_app() -> FastAPI:
    configure_logging()

    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Simple root and health routes
    @app.get("/", tags=["root"])
    def read_root():
        return {"message": f"Hello from {settings.APP_NAME}!"}

    @app.get("/health", tags=["system"])
    def health():
        return {"status": "ok"}

    # Register routers
    app.include_router(etl_router)
    app.include_router(items_router)

    return app


app = create_app()
