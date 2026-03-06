from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..repositories.tasks import TaskRepository
from ..schemas import TaskCreate, TaskStart, TaskResponse, TaskDetailResponse, IdResponse, OkResponse
from ..services import tasks as task_service

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


def _get_repo(session: AsyncSession = Depends(get_session)) -> TaskRepository:
    return TaskRepository(session)


@router.get("", response_model=list[TaskResponse])
async def list_tasks(repo: TaskRepository = Depends(_get_repo)):
    return await task_service.list_tasks(repo)


@router.post("", response_model=IdResponse)
async def create_task(data: TaskCreate, repo: TaskRepository = Depends(_get_repo)):
    return await task_service.create_task(repo, data.name)


@router.get("/{task_id}", response_model=TaskDetailResponse)
async def get_task(task_id: str, repo: TaskRepository = Depends(_get_repo)):
    return await task_service.get_task(repo, task_id)


@router.delete("/{task_id}", response_model=OkResponse)
async def delete_task(task_id: str, repo: TaskRepository = Depends(_get_repo)):
    return await task_service.delete_task(repo, task_id)


@router.post("/{task_id}/start", response_model=OkResponse)
async def start_task(task_id: str, data: TaskStart, repo: TaskRepository = Depends(_get_repo)):
    return await task_service.start_task(repo, task_id, data)


@router.post("/{task_id}/complete", response_model=OkResponse)
async def complete_task(task_id: str, repo: TaskRepository = Depends(_get_repo)):
    return await task_service.complete_task(repo, task_id)
