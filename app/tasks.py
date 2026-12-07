import asyncio
import logging
import time
from datetime import datetime
import httpx
from app.storage import update_task

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

task_queue: asyncio.Queue = asyncio.Queue()

async def send_callback(callback_url: str, payload: dict):
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(callback_url, json=payload)
            logger.info(f"Callback отправлен на {callback_url}, статус: {response.status_code}")
    except Exception as e:
        logger.error(f"Ошибка отправки callback на {callback_url}: {e}")

async def long_running_task(task_id: str, input_data: dict):
    callback_url = input_data.get("callback_url")
    start_time = datetime.now()
    logger.info(f"Задача {task_id} запущена в {start_time.strftime('%H:%M:%S')}. Данные: {input_data}")
    
    try:
        total_steps = 10
        for step in range(1, total_steps + 1):
            await asyncio.sleep(1)
            update_task(task_id, "running", {"progress": step, "total": total_steps})
            logger.info(f"Задача {task_id}: шаг {step}/{total_steps}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        result = {
            "output": f"Processed {input_data.get('name', 'unknown')}",
            "success": True,
            "duration_sec": round(duration, 2)
        }
        update_task(task_id, "completed", result)
        logger.info(f"Задача {task_id} завершена в {end_time.strftime('%H:%M:%S')} (время выполнения: {duration:.2f} сек)")
        
        if callback_url:
            await send_callback(callback_url, {"task_id": task_id, "status": "completed", "result": result})
    except Exception as e:
        end_time = datetime.now()
        logger.error(f"Задача {task_id} упала с ошибкой в {end_time.strftime('%H:%M:%S')}: {e}")
        error_data = {"error": str(e)}
        update_task(task_id, "error", error_data)
        if callback_url:
            await send_callback(callback_url, {"task_id": task_id, "status": "error", "result": error_data})

async def task_worker():
    logger.info("Фоновый воркер очереди запущен")
    while True:
        task_id, input_data = await task_queue.get()
        try:
            await long_running_task(task_id, input_data)
        finally:
            task_queue.task_done()

def sync_cpu_bound(data: dict) -> dict:
    logger.info(f"Запуск синхронного расчёта для {data}")
    time.sleep(3)
    res = {"computed": data.get("value", 0) * 2}
    logger.info(f"Синхронный расчёт завершён: {res}")
    return res
