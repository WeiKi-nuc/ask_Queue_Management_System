from abc import ABC, abstractmethod
from typing import Dict, Any


class TaskHandler(ABC):
    """任务处理器接口"""

    @property
    @abstractmethod
    def task_type(self) -> str:
        """处理器绑定的任务类型"""
        pass

    @abstractmethod
    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行业务逻辑，返回结果

        Args:
            payload: 任务数据

        Returns:
            执行结果字典
        """
        pass

    async def on_success(self, result: Dict[str, Any]) -> None:
        """
        成功回调

        Args:
            result: 执行结果
        """
        pass

    async def on_failure(self, error: Exception) -> None:
        """
        失败回调

        Args:
            error: 异常信息
        """
        pass

    def get_description(self) -> str:
        """获取处理器描述"""
        return f"Handler for {self.task_type}"
