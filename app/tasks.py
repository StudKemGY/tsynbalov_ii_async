import asyncio
import time
from app.storage import update_task

# Очередь задач для последовательной обработки
task_queue: asyncio.Queue = asyncio.Queue()

async def long_running_task(task_id: str, input_data: dict):
    try:
        total_steps = 10
        for step in range(1, total_steps + 1):
            await asyncio.sleep(1)
            update_task(task_id, "running", {"progress": step, "total": total_steps})
        
        result = {"output": f"Processed {input_data.get('name', 'unknown')}", "success": True}
        update_task(task_id, "completed", result)
    except Exception as e:
        update_task(task_id, "error", {"error": str(e)})

async def task_worker():
    """Фоновый воркер, который берет задачи из очереди и выполняет их по одной."""
    while True:
        task_id, input_data = await task_queue.get()
        try:
            await long_running_task(task_id, input_data)
        finally:
            task_queue.task_done()

def sync_cpu_bound(data: dict) -> dict:
    time.sleep(3)
    return {"computed": data.get("value", 0) * 2}
