from typing import Generic, TypeVar, List, Optional
from pydantic import BaseModel, Field

from .task import Task
from .stats import TaskStats, DashboardStats, HealthStatus

T = TypeVar("T")


class TaskResponse(BaseModel):
    """任务响应"""
    task_id: str
    task_type: str
    status: str
    priority: int
    retry_count: int
    max_retries: int
    created_at: str
    scheduled_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[dict] = None
    error_msg: Optional[str] = None

    @classmethod
    def from_task(cls, task: Task) -> "TaskResponse":
        return cls(
            task_id=str(task.task_id),
            task_type=task.task_type,
            status=task.status.value,
            priority=task.priority.value,
            retry_count=task.retry_count,
            max_retries=task.max_retries,
            created_at=task.created_at.isoformat() if task.created_at else "",
            scheduled_at=task.scheduled_at.isoformat() if task.scheduled_at else "",
            started_at=task.started_at.isoformat() if task.started_at else None,
            completed_at=task.completed_at.isoformat() if task.completed_at else None,
            result=task.result,
            error_msg=task.error_msg,
        )


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应"""
    items: List[T]
    total: int
    limit: int
    offset: int
    has_more: bool


class TaskStatsResponse(BaseModel):
    """任务统计响应"""
    stats: TaskStats


class DashboardStatsResponse(BaseModel):
    """仪表板统计响应"""
    data: DashboardStats


class HealthStatusResponse(BaseModel):
    """健康状态响应"""
    data: HealthStatus


class MessageResponse(BaseModel):
    """通用消息响应"""
    message: str
    success: bool = True
