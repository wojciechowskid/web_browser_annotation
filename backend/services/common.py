from fastapi import HTTPException

from ..models import Task
from ..repositories.tasks import TaskRepository


async def get_task_or_404(repo: TaskRepository, task_id: str) -> Task:
    task = await repo.get_by_id(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    return task
