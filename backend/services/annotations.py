from fastapi import HTTPException

from ..models import Annotation, Task
from ..repositories.tasks import TaskRepository
from ..repositories.annotations import AnnotationRepository
from ..schemas import AnnotationCreate


async def _update_scroll_position(task_repo: TaskRepository, task: Task, direction: str):
    scroll_amount = task.viewport_height // 2
    new_pos = task.scroll_position

    if direction == "scroll_down":
        max_scroll = max(0, (task.screenshot_height or 0) - task.viewport_height)
        new_pos = min(new_pos + scroll_amount, max_scroll)
    else:
        new_pos = max(new_pos - scroll_amount, 0)

    await task_repo.update(task, scroll_position=new_pos)


async def add_annotation(
    task_repo: TaskRepository,
    ann_repo: AnnotationRepository,
    task_id: str,
    data: AnnotationCreate,
) -> Annotation:
    task = await task_repo.get_by_id(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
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
        await _update_scroll_position(task_repo, task, data.action_type)

    await ann_repo.commit()
    return annotation
