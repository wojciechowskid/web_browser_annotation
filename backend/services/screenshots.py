from fastapi import HTTPException

from ..models import Task
from ..repositories.tasks import TaskRepository
from .common import get_task_or_404


async def request_screenshot(repo: TaskRepository, task_id: str, url: str) -> Task:
    task = await get_task_or_404(repo, task_id)

    if task.status != "in_progress":
        raise HTTPException(400, "Task must be in progress")
    if task.screenshot_status == "ready":
        raise HTTPException(400, "Screenshot already taken")

    await repo.update(task, screenshot_status="processing", url=url)
    await repo.commit()

    return task


async def finish_screenshot(repo: TaskRepository, task_id: str, filename: str, height: int) -> None:
    task = await repo.get_by_id(task_id)

    if task:
        await repo.update(task, screenshot_status="ready", screenshot_path=filename, screenshot_height=height)
        await repo.commit()


async def fail_screenshot(repo: TaskRepository, task_id: str) -> None:
    task = await repo.get_by_id(task_id)

    if task:
        await repo.update(task, screenshot_status="error")
        await repo.commit()


async def get_screenshot_status(repo: TaskRepository, task_id: str) -> dict:
    task = await get_task_or_404(repo, task_id)

    return {"status": task.screenshot_status, "path": task.screenshot_path}
