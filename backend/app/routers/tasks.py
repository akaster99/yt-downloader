import asyncio
import json

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.models.schemas import TaskResponse
from app.services.task_manager import task_manager

router = APIRouter(prefix="/api")


@router.get("/tasks", response_model=list[TaskResponse])
async def list_tasks():
    return [
        TaskResponse(
            task_id=t.task_id,
            status=t.status,
            progress=t.progress,
            title=t.title,
            filename=t.filename,
            error=t.error,
            speed=t.speed,
            eta=t.eta,
        )
        for t in task_manager.get_all_tasks()
    ]


@router.get("/tasks/events")
async def task_events():
    queue = task_manager.subscribe()

    async def event_generator():
        try:
            while True:
                event = await queue.get()
                yield f"data: {json.dumps(event)}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            task_manager.unsubscribe(queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str):
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse(
        task_id=task.task_id,
        status=task.status,
        progress=task.progress,
        title=task.title,
        filename=task.filename,
        error=task.error,
        speed=task.speed,
        eta=task.eta,
    )


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: str):
    if not task_manager.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return {"detail": "deleted"}
