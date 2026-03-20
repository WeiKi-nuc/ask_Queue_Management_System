from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from task_queue.models import Task, TaskStatus


class TaskRepository(ABC):
    """任务存储抽象接口"""

    @abstractmethod
    async def create(self, task: Task) -> Task:
        """创建任务"""
        pass

    @abstractmethod
    async def get_by_id(self, task_id: UUID) -> Optional[Task]:
        """根据ID获取任务"""
        pass

    @abstractmethod
    async def update(self, task: Task) -> Task:
        """更新任务"""
        pass

    @abstractmethod
    async def delete(self, task_id: UUID) -> bool:
        """删除任务"""
        pass

    @abstractmethod
    async def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Task]:
        """列出任务"""
        pass

    @abstractmethod
    async def count_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None
    ) -> int:
        """统计任务数量"""
        pass

    @abstractmethod
    async def get_pending_tasks(
        self,
        priority_desc: bool = True,
        limit: int = 100
    ) -> List[Task]:
        """获取待执行的任务，按优先级排序"""
        pass

    @abstractmethod
    async def get_tasks_by_type(
        self,
        task_type: str,
        status: Optional[TaskStatus] = None
    ) -> List[Task]:
        """根据类型获取任务"""
        pass

    @abstractmethod
    async def get_stats(self) -> dict:
        """获取任务统计信息"""
        pass
