import os
from typing import Optional
from pydantic import BaseModel, Field


class AppConfig(BaseModel):
    """应用配置"""

    # 应用设置
    app_name: str = Field(default="Task Queue Management System")
    app_version: str = Field(default="1.0.0")
    debug: bool = Field(default=False)

    # 服务器设置
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)

    # Redis设置
    redis_url: Optional[str] = Field(default=None)

    # 数据库设置
    db_url: Optional[str] = Field(default=None)

    # Worker设置
    default_worker_count: int = Field(default=2)
    task_timeout_seconds: int = Field(default=300)
    poll_interval_seconds: float = Field(default=1.0)
    max_concurrent_tasks: int = Field(default=5)

    # 重试设置
    max_retry_attempts: int = Field(default=3)
    retry_backoff_strategy: str = Field(default="exponential")  # fixed/linear/exponential
    retry_base_delay_seconds: float = Field(default=1.0)
    retry_max_delay_seconds: float = Field(default=300.0)

    # 日志设置
    log_level: str = Field(default="INFO")
    log_format: str = Field(default="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

    # 清理设置
    cleanup_older_than_days: int = Field(default=30)

    def __init__(self, **kwargs):
        # 从环境变量读取配置
        env_mappings = {
            "app_name": "TASK_QUEUE_APP_NAME",
            "app_version": "TASK_QUEUE_APP_VERSION",
            "debug": "TASK_QUEUE_DEBUG",
            "host": "TASK_QUEUE_HOST",
            "port": "TASK_QUEUE_PORT",
            "redis_url": "TASK_QUEUE_REDIS_URL",
            "db_url": "TASK_QUEUE_DB_URL",
            "default_worker_count": "TASK_QUEUE_DEFAULT_WORKER_COUNT",
            "task_timeout_seconds": "TASK_QUEUE_TASK_TIMEOUT_SECONDS",
            "poll_interval_seconds": "TASK_QUEUE_POLL_INTERVAL_SECONDS",
            "max_concurrent_tasks": "TASK_QUEUE_MAX_CONCURRENT_TASKS",
            "max_retry_attempts": "TASK_QUEUE_MAX_RETRY_ATTEMPTS",
            "retry_backoff_strategy": "TASK_QUEUE_RETRY_BACKOFF_STRATEGY",
            "retry_base_delay_seconds": "TASK_QUEUE_RETRY_BASE_DELAY_SECONDS",
            "retry_max_delay_seconds": "TASK_QUEUE_RETRY_MAX_DELAY_SECONDS",
            "log_level": "TASK_QUEUE_LOG_LEVEL",
            "log_format": "TASK_QUEUE_LOG_FORMAT",
            "cleanup_older_than_days": "TASK_QUEUE_CLEANUP_OLDER_THAN_DAYS",
        }

        for field_name, env_var in env_mappings.items():
            if env_var in os.environ and field_name not in kwargs:
                value = os.environ[env_var]
                # 类型转换
                if field_name in ["debug"]:
                    value = value.lower() in ("true", "1", "yes")
                elif field_name in ["port", "default_worker_count", "task_timeout_seconds",
                                   "max_concurrent_tasks", "max_retry_attempts", "cleanup_older_than_days"]:
                    value = int(value)
                elif field_name in ["poll_interval_seconds", "retry_base_delay_seconds", "retry_max_delay_seconds"]:
                    value = float(value)
                kwargs[field_name] = value

        super().__init__(**kwargs)
