from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models import Task


class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> list[Task]:
        result = await self.session.execute(select(Task))
        return list(result.scalars().all())

    async def get_by_id(self, task_id: str) -> Task | None:
        result = await self.session.execute(
            select(Task).options(selectinload(Task.annotations)).where(Task.id == task_id)
        )
        return result.scalar_one_or_none()

    async def create(self, name: str) -> Task:
        task = Task(name=name)
        self.session.add(task)
        await self.session.flush()
        return task

    async def delete(self, task: Task) -> None:
        await self.session.delete(task)

    async def update(self, task: Task, **kwargs) -> Task:
        for key, value in kwargs.items():
            setattr(task, key, value)
        await self.session.flush()
        return task

    async def commit(self) -> None:
        await self.session.commit()
