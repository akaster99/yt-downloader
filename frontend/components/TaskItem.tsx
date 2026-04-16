"use client";

import { TaskEvent } from "@/lib/types";
import { getFileUrl, deleteTask } from "@/lib/api";

interface Props {
  task: TaskEvent;
  onDelete: (taskId: string) => void;
}

const STATUS_LABELS: Record<string, string> = {
  pending: "대기 중",
  downloading: "다운로드 중",
  processing: "변환 중",
  done: "완료",
  error: "오류",
};

const STATUS_COLORS: Record<string, string> = {
  pending: "text-gray-400",
  downloading: "text-blue-400",
  processing: "text-yellow-400",
  done: "text-green-400",
  error: "text-red-400",
};

export default function TaskItem({ task, onDelete }: Props) {
  const handleDelete = async () => {
    await deleteTask(task.task_id);
    onDelete(task.task_id);
  };

  return (
    <div className="rounded-lg bg-gray-800/50 border border-gray-700 p-4 space-y-2">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <p className="font-medium truncate">{task.title || "로딩 중..."}</p>
          <p className={`text-sm ${STATUS_COLORS[task.status] || "text-gray-400"}`}>
            {STATUS_LABELS[task.status] || task.status}
            {task.speed && ` \u00b7 ${task.speed}`}
            {task.eta && ` \u00b7 ${task.eta} 남음`}
          </p>
        </div>
        <div className="flex items-center gap-2 flex-shrink-0">
          {task.status === "done" && (
            <a
              href={getFileUrl(task.task_id)}
              className="rounded-lg bg-green-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-green-700 transition-colors"
            >
              저장
            </a>
          )}
          <button
            onClick={handleDelete}
            className="rounded-lg bg-gray-700 px-3 py-1.5 text-sm text-gray-300 hover:bg-gray-600 transition-colors"
          >
            삭제
          </button>
        </div>
      </div>

      {(task.status === "downloading" || task.status === "processing") && (
        <div className="w-full bg-gray-700 rounded-full h-2 overflow-hidden">
          <div
            className={`h-full rounded-full transition-all duration-300 ${
              task.status === "processing" ? "bg-yellow-500 animate-pulse" : "bg-blue-500"
            }`}
            style={{ width: `${Math.min(task.progress, 100)}%` }}
          />
        </div>
      )}

      {task.error && (
        <p className="text-red-400 text-sm">{task.error}</p>
      )}
    </div>
  );
}
