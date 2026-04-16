from pydantic import BaseModel


class VideoInfoRequest(BaseModel):
    url: str


class FormatOption(BaseModel):
    format_id: str
    ext: str
    resolution: str | None = None
    filesize: int | None = None
    note: str = ""
    has_video: bool = True
    has_audio: bool = True


class VideoInfoResponse(BaseModel):
    title: str
    thumbnail: str | None = None
    duration: int | None = None
    formats: list[FormatOption]


class DownloadRequest(BaseModel):
    url: str
    format_id: str | None = None
    audio_only: bool = False


class TaskResponse(BaseModel):
    task_id: str
    status: str
    progress: float = 0.0
    title: str = ""
    filename: str | None = None
    error: str | None = None
    speed: str | None = None
    eta: str | None = None
