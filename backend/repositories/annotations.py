from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Annotation


class AnnotationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def count_by_task(self, task_id: str) -> int:
        result = await self.session.execute(
            select(func.count()).where(Annotation.task_id == task_id)
        )
        return result.scalar_one()

    async def create(self, task_id: str, step_number: int, **kwargs) -> Annotation:
        annotation = Annotation(task_id=task_id, step_number=step_number, **kwargs)
        self.session.add(annotation)
        await self.session.flush()
        return annotation

    async def commit(self) -> None:
        await self.session.commit()
