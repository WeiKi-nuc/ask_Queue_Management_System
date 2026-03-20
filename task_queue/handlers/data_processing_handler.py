import asyncio
import logging
from typing import Dict, Any, List

from task_queue.engine import TaskHandler

logger = logging.getLogger(__name__)


class DataProcessingHandler(TaskHandler):
    """数据处理处理器"""

    @property
    def task_type(self) -> str:
        return "data_processing"

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """执行数据处理"""
        data = payload.get("data", [])
        operation = payload.get("operation", "sum")

        if not data:
            raise ValueError("Missing required field: data")

        # 模拟数据处理
        await asyncio.sleep(2)

        result = self._process_data(data, operation)

        logger.info(f"Data processing completed: {operation} on {len(data)} items")

        return {
            "operation": operation,
            "input_count": len(data),
            "result": result
        }

    def _process_data(self, data: List[float], operation: str) -> float:
        """处理数据"""
        if operation == "sum":
            return sum(data)
        elif operation == "avg":
            return sum(data) / len(data) if data else 0
        elif operation == "max":
            return max(data) if data else 0
        elif operation == "min":
            return min(data) if data else 0
        else:
            raise ValueError(f"Unknown operation: {operation}")

    def get_description(self) -> str:
        return "数据处理任务处理器，支持sum/avg/max/min操作"


class ReportGenerationHandler(TaskHandler):
    """报告生成处理器"""

    @property
    def task_type(self) -> str:
        return "report_generation"

    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """执行报告生成"""
        report_type = payload.get("report_type", "summary")
        date_range = payload.get("date_range", {})

        # 模拟报告生成
        await asyncio.sleep(3)

        report_id = f"report_{hash(str(payload)) % 10000}"

        logger.info(f"Report generated: {report_type} ({report_id})")

        return {
            "report_id": report_id,
            "report_type": report_type,
            "status": "completed",
            "download_url": f"/reports/{report_id}.pdf"
        }

    def get_description(self) -> str:
        return "生成业务报告，支持多种报告类型"
