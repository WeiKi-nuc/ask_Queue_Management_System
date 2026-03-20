import asyncio
import logging
from typing import Optional
from datetime import datetime

from task_queue.models import Task, TaskStatus
from task_queue.repository import TaskRepository
from task_queue.exceptions import (
    TaskExecutionException,
    HandlerNotRegisteredException,
    TaskCancelledException,
)
from .executor import TaskExecutor

logger = logging.getLogger(__name__)


class Worker:
    """工作进程"""

    def __init__(
        self,
        executor: TaskExecutor,
        repository: TaskRepository,
        poll_interval: float = 1.0,
        max_concurrent: int = 5
    ):
        self._executor = executor
        self._repository = repository
        self._poll_interval = poll_interval
        self._max_concurrent = max_concurrent
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._active_tasks: set = set()

    async def start(self) -> None:
        """启动工作循环"""
        if self._running:
            return

        self._running = True
        self._task = asyncio.create_task(self._work_loop())
        logger.info("Worker started")

    async def stop(self, wait: bool = True, timeout: float = 30.0) -> None:
        """优雅停止"""
        if not self._running:
            return

        self._running = False
        logger.info("Worker stopping...")

        if self._task:
            self._task.cancel()
            try:
                await asyncio.wait_for(self._task, timeout=1.0)
            except (asyncio.CancelledError, asyncio.TimeoutError):
                pass

        if wait and self._active_tasks:
            logger.info(f"Waiting for {len(self._active_tasks)} active tasks to complete...")
            try:
                await asyncio.wait_for(
                    asyncio.gather(*self._active_tasks, return_exceptions=True),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                logger.warning("Timeout waiting for active tasks")

        logger.info("Worker stopped")

    async def _work_loop(self) -> None:
        """工作循环"""
        while self._running:
            try:
                processed = await self._process_next_task()
                if not processed:
                    await asyncio.sleep(self._poll_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in work loop: {e}")
                await asyncio.sleep(self._poll_interval)

    async def _process_next_task(self) -> bool:
        """处理下一个任务，返回是否处理成功"""
        async with self._semaphore:
            try:
                pending_tasks = await self._repository.get_pending_tasks(limit=1)
                if not pending_tasks:
                    return False

                task = pending_tasks[0]
                task_id = task.task_id

                # 检查任务是否已取消
                current_task = await self._repository.get_by_id(task_id)
                if not current_task or current_task.status == TaskStatus.CANCELLED:
                    return True

                # 创建任务执行协程
                exec_task = asyncio.create_task(self._execute_and_handle(task))
                self._active_tasks.add(exec_task)
                exec_task.add_done_callback(lambda t: self._active_tasks.discard(t))

                return True

            except Exception as e:
                logger.error(f"Error processing next task: {e}")
                return False

    async def _execute_and_handle(self, task: Task) -> None:
        """执行任务并处理结果"""
        try:
            await self._executor.execute_task(task)
            await self._handle_task_result(task, success=True, result=task.result, error=None)
        except (TaskExecutionException, HandlerNotRegisteredException) as e:
            await self._handle_task_result(task, success=False, result=None, error=str(e))
        except TaskCancelledException:
            logger.info(f"Task {task.task_id} was cancelled")
        except Exception as e:
            logger.error(f"Unexpected error executing task {task.task_id}: {e}")
            await self._handle_task_result(task, success=False, result=None, error=str(e))

    async def _handle_task_result(
        self,
        task: Task,
        success: bool,
        result: Optional[dict],
        error: Optional[str]
    ) -> None:
        """处理任务结果"""
        try:
            if success:
                task.status = TaskStatus.SUCCESS
                task.result = result
                task.error_msg = None
            else:
                # 检查是否需要重试
                if task.retry_count < task.max_retries:
                    task.status = TaskStatus.RETRYING
                    task.retry_count += 1
                    # 延迟后重新调度
                    from datetime import timedelta
                    task.scheduled_at = datetime.utcnow() + timedelta(seconds=2 ** task.retry_count)
                    logger.info(f"Task {task.task_id} scheduled for retry {task.retry_count}/{task.max_retries}")
                else:
                    task.status = TaskStatus.FAILED
                    task.error_msg = error
                    logger.error(f"Task {task.task_id} failed: {error}")

            task.completed_at = datetime.utcnow()
            await self._repository.update(task)

        except Exception as e:
            logger.error(f"Error handling task result for {task.task_id}: {e}")

    def is_running(self) -> bool:
        """检查工作进程是否正在运行"""
        return self._running

    def get_active_task_count(self) -> int:
        """获取当前活跃任务数"""
        return len(self._active_tasks)
