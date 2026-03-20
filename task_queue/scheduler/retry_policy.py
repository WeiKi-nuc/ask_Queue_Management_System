import math
from typing import Literal


class RetryPolicy:
    """重试策略"""

    def __init__(
        self,
        max_retries: int = 3,
        backoff_strategy: Literal["fixed", "linear", "exponential"] = "exponential",
        base_delay_seconds: float = 1.0,
        max_delay_seconds: float = 300.0
    ):
        self.max_retries = max_retries
        self.backoff_strategy = backoff_strategy
        self.base_delay_seconds = base_delay_seconds
        self.max_delay_seconds = max_delay_seconds

    def get_retry_delay(self, retry_count: int) -> float:
        """
        获取重试延迟时间

        Args:
            retry_count: 当前重试次数(从1开始)

        Returns:
            延迟时间(秒)
        """
        if self.backoff_strategy == "fixed":
            delay = self.base_delay_seconds
        elif self.backoff_strategy == "linear":
            delay = self.base_delay_seconds * retry_count
        elif self.backoff_strategy == "exponential":
            delay = self.base_delay_seconds * (2 ** (retry_count - 1))
        else:
            delay = self.base_delay_seconds

        return min(delay, self.max_delay_seconds)

    def can_retry(self, retry_count: int) -> bool:
        """检查是否可以重试"""
        return retry_count < self.max_retries

    def get_max_retries(self) -> int:
        """获取最大重试次数"""
        return self.max_retries
