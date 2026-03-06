import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.db import init_db
from backend.routes.tasks import router as tasks_router
from backend.routes.annotations import router as annotations_router
from backend.routes.screenshots import router as screenshots_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks_router)
app.include_router(annotations_router)
app.include_router(screenshots_router)
app.mount("/screenshots", StaticFiles(directory="screenshots"), name="screenshots")


@app.on_event("startup")
async def startup():
    await init_db()


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
