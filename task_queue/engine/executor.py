import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

from task_queue.models import Task, TaskStatus
from task_queue.exceptions import (
    HandlerNotRegisteredException,
    TaskExecutionException,
    TaskCancelledException,
)
from .handler import TaskHandler


class TaskExecutor:
    """任务执行器"""

    def __init__(self, default_timeout: int = 300):
        self._handlers: Dict[str, TaskHandler] = {}
        self._default_timeout = default_timeout

    def register_handler(self, handler: TaskHandler) -> None:
        """注册任务处理器"""
        self._handlers[handler.task_type] = handler

    def unregister_handler(self, task_type: str) -> bool:
        """注销任务处理器"""
        if task_type in self._handlers:
            del self._handlers[task_type]
            return True
        return False

    def get_handler(self, task_type: str) -> Optional[TaskHandler]:
        """获取任务处理器"""
        return self._handlers.get(task_type)

    def list_registered_types(self) -> list:
        """列出所有已注册的任务类型"""
        return list(self._handlers.keys())

    def is_registered(self, task_type: str) -> bool:
        """检查任务类型是否已注册"""
        return task_type in self._handlers

    async def execute_task(self, task: Task, timeout: Optional[int] = None) -> Dict[str, Any]:
        """
        执行单个任务

        Args:
            task: 要执行的任务
            timeout: 超时时间(秒)

        Returns:
            执行结果

        Raises:
            HandlerNotRegisteredException: 处理器未注册
            TaskExecutionException: 任务执行失败
            TaskCancelledException: 任务已取消
        """
        if task.status == TaskStatus.CANCELLED:
            raise TaskCancelledException(task.task_id)

        handler = self._handlers.get(task.task_type)
        if not handler:
            raise HandlerNotRegisteredException(task.task_type)

        task.status = TaskStatus.RUNNING
        task.started_at = datetime.utcnow()

        try:
            result = await self._run_with_timeout(
                handler, task.payload, timeout or self._default_timeout
            )

            task.status = TaskStatus.SUCCESS
            task.completed_at = datetime.utcnow()
            task.result = result
            task.error_msg = None

            await handler.on_success(result)

            return result

        except asyncio.TimeoutError:
            task.status = TaskStatus.FAILED
            task.completed_at = datetime.utcnow()
            error_msg = f"Task execution timeout after {timeout or self._default_timeout}s"
            task.error_msg = error_msg

            await handler.on_failure(asyncio.TimeoutError(error_msg))
            raise TaskExecutionException(task.task_id, error_msg)

        except Exception as e:
            task.status = TaskStatus.FAILED
            task.completed_at = datetime.utcnow()
            task.error_msg = str(e)

            await handler.on_failure(e)
            raise TaskExecutionException(task.task_id, str(e))

    async def _run_with_timeout(
        self,
        handler: TaskHandler,
        payload: Dict[str, Any],
        timeout: int
    ) -> Dict[str, Any]:
        """带超时执行任务"""
        return await asyncio.wait_for(
            handler.execute(payload),
            timeout=timeout
        )
