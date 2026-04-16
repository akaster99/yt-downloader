import asyncio
import shutil
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CLEANUP_INTERVAL_SECONDS, DOWNLOAD_DIR, FILE_TTL_SECONDS
from app.routers import download, tasks
from app.services.task_manager import task_manager


async def periodic_cleanup():
    while True:
        await asyncio.sleep(CLEANUP_INTERVAL_SECONDS)
        now = time.time()
        expired = [
            tid
            for tid, t in task_manager.tasks.items()
            if t.status in ("done", "error") and (now - t.created_at) > FILE_TTL_SECONDS
        ]
        for tid in expired:
            task_manager.delete_task(tid)

        # Clean up orphaned directories
        if DOWNLOAD_DIR.exists():
            for d in DOWNLOAD_DIR.iterdir():
                if d.is_dir() and d.name not in task_manager.tasks:
                    shutil.rmtree(d, ignore_errors=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task_manager.set_loop(asyncio.get_running_loop())
    cleanup_task = asyncio.create_task(periodic_cleanup())
    yield
    cleanup_task.cancel()
    task_manager.executor.shutdown(wait=False)


app = FastAPI(title="YT Downloader", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(download.router)
app.include_router(tasks.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
