import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.routers import tasks_router, websocket_router
from app.tasks import task_worker

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Запускаем фонового воркера при старте приложения
    worker_task = asyncio.create_task(task_worker())
    yield
    # Останавливаем воркера при выключении
    worker_task.cancel()

app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.include_router(tasks_router)
app.include_router(websocket_router)

@app.get("/")
async def root():
    return {"message": "Hello, Async FastAPI!"}
