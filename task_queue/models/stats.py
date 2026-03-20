from typing import Optional
from pydantic import BaseModel, Field


class TaskStats(BaseModel):
    """任务统计模型"""
    total_count: int = Field(default=0, description="总任务数")
    pending_count: int = Field(default=0, description="待执行数")
    running_count: int = Field(default=0, description="执行中数")
    success_count: int = Field(default=0, description="成功数")
    failed_count: int = Field(default=0, description="失败数")
    retrying_count: int = Field(default=0, description="重试中数")
    cancelled_count: int = Field(default=0, description="已取消数")
    avg_duration_ms: float = Field(default=0.0, description="平均执行时长(毫秒)")


class DashboardStats(BaseModel):
    """仪表板统计"""
    task_stats: TaskStats
    queue_health: str = Field(default="healthy", description="队列健康状态")
    active_workers: int = Field(default=0, description="活跃工作进程数")
    throughput_per_minute: float = Field(default=0.0, description="每分钟吞吐量")


class HealthStatus(BaseModel):
    """健康状态"""
    status: str = Field(default="healthy", description="整体状态")
    repository_connected: bool = Field(default=True, description="存储连接状态")
    workers_running: bool = Field(default=True, description="工作进程运行状态")
    message: Optional[str] = Field(default=None, description="状态信息")
