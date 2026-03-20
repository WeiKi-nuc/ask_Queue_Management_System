import logging
from typing import Optional, List, Dict, Any
from uuid import UUID

from task_queue.models import (
    Task,
    TaskPriority,
    TaskStatus,
    CreateTaskRequest,
    TaskSubmitRequest,
    BatchSubmitResult,
    TaskProgress,
)
from task_queue.repository import TaskRepository
from task_queue.engine import TaskExecutor
from task_queue.scheduler import TaskScheduler
from task_queue.exceptions import TaskNotFoundException, TaskValidationException

logger = logging.getLogger(__name__)


class TaskService:
    """任务服务(业务逻辑聚合)"""

    def __init__(
        self,
        repository: TaskRepository,
        scheduler: TaskScheduler,
        executor: TaskExecutor
    ):
        self._repository = repository
        self._scheduler = scheduler
        self._executor = executor

    async def submit_task(
        self,
        task_type: str,
        payload: Dict[str, Any],
        priority: TaskPriority = TaskPriority.NORMAL,
        delay: Optional[float] = None,
        max_retries: int = 3
    ) -> Task:
        """
        提交任务

        Args:
            task_type: 任务类型
            payload: 任务数据
            priority: 优先级
            delay: 延迟执行秒数
            max_retries: 最大重试次数

        Returns:
            创建的任务
        """
        # 验证任务类型是否已注册
        if not self._executor.is_registered(task_type):
            raise TaskValidationException(f"Task type '{task_type}' is not registered")

        task = Task(
            task_type=task_type,
            payload=payload,
            priority=priority,
            max_retries=max_retries,
        )

        scheduled_task = await self._scheduler.schedule_task(task, delay)
        logger.info(f"Task {scheduled_task.task_id} submitted (type: {task_type})")

        return scheduled_task

    async def batch_submit(
        self,
        tasks: List[TaskSubmitRequest]
    ) -> BatchSubmitResult:
        """
        批量提交任务

        Args:
            tasks: 任务提交请求列表

        Returns:
            批量提交结果
        """
        task_ids = []
        failed = 0

        for request in tasks:
            try:
                task = await self.submit_task(
                    task_type=request.task_type,
                    payload=request.payload,
                    priority=request.priority,
                    delay=request.delay_seconds,
                    max_retries=request.max_retries
                )
                task_ids.append(task.task_id)
            except Exception as e:
                logger.error(f"Failed to submit task: {e}")
                failed += 1

        return BatchSubmitResult(
            total=len(tasks),
            success=len(task_ids),
            failed=failed,
            task_ids=task_ids
        )

    async def get_task(self, task_id: UUID) -> Task:
        """
        获取任务

        Args:
            task_id: 任务ID

        Returns:
            任务对象

        Raises:
            TaskNotFoundException: 任务不存在
        """
        task = await self._repository.get_by_id(task_id)
        if not task:
            raise TaskNotFoundException(task_id)
        return task

    async def get_task_progress(self, task_id: UUID) -> TaskProgress:
        """
        获取任务进度

        Args:
            task_id: 任务ID

        Returns:
            任务进度
        """
        task = await self.get_task(task_id)

        # 计算进度百分比
        progress_map = {
            TaskStatus.PENDING: 0.0,
            TaskStatus.RUNNING: 50.0,
            TaskStatus.RETRYING: 30.0,
            TaskStatus.SUCCESS: 100.0,
            TaskStatus.FAILED: 100.0,
            TaskStatus.CANCELLED: 100.0,
        }

        progress_percent = progress_map.get(task.status, 0.0)

        message = None
        if task.status == TaskStatus.PENDING:
            message = "Waiting in queue"
        elif task.status == TaskStatus.RUNNING:
            message = "Processing"
        elif task.status == TaskStatus.RETRYING:
            message = f"Retrying ({task.retry_count}/{task.max_retries})"
        elif task.status == TaskStatus.SUCCESS:
            message = "Completed successfully"
        elif task.status == TaskStatus.FAILED:
            message = f"Failed: {task.error_msg}"
        elif task.status == TaskStatus.CANCELLED:
            message = "Cancelled"

        return TaskProgress(
            task_id=task_id,
            status=task.status.value,
            progress_percent=progress_percent,
            message=message
        )

    async def cancel_task(self, task_id: UUID) -> bool:
        """
        取消任务

        Args:
            task_id: 任务ID

        Returns:
            是否成功取消
        """
        return await self._scheduler.cancel_task(task_id)

    async def retry_task(self, task_id: UUID) -> Optional[Task]:
        """
        重试任务

        Args:
            task_id: 任务ID

        Returns:
            重新调度的任务
        """
        return await self._scheduler.retry_task(task_id)

    async def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Task]:
        """
        列出任务

        Args:
            status: 任务状态过滤
            task_type: 任务类型过滤
            limit: 每页数量
            offset: 偏移量

        Returns:
            任务列表
        """
        return await self._repository.list_tasks(
            status=status,
            task_type=task_type,
            limit=limit,
            offset=offset
        )

    async def count_tasks(
        self,
        status: Optional[TaskStatus] = None,
        task_type: Optional[str] = None
    ) -> int:
        """
        统计任务数量

        Args:
            status: 任务状态过滤
            task_type: 任务类型过滤

        Returns:
            任务数量
        """
        return await self._repository.count_tasks(status=status, task_type=task_type)

    async def pause_queue(self, task_type: Optional[str] = None) -> None:
        """
        暂停队列

        Args:
            task_type: 任务类型
        """
        await self._scheduler.pause_queue(task_type)

    async def resume_queue(self, task_type: Optional[str] = None) -> None:
        """
        恢复队列

        Args:
            task_type: 任务类型
        """
        await self._scheduler.resume_queue(task_type)
