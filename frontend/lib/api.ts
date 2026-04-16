import { VideoInfo, TaskEvent } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchVideoInfo(url: string): Promise<VideoInfo> {
  const res = await fetch(`${API_BASE}/api/info`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "요청 실패" }));
    throw new Error(err.detail || "영상 정보를 가져올 수 없습니다");
  }
  return res.json();
}

export async function startDownload(
  url: string,
  formatId: string | null,
  audioOnly: boolean
): Promise<TaskEvent> {
  const res = await fetch(`${API_BASE}/api/download`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      url,
      format_id: formatId,
      audio_only: audioOnly,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "요청 실패" }));
    throw new Error(err.detail || "다운로드 시작 실패");
  }
  return res.json();
}

export async function fetchTasks(): Promise<TaskEvent[]> {
  const res = await fetch(`${API_BASE}/api/tasks`);
  if (!res.ok) throw new Error("태스크 목록 조회 실패");
  return res.json();
}

export async function deleteTask(taskId: string): Promise<void> {
  await fetch(`${API_BASE}/api/tasks/${taskId}`, { method: "DELETE" });
}

export function getFileUrl(taskId: string): string {
  return `${API_BASE}/api/files/${taskId}`;
}

export function subscribeToTaskEvents(
  onEvent: (event: TaskEvent) => void
): EventSource {
  const es = new EventSource(`${API_BASE}/api/tasks/events`);
  es.onmessage = (e) => {
    onEvent(JSON.parse(e.data));
  };
  return es;
}
