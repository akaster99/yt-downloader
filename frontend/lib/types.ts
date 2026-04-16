export interface FormatOption {
  format_id: string;
  ext: string;
  resolution: string | null;
  filesize: number | null;
  note: string;
  has_video: boolean;
  has_audio: boolean;
}

export interface VideoInfo {
  title: string;
  thumbnail: string | null;
  duration: number | null;
  formats: FormatOption[];
}

export interface TaskEvent {
  task_id: string;
  status: string;
  progress: number;
  title: string;
  filename: string | null;
  error: string | null;
  speed: string | null;
  eta: string | null;
}
