"""API v1 router aggregating all endpoints."""
from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.user import router as user_router
from app.api.v1.analyze import router as analyze_router
from app.api.v1.recommendations import router as recommendations_router
from app.api.v1.history import router as history_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.reports import router as reports_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(user_router)
api_router.include_router(analyze_router)
api_router.include_router(recommendations_router)
api_router.include_router(history_router)
api_router.include_router(analytics_router)
api_router.include_router(reports_router)
