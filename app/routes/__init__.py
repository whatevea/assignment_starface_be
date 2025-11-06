from fastapi import APIRouter

from app.routes import admin, auth, uploads

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(admin.router)
api_router.include_router(uploads.router)

__all__ = ["api_router"]
