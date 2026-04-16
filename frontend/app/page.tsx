"use client";

import { useState } from "react";
import UrlInput from "@/components/UrlInput";
import FormatSelector from "@/components/FormatSelector";
import TaskList from "@/components/TaskList";
import { VideoInfo } from "@/lib/types";

export default function Home() {
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [videoInfo, setVideoInfo] = useState<VideoInfo | null>(null);

  const handleInfoFetched = (url: string, info: VideoInfo) => {
    setVideoUrl(url);
    setVideoInfo(info);
  };

  const handleDownloadStarted = () => {
    setVideoUrl(null);
    setVideoInfo(null);
  };

  return (
    <main className="max-w-2xl mx-auto px-4 py-10 space-y-8">
      <h1 className="text-3xl font-bold text-center">YT Downloader</h1>

      <UrlInput onInfoFetched={handleInfoFetched} />

      {videoUrl && videoInfo && (
        <FormatSelector
          url={videoUrl}
          info={videoInfo}
          onDownloadStarted={handleDownloadStarted}
        />
      )}

      <TaskList />
    </main>
  );
}
