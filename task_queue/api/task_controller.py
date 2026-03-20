from typing import Optional
from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends, Query

from task_queue.models import (
    CreateTaskRequest,
    TaskQueryParams,
    TaskResponse,
    PaginatedResponse,
    TaskStats,
    TaskStatsResponse,
    MessageResponse,
    TaskProgress,
    TaskStatus,
)
from task_queue.services import TaskService
from task_queue.exceptions import TaskNotFoundException, TaskQueueException

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_service() -> TaskService:
    """依赖注入获取TaskService"""
    from task_queue.config.container import get_container
    return get_container().task_service


@router.post("", response_model=TaskResponse)
async def create_task(
    request: CreateTaskRequest,
    task_service: TaskService = Depends(get_task_service)
):
    """创建任务"""
    try:
        task = await task_service.submit_task(
            task_type=request.task_type,
            payload=request.payload,
            priority=request.priority,
            delay=request.delay_seconds,
            max_retries=request.max_retries
        )
        return TaskResponse.from_task(task)
    except TaskQueueException as e:
        raise HTTPException(status_code=400, detail=e.message)


@router.get("", response_model=PaginatedResponse[TaskResponse])
async def list_tasks(
    status: Optional[str] = Query(None, description="任务状态过滤"),
    task_type: Optional[str] = Query(None, description="任务类型过滤"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    offset: int = Query(0, ge=0, description="偏移量"),
    task_service: TaskService = Depends(get_task_service)
):
    """列出任务"""
    task_status = None
    if status:
        try:
            task_status = TaskStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")

    tasks = await task_service.list_tasks(
        status=task_status,
        task_type=task_type,
        limit=limit,
        offset=offset
    )

    total = await task_service.count_tasks(status=task_status, task_type=task_type)

    return PaginatedResponse(
        items=[TaskResponse.from_task(t) for t in tasks],
        total=total,
        limit=limit,
        offset=offset,
        has_more=offset + len(tasks) < total
    )


@router.get("/stats", response_model=TaskStatsResponse)
async def get_task_stats(
    task_service: TaskService = Depends(get_task_service)
):
    """获取任务统计"""
    stats_dict = await task_service._repository.get_stats()
    return TaskStatsResponse(stats=TaskStats(**stats_dict))


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service)
):
    """获取任务详情"""
    try:
        task = await task_service.get_task(task_id)
        return TaskResponse.from_task(task)
    except TaskNotFoundException:
        raise HTTPException(status_code=404, detail=f"Task not found: {task_id}")


@router.get("/{task_id}/progress", response_model=TaskProgress)
async def get_task_progress(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service)
):
    """获取任务进度"""
    try:
        return await task_service.get_task_progress(task_id)
    except TaskNotFoundException:
        raise HTTPException(status_code=404, detail=f"Task not found: {task_id}")


@router.post("/{task_id}/cancel", response_model=TaskResponse)
async def cancel_task_endpoint(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service)
):
    """取消任务"""
    try:
        success = await task_service.cancel_task(task_id)
        if not success:
            raise HTTPException(status_code=400, detail="Task cannot be cancelled")

        task = await task_service.get_task(task_id)
        return TaskResponse.from_task(task)
    except TaskNotFoundException:
        raise HTTPException(status_code=404, detail=f"Task not found: {task_id}")


@router.post("/{task_id}/retry", response_model=TaskResponse)
async def retry_task(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service)
):
    """重试任务"""
    try:
        task = await task_service.retry_task(task_id)
        if not task:
            raise HTTPException(status_code=400, detail="Task cannot be retried")

        return TaskResponse.from_task(task)
    except TaskNotFoundException:
        raise HTTPException(status_code=404, detail=f"Task not found: {task_id}")


@router.delete("/{task_id}", response_model=MessageResponse)
async def delete_task(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service)
):
    """删除任务"""
    try:
        success = await task_service._repository.delete(task_id)
        if not success:
            raise HTTPException(status_code=404, detail=f"Task not found: {task_id}")

        return MessageResponse(message=f"Task {task_id} deleted successfully")
    except TaskNotFoundException:
        raise HTTPException(status_code=404, detail=f"Task not found: {task_id}")
