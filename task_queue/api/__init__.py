from fastapi import APIRouter

from .task_controller import router as task_router
from .task_type_controller import router as task_type_router
from .monitoring_controller import router as monitoring_router


def create_api_router() -> APIRouter:
    """创建API路由"""
    api_router = APIRouter(prefix="/api/v1")

    api_router.include_router(task_router)
    api_router.include_router(task_type_router)
    api_router.include_router(monitoring_router)

    return api_router


__all__ = ["create_api_router", "task_router", "task_type_router", "monitoring_router"]
