from fastapi import HTTPException

from ..models import Annotation
from ..repositories.tasks import TaskRepository
from ..repositories.annotations import AnnotationRepository
from ..schemas import AnnotationCreate
from .common import get_task_or_404


def _compute_scroll_position(
    current: int, viewport_height: int, screenshot_height: int | None, direction: str,
) -> int:
    scroll_amount = viewport_height // 2

    if direction == "scroll_down":
        max_scroll = max(0, (screenshot_height or 0) - viewport_height)
        return min(current + scroll_amount, max_scroll)

    return max(current - scroll_amount, 0)


async def add_annotation(
    task_repo: TaskRepository,
    ann_repo: AnnotationRepository,
    task_id: str,
    data: AnnotationCreate,
) -> Annotation:
    task = await get_task_or_404(task_repo, task_id)
    if task.status != "in_progress":
        raise HTTPException(400, "Task must be in progress")

    step_number = await ann_repo.count_by_task(task_id) + 1

    annotation = await ann_repo.create(
        task_id=task_id,
        step_number=step_number,
        action_type=data.action_type,
        x=data.x,
        y=data.y,
        width=data.width,
        height=data.height,
        color=data.color,
        explanation=data.explanation,
    )

    if data.action_type in ("scroll_up", "scroll_down"):
        new_pos = _compute_scroll_position(
            task.scroll_position, task.viewport_height, task.screenshot_height, data.action_type,
        )
        await task_repo.update(task, scroll_position=new_pos)

    await ann_repo.commit()
    return annotation
