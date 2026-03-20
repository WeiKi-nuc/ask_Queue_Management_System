import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from uuid import UUID

from task_queue.models import Task, TaskStatus, TaskPriority
from task_queue.exceptions import TaskNotFoundException, RepositoryException
from .base import TaskRepository


class InMemoryTaskRepository(TaskRepository):
    """内存任务存储实现(开发/测试用)"""

    def __init__(self):
        self._storage: Dict[UUID, Task] = {}
        self._lock = asyncio.Lock()

    async def create(self, task: Task) -> Task:
        """创建任务"""
        async with self._lock:
            if task.task_id in self._storage:
                raise RepositoryException(f"Task {task.task_id} already exists")
            self._storage[task.task_id] = task
            return task

    async def get_by_id(self, task_id: UUID) -> Optional[Task]:
        """根据ID获取任务"""
        async with self._lock:
            return self._storage.get(task_id)

    async def update(self, task: Task) -> Task:
        """更新任务"""
        async with self._lock:
            if task.task_id not in self._storage:
                raise TaskNotFoundException(task.task_id)
            self._storage[task.task_id] = task
            return task

    async def delete(self, task_id: UUID) -> bool:
        """删除任务"""
        async with self._lock:
            if task_id in self._storage:
                del self._storage[task_id]
                return True
            return False

    async def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Task]:
        """列出任务"""
        async with self._lock:
            tasks = list(self._storage.values())

            if status:
                tasks = [t for t in tasks if t.status == status]
            if task_type:
                tasks = [t for t in tasks if t.task_type == task_type]

            tasks.sort(key=lambda t: t.created_at, reverse=True)
            return tasks[offset:offset + limit]

    async def count_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None
    ) -> int:
        """统计任务数量"""
        async with self._lock:
            tasks = list(self._storage.values())

            if status:
                tasks = [t for t in tasks if t.status == status]
            if task_type:
                tasks = [t for t in tasks if t.task_type == task_type]

            return len(tasks)

    async def get_pending_tasks(
        self,
        priority_desc: bool = True,
        limit: int = 100
    ) -> List[Task]:
        """获取待执行的任务，按优先级排序"""
        async with self._lock:
            now = datetime.utcnow()
            tasks = [
                t for t in self._storage.values()
                if t.status == TaskStatus.PENDING and t.scheduled_at <= now
            ]

            # 按优先级排序，高优先级在前
            tasks.sort(
                key=lambda t: (t.priority.value, t.scheduled_at),
                reverse=priority_desc
            )

            return tasks[:limit]

    async def get_tasks_by_type(
        self,
        task_type: str,
        status: Optional[TaskStatus] = None
    ) -> List[Task]:
        """根据类型获取任务"""
        async with self._lock:
            tasks = [
                t for t in self._storage.values()
                if t.task_type == task_type
            ]

            if status:
                tasks = [t for t in tasks if t.status == status]

            return tasks

    async def get_stats(self) -> dict:
        """获取任务统计信息"""
        async with self._lock:
            tasks = list(self._storage.values())
            total = len(tasks)

            if total == 0:
                return {
                    "total_count": 0,
                    "pending_count": 0,
                    "running_count": 0,
                    "success_count": 0,
                    "failed_count": 0,
                    "retrying_count": 0,
                    "cancelled_count": 0,
                    "avg_duration_ms": 0.0,
                }

            pending = len([t for t in tasks if t.status == TaskStatus.PENDING])
            running = len([t for t in tasks if t.status == TaskStatus.RUNNING])
            success = len([t for t in tasks if t.status == TaskStatus.SUCCESS])
            failed = len([t for t in tasks if t.status == TaskStatus.FAILED])
            retrying = len([t for t in tasks if t.status == TaskStatus.RETRYING])
            cancelled = len([t for t in tasks if t.status == TaskStatus.CANCELLED])

            # 计算平均执行时长
            completed_tasks = [t for t in tasks if t.status == TaskStatus.SUCCESS]
            avg_duration = 0.0
            if completed_tasks:
                durations = [t.get_duration_ms() for t in completed_tasks if t.get_duration_ms()]
                if durations:
                    avg_duration = sum(durations) / len(durations)

            return {
                "total_count": total,
                "pending_count": pending,
                "running_count": running,
                "success_count": success,
                "failed_count": failed,
                "retrying_count": retrying,
                "cancelled_count": cancelled,
                "avg_duration_ms": avg_duration,
            }

    async def cleanup_old_tasks(self, older_than_days: int) -> int:
        """清理旧任务"""
        async with self._lock:
            cutoff = datetime.utcnow() - timedelta(days=older_than_days)
            to_delete = [
                task_id for task_id, task in self._storage.items()
                if task.completed_at and task.completed_at < cutoff
            ]
            for task_id in to_delete:
                del self._storage[task_id]
            return len(to_delete)
