from fastapi import HTTPException

from ..models import Task
from ..repositories.tasks import TaskRepository
from ..schemas import TaskStart


async def list_tasks(repo: TaskRepository) -> list[Task]:
    return await repo.list_all()


async def get_task(repo: TaskRepository, task_id: str) -> Task:
    task = await repo.get_by_id(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    return task


async def create_task(repo: TaskRepository, name: str) -> Task:
    task = await repo.create(name)
    await repo.commit()
    return task


async def delete_task(repo: TaskRepository, task_id: str) -> dict:
    task = await repo.get_by_id(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    if task.status == "completed":
        raise HTTPException(400, "Cannot delete completed task")
    await repo.delete(task)
    await repo.commit()
    return {"ok": True}


async def start_task(repo: TaskRepository, task_id: str, data: TaskStart) -> dict:
    task = await repo.get_by_id(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    if task.status != "new":
        raise HTTPException(400, "Task already started")
    await repo.update(task, status="in_progress", website=data.website, prompt=data.prompt, plan=data.plan)
    await repo.commit()
    return {"ok": True}


async def complete_task(repo: TaskRepository, task_id: str) -> dict:
    task = await repo.get_by_id(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    if task.status != "in_progress":
        raise HTTPException(400, "Task must be in progress to complete")
    await repo.update(task, status="completed")
    await repo.commit()
    return {"ok": True}
