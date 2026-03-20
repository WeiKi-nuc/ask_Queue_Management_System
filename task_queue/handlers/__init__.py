from task_queue.engine import TaskExecutor

from .email_handler import EmailHandler, WelcomeEmailHandler
from .data_processing_handler import DataProcessingHandler, ReportGenerationHandler
from .notification_handler import NotificationHandler, WebhookHandler


def register_handlers(executor: TaskExecutor) -> None:
    """注册所有处理器"""
    executor.register_handler(EmailHandler())
    executor.register_handler(WelcomeEmailHandler())
    executor.register_handler(DataProcessingHandler())
    executor.register_handler(ReportGenerationHandler())
    executor.register_handler(NotificationHandler())
    executor.register_handler(WebhookHandler())


__all__ = [
    "EmailHandler",
    "WelcomeEmailHandler",
    "DataProcessingHandler",
    "ReportGenerationHandler",
    "NotificationHandler",
    "WebhookHandler",
    "register_handlers",
]
