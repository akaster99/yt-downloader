"use client";

import { useEffect, useState, useCallback } from "react";
import { TaskEvent } from "@/lib/types";
import { fetchTasks, subscribeToTaskEvents } from "@/lib/api";
import TaskItem from "./TaskItem";

export default function TaskList() {
  const [tasks, setTasks] = useState<Map<string, TaskEvent>>(new Map());

  const loadTasks = useCallback(async () => {
    try {
      const list = await fetchTasks();
      setTasks(new Map(list.map((t) => [t.task_id, t])));
    } catch {
      // ignore initial load error
    }
  }, []);

  useEffect(() => {
    loadTasks();

    const es = subscribeToTaskEvents((event) => {
      setTasks((prev) => {
        const next = new Map(prev);
        next.set(event.task_id, event);
        return next;
      });
    });

    return () => es.close();
  }, [loadTasks]);

  const handleDelete = (taskId: string) => {
    setTasks((prev) => {
      const next = new Map(prev);
      next.delete(taskId);
      return next;
    });
  };

  const taskList = Array.from(tasks.values());

  if (taskList.length === 0) return null;

  return (
    <div className="space-y-3">
      <h2 className="text-lg font-semibold">다운로드 목록</h2>
      <div className="space-y-2">
        {taskList.map((task) => (
          <TaskItem key={task.task_id} task={task} onDelete={handleDelete} />
        ))}
      </div>
    </div>
  );
}
