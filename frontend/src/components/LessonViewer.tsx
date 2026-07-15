"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { CourseDetail } from "@/hooks/useCurriculum";

interface LessonViewerProps {
  course: CourseDetail | null;
  loadError: string | null;
  activeStage: number; // 0 = 소개
  passedStages: Set<number>;
  onSelectStage: (stageId: number) => void;
}

export default function LessonViewer({
  course,
  loadError,
  activeStage,
  passedStages,
  onSelectStage,
}: LessonViewerProps) {
  const markdown =
    activeStage === 0
      ? course?.intro
      : course?.stages.find((s) => s.id === activeStage)?.lesson;

  return (
    <div className="flex h-full flex-col bg-zinc-900">
      {/* 단계 탭 */}
      <div className="flex h-10 shrink-0 items-center gap-1 overflow-x-auto border-b border-zinc-700 px-3">
        <StageTab
          label="소개"
          active={activeStage === 0}
          onClick={() => onSelectStage(0)}
        />
        {course?.stages.map((stage) => (
          <StageTab
            key={stage.id}
            label={`${stage.id}단계${passedStages.has(stage.id) ? " ✓" : ""}`}
            title={stage.title}
            active={activeStage === stage.id}
            passed={passedStages.has(stage.id)}
            onClick={() => onSelectStage(stage.id)}
          />
        ))}
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5">
        {loadError ? (
          <p className="rounded border border-red-800 bg-red-950/50 p-4 text-sm text-red-300">
            {loadError}
          </p>
        ) : markdown ? (
          <article className="prose-lesson">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{markdown}</ReactMarkdown>
          </article>
        ) : (
          <p className="text-sm text-zinc-500">커리큘럼을 불러오는 중...</p>
        )}
      </div>
    </div>
  );
}

function StageTab({
  label,
  title,
  active,
  passed,
  onClick,
}: {
  label: string;
  title?: string;
  active: boolean;
  passed?: boolean;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      title={title}
      className={`shrink-0 rounded-md px-3 py-1 text-xs font-medium transition-colors ${
        active
          ? "bg-emerald-600 text-white"
          : passed
            ? "text-emerald-400 hover:bg-zinc-800"
            : "text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200"
      }`}
    >
      {label}
    </button>
  );
}
