from pydantic import BaseModel, ConfigDict


# Request schemas

class TaskCreate(BaseModel):
    name: str


class TaskStart(BaseModel):
    website: str
    prompt: str
    plan: str


class ScreenshotRequest(BaseModel):
    url: str


class AnnotationCreate(BaseModel):
    action_type: str
    x: int | None = None
    y: int | None = None
    width: int | None = None
    height: int | None = None
    color: str | None = None
    explanation: str


# Response schemas

class AnnotationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    task_id: str
    step_number: int
    action_type: str
    x: int | None = None
    y: int | None = None
    width: int | None = None
    height: int | None = None
    color: str | None = None
    explanation: str


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    status: str
    website: str
    prompt: str
    plan: str
    url: str
    screenshot_status: str
    screenshot_path: str | None = None
    screenshot_height: int | None = None
    viewport_height: int
    scroll_position: int


class TaskDetailResponse(TaskResponse):
    annotations: list[AnnotationResponse] = []


class IdResponse(BaseModel):
    id: str


class OkResponse(BaseModel):
    ok: bool = True


class StatusResponse(BaseModel):
    status: str


class ScreenshotStatusResponse(BaseModel):
    status: str
    path: str | None = None


class AnnotationCreatedResponse(BaseModel):
    id: str
    step_number: int
