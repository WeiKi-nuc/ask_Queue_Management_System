from typing import Optional, Dict, Any, List
from uuid import UUID
from pydantic import BaseModel, Field

from .enums import TaskPriority


class CreateTaskRequest(BaseModel):
    """创建任务请求"""
    task_type: str = Field(..., description="任务类型")
    payload: Dict[str, Any] = Field(default_factory=dict, description="任务数据")
    priority: TaskPriority = Field(default=TaskPriority.NORMAL, description="优先级")
    max_retries: int = Field(default=3, ge=0, description="最大重试次数")
    delay_seconds: Optional[float] = Field(default=None, ge=0, description="延迟执行秒数")


class TaskSubmitRequest(BaseModel):
    """任务提交请求(用于批量提交)"""
    task_type: str = Field(..., description="任务类型")
    payload: Dict[str, Any] = Field(default_factory=dict, description="任务数据")
    priority: TaskPriority = Field(default=TaskPriority.NORMAL, description="优先级")
    max_retries: int = Field(default=3, ge=0, description="最大重试次数")
    delay_seconds: Optional[float] = Field(default=None, ge=0, description="延迟执行秒数")


class TaskQueryParams(BaseModel):
    """任务查询参数"""
    status: Optional[str] = Field(default=None, description="任务状态")
    task_type: Optional[str] = Field(default=None, description="任务类型")
    limit: int = Field(default=20, ge=1, le=100, description="每页数量")
    offset: int = Field(default=0, ge=0, description="偏移量")


class BatchSubmitResult(BaseModel):
    """批量提交结果"""
    total: int = Field(..., description="总提交数")
    success: int = Field(..., description="成功数")
    failed: int = Field(..., description="失败数")
    task_ids: List[UUID] = Field(default_factory=list, description="成功创建的任务ID列表")


class TaskProgress(BaseModel):
    """任务进度"""
    task_id: UUID = Field(..., description="任务ID")
    status: str = Field(..., description="当前状态")
    progress_percent: float = Field(default=0.0, ge=0.0, le=100.0, description="进度百分比")
    message: Optional[str] = Field(default=None, description="进度消息")


class HandlerInfoResponse(BaseModel):
    """处理器信息响应"""
    task_type: str = Field(..., description="任务类型")
    registered: bool = Field(..., description="是否已注册")
    description: Optional[str] = Field(default=None, description="处理器描述")
