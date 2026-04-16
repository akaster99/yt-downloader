from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.models.schemas import (
    DownloadRequest,
    FormatOption,
    TaskResponse,
    VideoInfoRequest,
    VideoInfoResponse,
)
from app.services.task_manager import task_manager
from app.services.ytdlp_service import extract_info

router = APIRouter(prefix="/api")


@router.post("/info", response_model=VideoInfoResponse)
async def get_video_info(req: VideoInfoRequest):
    try:
        info = extract_info(req.url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    formats = []
    for f in info.get("formats", []):
        if f.get("format_note") == "storyboard":
            continue
        vcodec = f.get("vcodec", "none")
        acodec = f.get("acodec", "none")
        has_video = vcodec != "none" and vcodec is not None
        has_audio = acodec != "none" and acodec is not None

        resolution = f.get("resolution") or (
            f"{f.get('width', '?')}x{f.get('height', '?')}" if f.get("width") else None
        )
        note_parts = []
        if f.get("format_note"):
            note_parts.append(f["format_note"])
        if f.get("ext"):
            note_parts.append(f["ext"])
        if has_video and not has_audio:
            note_parts.append("video only")
        elif has_audio and not has_video:
            note_parts.append("audio only")

        formats.append(
            FormatOption(
                format_id=f["format_id"],
                ext=f.get("ext", ""),
                resolution=resolution if has_video else None,
                filesize=f.get("filesize") or f.get("filesize_approx"),
                note=" | ".join(note_parts),
                has_video=has_video,
                has_audio=has_audio,
            )
        )

    # Filter to only show video formats (user picks video, we auto-merge best audio)
    video_formats = [f for f in formats if f.has_video]

    return VideoInfoResponse(
        title=info.get("title", ""),
        thumbnail=info.get("thumbnail"),
        duration=info.get("duration"),
        formats=video_formats,
    )


@router.post("/download", response_model=TaskResponse)
async def start_download(req: DownloadRequest):
    task = task_manager.submit(
        url=req.url, format_id=req.format_id, audio_only=req.audio_only
    )
    return TaskResponse(
        task_id=task.task_id,
        status=task.status,
        progress=task.progress,
        title=task.title,
    )


@router.get("/files/{task_id}")
async def download_file(task_id: str):
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "done" or not task.filepath:
        raise HTTPException(status_code=400, detail="File not ready")

    filepath = Path(task.filepath)
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=str(filepath),
        filename=task.filename,
        media_type="application/octet-stream",
    )
