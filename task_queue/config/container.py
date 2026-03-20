from typing import Optional

from task_queue.repository import TaskRepository, InMemoryTaskRepository
from task_queue.engine import TaskExecutor, Worker
from task_queue.scheduler import TaskScheduler, RetryPolicy
from task_queue.services import TaskService, MonitoringService
from .settings import AppConfig


class Container:
    """依赖注入容器"""

    def __init__(self, config: Optional[AppConfig] = None):
        self.config = config or AppConfig()

        # Repository
        self.repository: TaskRepository = InMemoryTaskRepository()

        # Executor
        self.executor = TaskExecutor(
            default_timeout=self.config.task_timeout_seconds
        )

        # Scheduler
        self.retry_policy = RetryPolicy(
            max_retries=self.config.max_retry_attempts,
            backoff_strategy=self.config.retry_backoff_strategy,
            base_delay_seconds=self.config.retry_base_delay_seconds,
            max_delay_seconds=self.config.retry_max_delay_seconds,
        )
        self.scheduler = TaskScheduler(
            repository=self.repository,
            retry_policy=self.retry_policy
        )

        # Services
        self.task_service = TaskService(
            repository=self.repository,
            scheduler=self.scheduler,
            executor=self.executor
        )
        self.monitoring_service = MonitoringService(
            repository=self.repository
        )

        # Worker
        self.worker = Worker(
            executor=self.executor,
            repository=self.repository,
            poll_interval=self.config.poll_interval_seconds,
            max_concurrent=self.config.max_concurrent_tasks
        )

    def wire(self) -> None:
        """组装依赖(用于更复杂的依赖注入场景)"""
        pass


# 全局容器实例
_container: Optional[Container] = None


def init_container(config: Optional[AppConfig] = None) -> Container:
    """初始化容器"""
    global _container
    _container = Container(config)
    return _container


def get_container() -> Container:
    """获取容器实例"""
    global _container
    if _container is None:
        _container = Container()
    return _container


def set_container(container: Container) -> None:
    """设置容器实例"""
    global _container
    _container = container
