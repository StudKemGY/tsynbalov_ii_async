import json
import logging
from typing import Any
from uuid import uuid4
import redis
from app.config import settings

logger = logging.getLogger(__name__)

# Резервное хранилище в памяти, если Redis локально не запущен
tasks_storage: dict[str, dict[str, Any]] = {}

try:
    redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    redis_client.ping()
    USE_REDIS = True
    logger.info("Подключено хранилище Redis")
except Exception:
    redis_client = None
    USE_REDIS = False
    logger.warning("Redis недоступен, используется хранилище в памяти (in-memory)")

def create_task() -> str:
    task_id = str(uuid4())
    data = {"status": "pending", "result": None}
    if USE_REDIS and redis_client:
        redis_client.set(f"task:{task_id}", json.dumps(data), ex=3600)
    else:
        tasks_storage[task_id] = data
    return task_id

def update_task(task_id: str, status: str, result: Any = None):
    task = get_task(task_id)
    if task is not None:
        task["status"] = status
        if result is not None:
            task["result"] = result
        if USE_REDIS and redis_client:
            redis_client.set(f"task:{task_id}", json.dumps(task), ex=3600)
        else:
            tasks_storage[task_id] = task

def get_task(task_id: str):
    if USE_REDIS and redis_client:
        raw = redis_client.get(f"task:{task_id}")
        return json.loads(raw) if raw else None
    return tasks_storage.get(task_id)
