from typing import List
from fastapi import APIRouter, Depends, Query

from task_queue.models import (
    DashboardStatsResponse,
    HealthStatusResponse,
    TaskResponse,
)
from task_queue.services import MonitoringService
from task_queue.api.task_controller import get_task_service
from task_queue.services import TaskService

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


def get_monitoring_service() -> MonitoringService:
    """依赖注入获取MonitoringService"""
    from task_queue.config.container import get_container
    return get_container().monitoring_service


@router.get("/dashboard", response_model=DashboardStatsResponse)
async def get_dashboard(
    monitoring_service: MonitoringService = Depends(get_monitoring_service)
):
    """获取仪表板统计"""
    stats = await monitoring_service.get_dashboard_stats()
    return DashboardStatsResponse(data=stats)


@router.get("/health", response_model=HealthStatusResponse)
async def health_check(
    monitoring_service: MonitoringService = Depends(get_monitoring_service)
):
    """健康检查"""
    health = await monitoring_service.get_health_check()
    return HealthStatusResponse(data=health)


@router.get("/slow-tasks", response_model=List[TaskResponse])
async def get_slow_tasks(
    threshold_ms: int = Query(5000, ge=1000, description="执行时间阈值(毫秒)"),
    monitoring_service: MonitoringService = Depends(get_monitoring_service)
):
    """获取执行缓慢的任务"""
    tasks = await monitoring_service.get_slow_tasks(threshold_ms)
    return [TaskResponse.from_task(t) for t in tasks]


@router.get("/recent-failures", response_model=List[TaskResponse])
async def get_recent_failures(
    minutes: int = Query(60, ge=1, description="时间范围(分钟)"),
    monitoring_service: MonitoringService = Depends(get_monitoring_service)
):
    """获取最近的失败任务"""
    tasks = await monitoring_service.get_recent_failures(minutes)
    return [TaskResponse.from_task(t) for t in tasks]
