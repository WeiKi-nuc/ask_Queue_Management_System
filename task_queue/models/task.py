from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID, uuid4
from pydantic import BaseModel, Field

from .enums import TaskStatus, TaskPriority


class Task(BaseModel):
    """任务数据模型"""
    task_id: UUID = Field(default_factory=uuid4, description="唯一标识")
    task_type: str = Field(..., description="任务类型(注册/邮件/数据处理等)")
    payload: Dict[str, Any] = Field(default_factory=dict, description="任务数据")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="当前状态")
    priority: TaskPriority = Field(default=TaskPriority.NORMAL, description="优先级")
    max_retries: int = Field(default=3, ge=0, description="最大重试次数")
    retry_count: int = Field(default=0, ge=0, description="已重试次数")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="创建时间")
    scheduled_at: datetime = Field(default_factory=datetime.utcnow, description="计划执行时间")
    started_at: Optional[datetime] = Field(default=None, description="开始时间")
    completed_at: Optional[datetime] = Field(default=None, description="完成时间")
    result: Optional[Dict[str, Any]] = Field(default=None, description="执行结果")
    error_msg: Optional[str] = Field(default=None, description="错误信息")

    class Config:
        json_encoders = {
            UUID: str,
            datetime: lambda v: v.isoformat(),
            TaskStatus: lambda v: v.value,
            TaskPriority: lambda v: v.value,
        }

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "task_id": str(self.task_id),
            "task_type": self.task_type,
            "payload": self.payload,
            "status": self.status.value,
            "priority": self.priority.value,
            "max_retries": self.max_retries,
            "retry_count": self.retry_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "scheduled_at": self.scheduled_at.isoformat() if self.scheduled_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "result": self.result,
            "error_msg": self.error_msg,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        """从字典创建任务"""
        data = data.copy()
        data["task_id"] = UUID(data["task_id"])
        data["status"] = TaskStatus(data["status"])
        data["priority"] = TaskPriority(data["priority"])
        for field in ["created_at", "scheduled_at", "started_at", "completed_at"]:
            if data.get(field):
                data[field] = datetime.fromisoformat(data[field])
        return cls(**data)

    def is_terminal(self) -> bool:
        """检查任务是否处于终止状态"""
        return self.status in (TaskStatus.SUCCESS, TaskStatus.FAILED, TaskStatus.CANCELLED)

    def can_retry(self) -> bool:
        """检查任务是否可以重试"""
        return self.retry_count < self.max_retries and self.status == TaskStatus.FAILED

    def get_duration_ms(self) -> Optional[float]:
        """获取任务执行时长(毫秒)"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds() * 1000
        if self.started_at:
            return (datetime.utcnow() - self.started_at).total_seconds() * 1000
        return None
