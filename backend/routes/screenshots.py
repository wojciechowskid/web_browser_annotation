from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session, async_session
from ..infra.screenshots import do_screenshot
from ..repositories.tasks import TaskRepository
from ..schemas import ScreenshotRequest, StatusResponse, ScreenshotStatusResponse
from ..services import screenshots as screenshot_service

router = APIRouter(prefix="/api/tasks", tags=["screenshots"])


def _get_repo(session: AsyncSession = Depends(get_session)) -> TaskRepository:
    return TaskRepository(session)


@router.post("/{task_id}/screenshot", status_code=202, response_model=StatusResponse)
async def request_screenshot(
    task_id: str,
    data: ScreenshotRequest,
    background_tasks: BackgroundTasks,
    repo: TaskRepository = Depends(_get_repo),
):
    await screenshot_service.request_screenshot(repo, task_id, data.url)

    background_tasks.add_task(do_screenshot, repo, task_id, data.url)

    return {"status": "processing"}


@router.get("/{task_id}/screenshot/status", response_model=ScreenshotStatusResponse)
async def screenshot_status(task_id: str, repo: TaskRepository = Depends(_get_repo)):
    return await screenshot_service.get_screenshot_status(repo, task_id)
