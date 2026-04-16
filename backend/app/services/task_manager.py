import asyncio
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from app.config import MAX_WORKERS
from app.services.ytdlp_service import download_video, extract_info


@dataclass
class TaskState:
    task_id: str
    url: str
    status: str = "pending"
    progress: float = 0.0
    title: str = ""
    filename: str | None = None
    filepath: str | None = None
    error: str | None = None
    speed: str | None = None
    eta: str | None = None
    created_at: float = field(default_factory=time.time)


class TaskManager:
    def __init__(self):
        self.tasks: dict[str, TaskState] = {}
        self.executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)
        self.subscribers: list[asyncio.Queue] = []
        self._loop: asyncio.AbstractEventLoop | None = None

    def set_loop(self, loop: asyncio.AbstractEventLoop):
        self._loop = loop

    def subscribe(self) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self.subscribers.append(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue):
        if queue in self.subscribers:
            self.subscribers.remove(queue)

    def _broadcast(self, task: TaskState):
        event = {
            "task_id": task.task_id,
            "status": task.status,
            "progress": task.progress,
            "title": task.title,
            "filename": task.filename,
            "error": task.error,
            "speed": task.speed,
            "eta": task.eta,
        }
        for queue in self.subscribers:
            if self._loop:
                asyncio.run_coroutine_threadsafe(queue.put(event), self._loop)

    def submit(
        self, url: str, format_id: str | None, audio_only: bool
    ) -> TaskState:
        task_id = uuid.uuid4().hex[:8]
        task = TaskState(task_id=task_id, url=url)
        self.tasks[task_id] = task

        # Extract title first
        try:
            info = extract_info(url)
            task.title = info.get("title", "Unknown")
        except Exception:
            task.title = "Unknown"

        task.status = "downloading"
        self._broadcast(task)

        self.executor.submit(self._run_download, task, format_id, audio_only)
        return task

    def _progress_hook(self, task: TaskState, d: dict):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            if total > 0:
                task.progress = (downloaded / total) * 100
            speed = d.get("speed")
            if speed:
                if speed >= 1_000_000:
                    task.speed = f"{speed / 1_000_000:.1f} MB/s"
                else:
                    task.speed = f"{speed / 1_000:.1f} KB/s"
            eta = d.get("eta")
            if eta is not None:
                task.eta = f"{eta}s"
            self._broadcast(task)
        elif d["status"] == "finished":
            task.progress = 100
            task.status = "processing"
            self._broadcast(task)

    def _postprocessor_hook(self, task: TaskState, d: dict):
        if d["status"] == "finished":
            filepath = d.get("info_dict", {}).get("filepath")
            if filepath:
                task.filepath = filepath
                task.filename = Path(filepath).name

    def _run_download(
        self, task: TaskState, format_id: str | None, audio_only: bool
    ):
        try:
            filepath = download_video(
                url=task.url,
                format_id=format_id,
                audio_only=audio_only,
                task_id=task.task_id,
                progress_callback=lambda d: self._progress_hook(task, d),
                postprocessor_callback=lambda d: self._postprocessor_hook(task, d),
            )
            if not task.filepath:
                task.filepath = filepath
                task.filename = Path(filepath).name
            task.status = "done"
            task.progress = 100
        except Exception as e:
            task.status = "error"
            task.error = str(e)
        self._broadcast(task)

    def get_task(self, task_id: str) -> TaskState | None:
        return self.tasks.get(task_id)

    def get_all_tasks(self) -> list[TaskState]:
        return sorted(self.tasks.values(), key=lambda t: t.created_at, reverse=True)

    def delete_task(self, task_id: str) -> bool:
        task = self.tasks.pop(task_id, None)
        if task and task.filepath:
            path = Path(task.filepath)
            if path.exists():
                path.unlink()
            parent = path.parent
            if parent.exists() and not any(parent.iterdir()):
                parent.rmdir()
        return task is not None


task_manager = TaskManager()
