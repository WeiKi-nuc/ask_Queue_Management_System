import asyncio
import logging
from typing import Dict, Any

from task_queue.engine import TaskHandler

logger = logging.getLogger(__name__)


class NotificationHandler(TaskHandler):
    """通知处理器"""

    @property
    def task_type(self) -> str:
        return "notification"

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """执行通知发送"""
        user_id = payload.get("user_id")
        message = payload.get("message")
        channel = payload.get("channel", "push")  # push, sms, webhook

        if not user_id or not message:
            raise ValueError("Missing required fields: user_id, message")

        # 模拟通知发送
        await asyncio.sleep(0.5)

        logger.info(f"Notification sent to user {user_id} via {channel}")

        return {
            "user_id": user_id,
            "channel": channel,
            "delivered": True,
            "timestamp": "2024-01-01T00:00:00Z"
        }

    def get_description(self) -> str:
        return "发送通知任务处理器，支持push/sms/webhook渠道"


class WebhookHandler(TaskHandler):
    """Webhook调用处理器"""

    @property
    def task_type(self) -> str:
        return "webhook"

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """执行Webhook调用"""
        url = payload.get("url")
        method = payload.get("method", "POST")
        headers = payload.get("headers", {})
        body = payload.get("body", {})

        if not url:
            raise ValueError("Missing required field: url")

        # 模拟HTTP请求
        await asyncio.sleep(1)

        logger.info(f"Webhook called: {method} {url}")

        return {
            "url": url,
            "method": method,
            "status_code": 200,
            "response": {"success": True}
        }

    def get_description(self) -> str:
        return "调用外部Webhook接口"
