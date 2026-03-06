# Web Browser Annotation Tool

A web app for annotating web pages to teach AI models to browse websites like humans. Users create tasks, download full-page screenshots, and annotate them with click and scroll actions.

## Quick Start

### Prerequisites

- [uv](https://docs.astral.sh/uv/)
- Node.js 18+

### Backend

```bash
uv sync
uv run playwright install chromium
uv run python main.py
```

The API server starts at `http://localhost:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The dev server starts at `http://localhost:5173` and proxies `/api` and `/screenshots` to the backend.

## How It Works

1. **Create a task** from the task list
2. **Start the task** by filling in the website description, prompt, and plan
3. **Enter a URL** and click Download — a full-page screenshot is taken with Playwright
4. **Annotate** the screenshot with click regions (draw rectangles) or scroll actions
5. Each annotation gets a step number, color, and explanation
6. **Complete the task** when done

## Project Structure

```text
main.py                    - FastAPI app entry point
backend/
  models.py                - SQLAlchemy models (Task, Annotation)
  schemas.py               - Pydantic request/response schemas
  settings.py              - App settings (viewport size, paths)
  db.py                    - Database engine and session
  repositories/            - Data access layer
  services/                - Business logic (pure functions)
  routes/                  - API endpoints
  infra/                   - External integrations (Playwright)
frontend/src/
  App.svelte               - Root component
  lib/
    api.js                 - API client
    drawing.js             - Annotation drawing helpers
    TaskList.svelte        - Task list page
    TaskDetail.svelte      - Task detail orchestrator
    StartForm.svelte       - Task start form
    ScreenshotViewer.svelte - Screenshot display and drawing
    ControlPanel.svelte    - Sidebar controls and annotations
    ExplanationModal.svelte - Annotation explanation modal
```

## Data Storage

- **Database**: SQLite at `data.db` in the project root (created automatically on first run)
- **Screenshots**: saved as PNG files in the `screenshots/` directory

Both are gitignored and safe to delete to reset the app.

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy (async), aiosqlite, Playwright
- **Frontend**: Svelte 5, Vite
- **Storage**: SQLite, local PNG files
