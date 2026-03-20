import logging
from typing import List, Optional
from datetime import datetime, timedelta

from task_queue.models import Task, TaskStats, DashboardStats, HealthStatus, TaskStatus
from task_queue.repository import TaskRepository

logger = logging.getLogger(__name__)


class MonitoringService:
    """监控服务"""

    def __init__(self, repository: TaskRepository):
        self._repository = repository

    async def get_dashboard_stats(self) -> DashboardStats:
        """获取仪表板统计"""
        stats = await self.get_task_stats()

        # 计算队列健康状态
        queue_health = "healthy"
        if stats.failed_count > stats.success_count * 0.1:  # 失败率超过10%
            queue_health = "warning"
        if stats.failed_count > stats.success_count * 0.3:  # 失败率超过30%
            queue_health = "critical"

        # 计算吞吐量(最近1小时)
        throughput = await self._calculate_throughput()

        return DashboardStats(
            task_stats=stats,
            queue_health=queue_health,
            active_workers=0,  # 可以通过Worker实例获取
            throughput_per_minute=throughput
        )

    async def get_task_stats(self) -> TaskStats:
        """获取任务统计"""
        stats_dict = await self._repository.get_stats()
        return TaskStats(**stats_dict)

    async def get_health_check(self) -> HealthStatus:
        """获取健康状态"""
        try:
            # 测试存储连接
            await self._repository.count_tasks()
            repository_connected = True
        except Exception as e:
            logger.error(f"Repository health check failed: {e}")
            repository_connected = False

        # 整体状态
        if repository_connected:
            status = "healthy"
            message = "All systems operational"
        else:
            status = "unhealthy"
            message = "Repository connection failed"

        return HealthStatus(
            status=status,
            repository_connected=repository_connected,
            workers_running=True,  # 可以通过Worker实例获取
            message=message
        )

    async def get_slow_tasks(self, threshold_ms: int = 5000) -> List[Task]:
        """
        获取执行缓慢的任务

        Args:
            threshold_ms: 执行时间阈值(毫秒)

        Returns:
            缓慢任务列表
        """
        # 获取最近完成的任务
        all_tasks = await self._repository.list_tasks(limit=1000)

        slow_tasks = []
        for task in all_tasks:
            duration = task.get_duration_ms()
            if duration and duration > threshold_ms:
                slow_tasks.append(task)

        # 按执行时间降序排序
        slow_tasks.sort(key=lambda t: t.get_duration_ms() or 0, reverse=True)

        return slow_tasks[:50]  # 最多返回50个

    async def get_recent_failures(self, minutes: int = 60) -> List[Task]:
        """
        获取最近的失败任务

        Args:
            minutes: 时间范围(分钟)

        Returns:
            失败任务列表
        """
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)

        failed_tasks = await self._repository.list_tasks(
            status=TaskStatus.FAILED,
            limit=100
        )

        # 过滤时间范围
        recent_failures = [
            t for t in failed_tasks
            if t.completed_at and t.completed_at > cutoff
        ]

        return recent_failures

    async def get_pending_task_count(self) -> int:
        """获取待处理任务数量"""
        return await self._repository.count_tasks(status=TaskStatus.PENDING)

    async def get_running_task_count(self) -> int:
        """获取运行中任务数量"""
        return await self._repository.count_tasks(status=TaskStatus.RUNNING)

    async def _calculate_throughput(self) -> float:
        """计算吞吐量(每分钟完成的任务数)"""
        try:
            # 获取最近1小时完成的任务
            one_hour_ago = datetime.utcnow() - timedelta(hours=1)

            completed_tasks = await self._repository.list_tasks(
                status=TaskStatus.SUCCESS,
                limit=10000
            )

            recent_completions = [
                t for t in completed_tasks
                if t.completed_at and t.completed_at > one_hour_ago
            ]

            if not recent_completions:
                return 0.0

            # 计算每分钟吞吐量
            return len(recent_completions) / 60.0

        except Exception as e:
            logger.error(f"Failed to calculate throughput: {e}")
            return 0.0
