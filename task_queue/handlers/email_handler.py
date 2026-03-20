import asyncio
import logging
from typing import Dict, Any

from task_queue.engine import TaskHandler

logger = logging.getLogger(__name__)


class EmailHandler(TaskHandler):
    """邮件发送处理器"""

    @property
    def task_type(self) -> str:
        return "email"

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """执行邮件发送"""
        to = payload.get("to")
        subject = payload.get("subject")
        body = payload.get("body")

        if not to or not subject:
            raise ValueError("Missing required fields: to, subject")

        # 模拟邮件发送延迟
        await asyncio.sleep(1)

        logger.info(f"Email sent to {to}: {subject}")

        return {
            "to": to,
            "subject": subject,
            "sent_at": "2024-01-01T00:00:00Z",
            "message_id": "msg_123456"
        }

    async def on_success(self, result: Dict[str, Any]) -> None:
        logger.info(f"Email handler success: {result}")

    async def on_failure(self, error: Exception) -> None:
        logger.error(f"Email handler failed: {error}")

    def get_description(self) -> str:
        return "发送邮件任务处理器，支持发送普通邮件"


class WelcomeEmailHandler(TaskHandler):
    """欢迎邮件处理器"""

    @property
    def task_type(self) -> str:
        return "welcome_email"

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """执行欢迎邮件发送"""
        user_email = payload.get("user_email")
        user_name = payload.get("user_name", "User")

        if not user_email:
            raise ValueError("Missing required field: user_email")

        # 模拟邮件发送
        await asyncio.sleep(0.5)

        logger.info(f"Welcome email sent to {user_name} ({user_email})")

        return {
            "user_email": user_email,
            "user_name": user_name,
            "template": "welcome",
            "sent": True
        }

    def get_description(self) -> str:
        return "发送欢迎邮件给新注册用户"
