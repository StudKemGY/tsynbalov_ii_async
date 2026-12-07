from fastapi import APIRouter, HTTPException, BackgroundTasks
import asyncio
import time
from app.storage import create_task, get_task
from app.tasks import long_running_task, sync_cpu_bound

router = APIRouter()

# --- Задание 2: Фоновая отправка email ---
def send_email(email: str, message: str):
    time.sleep(2)
    print(f"Email sent to {email}: {message}")

@router.post("/notify/email", tags=["notifications"])
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}

# --- Задание 3: Длительные задачи с polling ---
@router.post("/tasks/process", tags=["long tasks"])
async def start_processing(input_data: dict, background_tasks: BackgroundTasks):
    task_id = create_task()
    background_tasks.add_task(long_running_task, task_id, input_data)
    return {"task_id": task_id}

@router.get("/tasks/{task_id}", tags=["long tasks"])
async def get_task_status(task_id: str):
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

# --- Задание 4: Запуск синхронного кода через asyncio.to_thread ---
@router.post("/tasks/compute", tags=["long tasks"])
async def compute_sync(data: dict):
    result = await asyncio.to_thread(sync_cpu_bound, data)
    return result
