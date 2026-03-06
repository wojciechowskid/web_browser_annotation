from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import get_session
from ..repositories.tasks import TaskRepository
from ..repositories.annotations import AnnotationRepository
from ..schemas import AnnotationCreate, AnnotationCreatedResponse
from ..services import annotations as ann_service

router = APIRouter(prefix="/api/tasks", tags=["annotations"])


def _get_repos(session: AsyncSession = Depends(get_session)):
    return TaskRepository(session), AnnotationRepository(session)


@router.post("/{task_id}/annotations", response_model=AnnotationCreatedResponse)
async def add_annotation(
    task_id: str,
    data: AnnotationCreate,
    repos=Depends(_get_repos),
):
    task_repo, ann_repo = repos
    return await ann_service.add_annotation(task_repo, ann_repo, task_id, data)
