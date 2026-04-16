"use client";

import { useState } from "react";
import { VideoInfo, FormatOption } from "@/lib/types";
import { startDownload } from "@/lib/api";

interface Props {
  url: string;
  info: VideoInfo;
  onDownloadStarted: () => void;
}

function formatFilesize(bytes: number | null): string {
  if (!bytes) return "?";
  if (bytes >= 1_000_000_000) return `${(bytes / 1_000_000_000).toFixed(1)} GB`;
  if (bytes >= 1_000_000) return `${(bytes / 1_000_000).toFixed(1)} MB`;
  return `${(bytes / 1_000).toFixed(0)} KB`;
}

function formatDuration(seconds: number | null): string {
  if (!seconds) return "";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  return `${m}:${String(s).padStart(2, "0")}`;
}

export default function FormatSelector({ url, info, onDownloadStarted }: Props) {
  const [selectedFormat, setSelectedFormat] = useState<string | null>(null);
  const [audioOnly, setAudioOnly] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleDownload = async () => {
    setLoading(true);
    setError(null);
    try {
      await startDownload(url, audioOnly ? null : selectedFormat, audioOnly);
      onDownloadStarted();
    } catch (err) {
      setError(err instanceof Error ? err.message : "다운로드 시작 실패");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-xl bg-gray-800/50 border border-gray-700 p-5 space-y-4">
      <div className="flex gap-4 items-start">
        {info.thumbnail && (
          <img
            src={info.thumbnail}
            alt={info.title}
            className="w-40 rounded-lg flex-shrink-0"
          />
        )}
        <div className="min-w-0">
          <h2 className="text-lg font-semibold truncate">{info.title}</h2>
          {info.duration && (
            <p className="text-gray-400 text-sm mt-1">{formatDuration(info.duration)}</p>
          )}
        </div>
      </div>

      <div className="flex items-center gap-3">
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            checked={audioOnly}
            onChange={(e) => setAudioOnly(e.target.checked)}
            className="w-4 h-4 rounded bg-gray-700 border-gray-600 text-blue-500 focus:ring-blue-500"
          />
          <span className="text-sm">MP3 오디오만 추출</span>
        </label>
      </div>

      {!audioOnly && (
        <div className="space-y-2">
          <label className="text-sm text-gray-400">화질 선택</label>
          <div className="max-h-48 overflow-y-auto space-y-1">
            {info.formats.map((f) => (
              <label
                key={f.format_id}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg cursor-pointer transition-colors ${
                  selectedFormat === f.format_id
                    ? "bg-blue-600/20 border border-blue-500/50"
                    : "hover:bg-gray-700/50 border border-transparent"
                }`}
              >
                <input
                  type="radio"
                  name="format"
                  value={f.format_id}
                  checked={selectedFormat === f.format_id}
                  onChange={() => setSelectedFormat(f.format_id)}
                  className="w-4 h-4 text-blue-500 bg-gray-700 border-gray-600 focus:ring-blue-500"
                />
                <span className="text-sm flex-1">{f.note}</span>
                {f.resolution && (
                  <span className="text-xs text-gray-400">{f.resolution}</span>
                )}
                <span className="text-xs text-gray-500">
                  {formatFilesize(f.filesize)}
                </span>
              </label>
            ))}
          </div>
        </div>
      )}

      <button
        onClick={handleDownload}
        disabled={loading || (!audioOnly && !selectedFormat)}
        className="w-full rounded-lg bg-green-600 px-4 py-3 font-medium text-white hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        {loading ? "요청 중..." : audioOnly ? "MP3 다운로드" : "다운로드 시작"}
      </button>

      {error && <p className="text-red-400 text-sm">{error}</p>}
    </div>
  );
}
