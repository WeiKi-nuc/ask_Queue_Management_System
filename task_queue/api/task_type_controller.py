from typing import List
from fastapi import APIRouter, HTTPException, Depends

from task_queue.models import HandlerInfoResponse, MessageResponse
from task_queue.services import TaskService
from task_queue.engine import TaskExecutor

router = APIRouter(prefix="/task-types", tags=["task-types"])


def get_task_service() -> TaskService:
    """依赖注入获取TaskService"""
    from task_queue.config.container import get_container
    return get_container().task_service


def get_executor() -> TaskExecutor:
    """依赖注入获取TaskExecutor"""
    from task_queue.config.container import get_container
    return get_container().executor


@router.get("", response_model=List[str])
async def list_registered_types(
    executor: TaskExecutor = Depends(get_executor)
):
    """列出所有已注册的任务类型"""
    return executor.list_registered_types()


@router.get("/{task_type}", response_model=HandlerInfoResponse)
async def get_handler_info(
    task_type: str,
    executor: TaskExecutor = Depends(get_executor)
):
    """获取处理器信息"""
    handler = executor.get_handler(task_type)

    if not handler:
        return HandlerInfoResponse(
            task_type=task_type,
            registered=False,
            description=None
        )

    return HandlerInfoResponse(
        task_type=task_type,
        registered=True,
        description=handler.get_description()
    )


@router.post("/{task_type}/pause", response_model=MessageResponse)
async def pause_queue(
    task_type: str,
    task_service: TaskService = Depends(get_task_service)
):
    """暂停指定类型的任务队列"""
    await task_service.pause_queue(task_type)
    return MessageResponse(message=f"Queue for task type '{task_type}' paused")


@router.post("/{task_type}/resume", response_model=MessageResponse)
async def resume_queue(
    task_type: str,
    task_service: TaskService = Depends(get_task_service)
):
    """恢复指定类型的任务队列"""
    await task_service.resume_queue(task_type)
    return MessageResponse(message=f"Queue for task type '{task_type}' resumed")
