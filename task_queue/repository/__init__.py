from .base import TaskRepository
from .memory import InMemoryTaskRepository

try:
    from .redis_repo import RedisTaskRepository
    __all__ = ["TaskRepository", "InMemoryTaskRepository", "RedisTaskRepository"]
except ImportError:
    __all__ = ["TaskRepository", "InMemoryTaskRepository"]
