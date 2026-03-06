# Web Browser Annotation Tool - Specification

## Overview
A web app for annotating web pages to teach AI models to browse websites like humans. Users create tasks, download screenshots of web pages, and annotate them with click/scroll actions.

## Data Model

### Task
- `id`: string (uuid)
- `name`: string
- `status`: "new" | "in_progress" | "completed"
- `website`: string (text description, set when starting)
- `prompt`: string (text description, set when starting)
- `plan`: string (text description, set when starting)
- `url`: string (the actual URL to screenshot, set during annotation)
- `screenshot_status`: "none" | "processing" | "ready"
- `screenshot_path`: string | null
- `annotations`: list of Annotation
- `scroll_position`: number (0 = top, tracks current viewport offset)
- `screenshot_height`: number | null (total height of screenshot)
- `viewport_height`: number (fixed, e.g. 900px)

### Annotation
- `id`: string (uuid)
- `step_number`: int (1-based, auto-incremented)
- `action_type`: "click" | "scroll_up" | "scroll_down"
- `x`: int | null (for click only, relative to full screenshot)
- `y`: int | null (for click only, relative to full screenshot)
- `width`: int | null (for click only, rectangle width)
- `height`: int | null (for click only, rectangle height)
- `color`: string | null (for click only, random hex color for rectangle + label)
- `explanation`: string

### Click Annotation Flow

1. User clicks "Click" button to enter click mode
2. User draws a rectangle on the screenshot by clicking and dragging
3. A rectangle appears with a random color and the step number label
4. Explanation modal appears for the user to describe the action

## API Endpoints (Backend - FastAPI)

### Tasks
- `GET /api/tasks` - list all tasks
- `POST /api/tasks` - create task (body: {name})
- `GET /api/tasks/{id}` - get task detail
- `DELETE /api/tasks/{id}` - delete task (only new/in_progress)
- `POST /api/tasks/{id}/start` - start task (body: {website, prompt, plan}), sets status to in_progress
- `POST /api/tasks/{id}/complete` - mark task completed

### Screenshot
- `POST /api/tasks/{id}/screenshot` - trigger screenshot download (body: {url}), returns immediately, processes in background
- `GET /api/tasks/{id}/screenshot/status` - poll screenshot status
- `GET /api/screenshots/{filename}` - serve screenshot file

### Annotations
- `POST /api/tasks/{id}/annotations` - add annotation (body: {action_type, x?, y?, width?, height?, color?, explanation})

## Screenshot Process
1. Frontend sends URL to `POST /api/tasks/{id}/screenshot`
2. Backend sets `screenshot_status = "processing"`, returns 202
3. Backend uses playwright in background to take full-page screenshot
4. Playwright accepts cookies, waits for full content load (networkidle + domcontentloaded + extra settle time)
5. Frontend polls `GET /api/tasks/{id}/screenshot/status` until ready
6. Once ready, frontend displays the screenshot

## Backend Architecture

### Layers
```
routes (FastAPI routers) -> services (business logic) -> repositories (DB access)
```

### Structure
```
backend/
  db.py              - SQLAlchemy engine, session, Base
  models.py          - SQLAlchemy ORM models (Task, Annotation)
  schemas.py         - Pydantic request/response schemas
  settings.py        - App settings (viewport size, paths)
  repositories/
    tasks.py         - TaskRepository (CRUD for tasks table)
    annotations.py   - AnnotationRepository (CRUD for annotations table)
  services/
    common.py        - Shared helpers (get_task_or_404)
    tasks.py         - Task lifecycle logic (pure functions)
    annotations.py   - Annotation + scroll logic (pure functions)
    screenshots.py   - Screenshot status logic (pure functions)
  routes/
    tasks.py         - Task routes
    annotations.py   - Annotation routes
    screenshots.py   - Screenshot routes
  infra/
    screenshots.py   - Playwright screenshot utility (cookie handling, lazy loading, capture)
```

### Dependency Injection
- Repository instances are created per-request via FastAPI Depends with async session
- Service functions receive repository as parameter

## Frontend (Svelte)

### Structure
```
frontend/src/
  main.js              - App entry point
  app.css              - Global styles
  App.svelte           - Root component, simple router (list vs detail)
  lib/
    api.js             - API client (fetch wrapper)
    utils.js           - Status label/class helpers
    drawing.js         - Annotation drawing helpers (coordinate conversion, rect normalization, colors)
    TaskList.svelte    - Task list page with create/delete
    TaskDetail.svelte  - Orchestrator: loads task, manages polling, routes events between children
    StartForm.svelte   - "New task" start form (website, prompt, plan)
    ScreenshotViewer.svelte - Screenshot display, scroll offset scaling, rectangle drawing, annotation overlays
    ControlPanel.svelte     - Sidebar: task info, URL input, action buttons, annotations list
    ExplanationModal.svelte - Modal for annotation explanation text input
```

### Pages
1. **Task List** (`/`) - shows all tasks with status, start/delete buttons
2. **Task Detail** (`/task/{id}`) - annotation workspace

### Task Detail Layout
- Left 2/3: Screenshot viewer (ScreenshotViewer) with annotation overlays
- Right 1/3: Control panel (ControlPanel)
  - Task info (website, prompt, plan)
  - URL input + Download button (once per task)
  - Action buttons: Click, Scroll Up, Scroll Down
  - Scroll buttons disabled at top/bottom boundaries
  - Annotation list (step number, action type, explanation)
  - Complete button
- Modal (ExplanationModal) for explanation input after each action

### Screenshot Display
- The screenshot image is CSS-scaled to fit the panel width (`width: 100%`)
- A `displayScale` factor (`clientWidth / naturalWidth`) scales the container height and scroll `translateY` to match
- Scale updates on image load and window resize

## Tech Stack
- Backend: Python 3.12+, FastAPI, uvicorn, playwright, SQLAlchemy (async)
- Frontend: Svelte (vite)
- Storage: SQLite (via aiosqlite + SQLAlchemy async)
- Screenshots: saved as PNG files locally
