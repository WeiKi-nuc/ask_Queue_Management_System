from typing import Optional
from uuid import UUID


class TaskQueueException(Exception):
    """任务队列基础异常"""
    def __init__(self, message: str, code: str = "TASK_QUEUE_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class TaskNotFoundException(TaskQueueException):
    """任务未找到异常"""
    def __init__(self, task_id: UUID):
        self.task_id = task_id
        super().__init__(
            message=f"Task not found: {task_id}",
            code="TASK_NOT_FOUND"
        )


class TaskAlreadyExistsException(TaskQueueException):
    """任务已存在异常"""
    def __init__(self, task_id: UUID):
        self.task_id = task_id
        super().__init__(
            message=f"Task already exists: {task_id}",
            code="TASK_ALREADY_EXISTS"
        )


class TaskExecutionException(TaskQueueException):
    """任务执行异常"""
    def __init__(self, task_id: UUID, reason: str):
        self.task_id = task_id
        self.reason = reason
        super().__init__(
            message=f"Task execution failed [{task_id}]: {reason}",
            code="TASK_EXECUTION_ERROR"
        )


class TaskCancelledException(TaskQueueException):
    """任务已取消异常"""
    def __init__(self, task_id: UUID):
        self.task_id = task_id
        super().__init__(
            message=f"Task was cancelled: {task_id}",
            code="TASK_CANCELLED"
        )


class HandlerNotRegisteredException(TaskQueueException):
    """处理器未注册异常"""
    def __init__(self, task_type: str):
        self.task_type = task_type
        super().__init__(
            message=f"No handler registered for task type: {task_type}",
            code="HANDLER_NOT_REGISTERED"
        )


class RepositoryException(TaskQueueException):
    """存储层异常"""
    def __init__(self, message: str, original_error: Optional[Exception] = None):
        self.original_error = original_error
        super().__init__(
            message=f"Repository error: {message}",
            code="REPOSITORY_ERROR"
        )


class TaskValidationException(TaskQueueException):
    """任务验证异常"""
    def __init__(self, message: str):
        super().__init__(
            message=f"Task validation failed: {message}",
            code="TASK_VALIDATION_ERROR"
        )


class RetryExhaustedException(TaskQueueException):
    """重试次数耗尽异常"""
    def __init__(self, task_id: UUID, max_retries: int):
        self.task_id = task_id
        self.max_retries = max_retries
        super().__init__(
            message=f"Retry exhausted for task {task_id} after {max_retries} attempts",
            code="RETRY_EXHAUSTED"
        )


class SchedulerException(TaskQueueException):
    """调度器异常"""
    def __init__(self, message: str):
        super().__init__(
            message=f"Scheduler error: {message}",
            code="SCHEDULER_ERROR"
        )


class ConfigurationException(TaskQueueException):
    """配置异常"""
    def __init__(self, message: str):
        super().__init__(
            message=f"Configuration error: {message}",
            code="CONFIGURATION_ERROR"
        )
