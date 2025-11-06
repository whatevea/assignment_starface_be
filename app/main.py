from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infra.db import engine
from app.models import Base
from app.routes import api_router


def create_app():
    app = FastAPI(title="Stargate API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def on_startup():
        # Ensure database schema exists before handling requests
        Base.metadata.create_all(bind=engine)

    app.include_router(api_router)

    @app.get("/", tags=["health"])
    def health_check():
        return {"status": "ok"}

    return app


app = create_app()
