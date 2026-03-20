import logging
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from task_queue.models import Task, TaskStatus
from task_queue.repository import TaskRepository
from task_queue.exceptions import TaskNotFoundException, SchedulerException
from .retry_policy import RetryPolicy

logger = logging.getLogger(__name__)


class TaskScheduler:
    """任务调度器"""

    def __init__(
        self,
        repository: TaskRepository,
        retry_policy: Optional[RetryPolicy] = None
    ):
        self._repository = repository
        self._retry_policy = retry_policy or RetryPolicy()

    async def schedule_task(
        self,
        task: Task,
        delay_seconds: Optional[float] = None
    ) -> Task:
        """
        调度任务

        Args:
            task: 要调度的任务
            delay_seconds: 延迟执行秒数

        Returns:
            调度后的任务
        """
        try:
            if delay_seconds and delay_seconds > 0:
                task.scheduled_at = datetime.utcnow() + timedelta(seconds=delay_seconds)
            else:
                task.scheduled_at = datetime.utcnow()

            task.status = TaskStatus.PENDING
            task.created_at = datetime.utcnow()

            return await self._repository.create(task)

        except Exception as e:
            logger.error(f"Failed to schedule task: {e}")
            raise SchedulerException(f"Failed to schedule task: {e}")

    async def reschedule_failed_task(self, task: Task) -> Optional[Task]:
        """
        重试调度失败的任务

        Args:
            task: 失败的任务

        Returns:
            重新调度的任务，如果无法重试则返回None
        """
        if not self._retry_policy.can_retry(task.retry_count):
            logger.info(f"Task {task.task_id} has exhausted all retries")
            return None

        try:
            task.retry_count += 1
            delay = self._retry_policy.get_retry_delay(task.retry_count)

            task.status = TaskStatus.PENDING
            task.scheduled_at = datetime.utcnow() + timedelta(seconds=delay)
            task.error_msg = None

            logger.info(f"Rescheduling task {task.task_id} with delay {delay}s (retry {task.retry_count})")

            return await self._repository.update(task)

        except Exception as e:
            logger.error(f"Failed to reschedule task {task.task_id}: {e}")
            raise SchedulerException(f"Failed to reschedule task: {e}")

    async def cancel_task(self, task_id: UUID) -> bool:
        """
        取消任务

        Args:
            task_id: 任务ID

        Returns:
            是否成功取消
        """
        try:
            task = await self._repository.get_by_id(task_id)
            if not task:
                raise TaskNotFoundException(task_id)

            if task.is_terminal():
                logger.warning(f"Cannot cancel task {task_id} with status {task.status}")
                return False

            task.status = TaskStatus.CANCELLED
            task.completed_at = datetime.utcnow()

            await self._repository.update(task)
            logger.info(f"Task {task_id} cancelled")

            return True

        except TaskNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Failed to cancel task {task_id}: {e}")
            raise SchedulerException(f"Failed to cancel task: {e}")

    async def retry_task(self, task_id: UUID) -> Optional[Task]:
        """
        手动重试任务

        Args:
            task_id: 任务ID

        Returns:
            重新调度的任务
        """
        try:
            task = await self._repository.get_by_id(task_id)
            if not task:
                raise TaskNotFoundException(task_id)

            if task.status != TaskStatus.FAILED:
                logger.warning(f"Cannot retry task {task_id} with status {task.status}")
                return None

            task.status = TaskStatus.PENDING
            task.scheduled_at = datetime.utcnow()
            task.error_msg = None

            logger.info(f"Manually retrying task {task_id}")

            return await self._repository.update(task)

        except TaskNotFoundException:
            raise
        except Exception as e:
            logger.error(f"Failed to retry task {task_id}: {e}")
            raise SchedulerException(f"Failed to retry task: {e}")

    async def cleanup_old_tasks(self, older_than_days: int) -> int:
        """
        清理历史任务

        Args:
            older_than_days: 清理多少天前的任务

        Returns:
            清理的任务数量
        """
        try:
            cutoff = datetime.utcnow() - timedelta(days=older_than_days)
            tasks = await self._repository.list_tasks(limit=10000)

            count = 0
            for task in tasks:
                if task.completed_at and task.completed_at < cutoff:
                    if await self._repository.delete(task.task_id):
                        count += 1

            logger.info(f"Cleaned up {count} old tasks")
            return count

        except Exception as e:
            logger.error(f"Failed to cleanup old tasks: {e}")
            raise SchedulerException(f"Failed to cleanup old tasks: {e}")

    async def pause_queue(self, task_type: Optional[str] = None) -> None:
        """
        暂停队列

        Args:
            task_type: 任务类型，如果为None则暂停所有队列
        """
        logger.info(f"Pausing queue for task type: {task_type or 'all'}")
        # 这里可以实现具体的暂停逻辑，例如设置标志位

    async def resume_queue(self, task_type: Optional[str] = None) -> None:
        """
        恢复队列

        Args:
            task_type: 任务类型，如果为None则恢复所有队列
        """
        logger.info(f"Resuming queue for task type: {task_type or 'all'}")
        # 这里可以实现具体的恢复逻辑
