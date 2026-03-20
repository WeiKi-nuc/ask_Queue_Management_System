import json
from typing import Dict, List, Optional
from uuid import UUID

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

from task_queue.models import Task, TaskStatus
from task_queue.exceptions import RepositoryException
from .base import TaskRepository


class RedisTaskRepository(TaskRepository):
    """Redis任务存储实现(生产环境)"""

    def __init__(self, redis_client: "redis.Redis", key_prefix: str = "task:"):
        if not REDIS_AVAILABLE:
            raise RepositoryException("Redis is not installed. Install with: pip install redis")

        self._redis = redis_client
        self._key_prefix = key_prefix
        self._pending_queue = f"{key_prefix}pending"

    def _task_key(self, task_id: UUID) -> str:
        """生成任务键"""
        return f"{self._key_prefix}{task_id}"

    async def create(self, task: Task) -> Task:
        """创建任务"""
        try:
            task_key = self._task_key(task.task_id)
            task_data = json.dumps(task.to_dict())

            await self._redis.set(task_key, task_data)

            # 如果是待执行状态，加入待处理队列
            if task.status == TaskStatus.PENDING:
                score = task.priority.value * 1000000000 + task.scheduled_at.timestamp()
                await self._redis.zadd(self._pending_queue, {str(task.task_id): score})

            return task
        except Exception as e:
            raise RepositoryException(f"Failed to create task: {e}", original_error=e)

    async def get_by_id(self, task_id: UUID) -> Optional[Task]:
        """根据ID获取任务"""
        try:
            task_key = self._task_key(task_id)
            data = await self._redis.get(task_key)

            if data:
                return Task.from_dict(json.loads(data))
            return None
        except Exception as e:
            raise RepositoryException(f"Failed to get task: {e}", original_error=e)

    async def update(self, task: Task) -> Task:
        """更新任务"""
        try:
            task_key = self._task_key(task.task_id)
            task_data = json.dumps(task.to_dict())

            await self._redis.set(task_key, task_data)

            # 更新待处理队列
            if task.status == TaskStatus.PENDING:
                score = task.priority.value * 1000000000 + task.scheduled_at.timestamp()
                await self._redis.zadd(self._pending_queue, {str(task.task_id): score})
            else:
                await self._redis.zrem(self._pending_queue, str(task.task_id))

            return task
        except Exception as e:
            raise RepositoryException(f"Failed to update task: {e}", original_error=e)

    async def delete(self, task_id: UUID) -> bool:
        """删除任务"""
        try:
            task_key = self._task_key(task_id)
            result = await self._redis.delete(task_key)
            await self._redis.zrem(self._pending_queue, str(task_id))
            return result > 0
        except Exception as e:
            raise RepositoryException(f"Failed to delete task: {e}", original_error=e)

    async def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Task]:
        """列出任务"""
        try:
            # 扫描所有任务键
            pattern = f"{self._key_prefix}*"
            keys = []
            async for key in self._redis.scan_iter(match=pattern):
                key_str = key.decode() if isinstance(key, bytes) else key
                if not key_str.endswith("pending"):
                    keys.append(key)

            tasks = []
            for key in keys:
                data = await self._redis.get(key)
                if data:
                    task = Task.from_dict(json.loads(data))
                    if status and task.status != status:
                        continue
                    if task_type and task.task_type != task_type:
                        continue
                    tasks.append(task)

            tasks.sort(key=lambda t: t.created_at, reverse=True)
            return tasks[offset:offset + limit]
        except Exception as e:
            raise RepositoryException(f"Failed to list tasks: {e}", original_error=e)

    async def count_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None
    ) -> int:
        """统计任务数量"""
        tasks = await self.list_tasks(status=status, task_type=task_type, limit=10000)
        return len(tasks)

    async def get_pending_tasks(
        self,
        priority_desc: bool = True,
        limit: int = 100
    ) -> List[Task]:
        """获取待执行的任务，按优先级排序"""
        try:
            # 使用有序集合获取按优先级排序的任务ID
            task_ids = await self._redis.zrevrange(self._pending_queue, 0, limit - 1)

            tasks = []
            for task_id_bytes in task_ids:
                task_id_str = task_id_bytes.decode() if isinstance(task_id_bytes, bytes) else task_id_bytes
                task_id = UUID(task_id_str)
                task = await self.get_by_id(task_id)
                if task and task.status == TaskStatus.PENDING:
                    tasks.append(task)

            return tasks
        except Exception as e:
            raise RepositoryException(f"Failed to get pending tasks: {e}", original_error=e)

    async def get_tasks_by_type(
        self,
        task_type: str,
        status: Optional[TaskStatus] = None
    ) -> List[Task]:
        """根据类型获取任务"""
        return await self.list_tasks(status=status, task_type=task_type, limit=10000)

    async def get_stats(self) -> dict:
        """获取任务统计信息"""
        try:
            pattern = f"{self._key_prefix}*"
            keys = []
            async for key in self._redis.scan_iter(match=pattern):
                key_str = key.decode() if isinstance(key, bytes) else key
                if not key_str.endswith("pending"):
                    keys.append(key)

            counts = {
                TaskStatus.PENDING: 0,
                TaskStatus.RUNNING: 0,
                TaskStatus.SUCCESS: 0,
                TaskStatus.FAILED: 0,
                TaskStatus.RETRYING: 0,
                TaskStatus.CANCELLED: 0,
            }
            total_duration = 0.0
            completed_count = 0

            for key in keys:
                data = await self._redis.get(key)
                if data:
                    task = Task.from_dict(json.loads(data))
                    counts[task.status] += 1
                    if task.status == TaskStatus.SUCCESS:
                        duration = task.get_duration_ms()
                        if duration:
                            total_duration += duration
                            completed_count += 1

            avg_duration = total_duration / completed_count if completed_count > 0 else 0.0

            return {
                "total_count": sum(counts.values()),
                "pending_count": counts[TaskStatus.PENDING],
                "running_count": counts[TaskStatus.RUNNING],
                "success_count": counts[TaskStatus.SUCCESS],
                "failed_count": counts[TaskStatus.FAILED],
                "retrying_count": counts[TaskStatus.RETRYING],
                "cancelled_count": counts[TaskStatus.CANCELLED],
                "avg_duration_ms": avg_duration,
            }
        except Exception as e:
            raise RepositoryException(f"Failed to get stats: {e}", original_error=e)
