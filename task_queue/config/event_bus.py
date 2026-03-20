import asyncio
import logging
from typing import Dict, List, Callable, Any

logger = logging.getLogger(__name__)


class EventBus:
    """事件系统"""

    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}
        self._lock = asyncio.Lock()

    async def subscribe(self, event_type: str, handler: Callable) -> None:
        """
        订阅事件

        Args:
            event_type: 事件类型
            handler: 事件处理器
        """
        async with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            self._subscribers[event_type].append(handler)
            logger.debug(f"Handler subscribed to event: {event_type}")

    async def unsubscribe(self, event_type: str, handler: Callable) -> bool:
        """
        取消订阅事件

        Args:
            event_type: 事件类型
            handler: 事件处理器

        Returns:
            是否成功取消
        """
        async with self._lock:
            if event_type in self._subscribers:
                if handler in self._subscribers[event_type]:
                    self._subscribers[event_type].remove(handler)
                    logger.debug(f"Handler unsubscribed from event: {event_type}")
                    return True
            return False

    async def publish(self, event_type: str, payload: Dict[str, Any]) -> None:
        """
        发布事件

        Args:
            event_type: 事件类型
            payload: 事件数据
        """
        handlers = []
        async with self._lock:
            handlers = self._subscribers.get(event_type, []).copy()

        if not handlers:
            logger.debug(f"No handlers for event: {event_type}")
            return

        # 异步调用所有处理器
        tasks = []
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    task = asyncio.create_task(handler(payload))
                    tasks.append(task)
                else:
                    handler(payload)
            except Exception as e:
                logger.error(f"Error calling event handler for {event_type}: {e}")

        # 等待所有异步处理器完成
        if tasks:
            try:
                await asyncio.gather(*tasks, return_exceptions=True)
            except Exception as e:
                logger.error(f"Error in event handlers for {event_type}: {e}")

        logger.debug(f"Event published: {event_type}")

    def publish_sync(self, event_type: str, payload: Dict[str, Any]) -> None:
        """
        同步发布事件(创建后台任务)

        Args:
            event_type: 事件类型
            payload: 事件数据
        """
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(self.publish(event_type, payload))
            else:
                loop.run_until_complete(self.publish(event_type, payload))
        except Exception as e:
            logger.error(f"Error publishing event {event_type}: {e}")


# 全局事件总线实例
_event_bus: EventBus = EventBus()


def get_event_bus() -> EventBus:
    """获取事件总线实例"""
    return _event_bus


# 预定义的事件类型
class EventTypes:
    """事件类型常量"""
    TASK_CREATED = "task.created"
    TASK_STARTED = "task.started"
    TASK_COMPLETED = "task.completed"
    TASK_FAILED = "task.failed"
    TASK_CANCELLED = "task.cancelled"
    TASK_RETRYING = "task.retrying"
