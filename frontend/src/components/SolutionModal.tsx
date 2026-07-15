"use client";

import Editor from "@monaco-editor/react";

interface SolutionModalProps {
  stageTitle: string;
  code: string | null; // null이면 로딩 중
  error: string | null;
  onClose: () => void;
  onApply: () => void;
}

export default function SolutionModal({
  stageTitle,
  code,
  error,
  onClose,
  onApply,
}: SolutionModalProps) {
  return (
    <div
      className="absolute inset-0 z-10 flex items-center justify-center bg-black/60 p-6"
      onClick={onClose}
    >
      <div
        className="flex h-full max-h-[600px] w-full max-w-3xl flex-col overflow-hidden rounded-lg border border-zinc-700 bg-[#1e1e1e] shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex shrink-0 items-center justify-between border-b border-zinc-700 px-4 py-3">
          <div>
            <h2 className="text-sm font-semibold text-zinc-100">
              🔑 {stageTitle} — 정답 코드
            </h2>
            <p className="mt-0.5 text-xs text-zinc-500">
              직접 풀어본 뒤 참고용으로 확인하는 것을 권장합니다.
            </p>
          </div>
          <button
            onClick={onClose}
            className="rounded px-2 py-1 text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200"
            aria-label="닫기"
          >
            ✕
          </button>
        </div>

        <div className="min-h-0 flex-1">
          {error ? (
            <p className="p-4 text-sm text-red-400">{error}</p>
          ) : code === null ? (
            <div className="flex h-full items-center justify-center text-sm text-zinc-500">
              정답을 불러오는 중...
            </div>
          ) : (
            <Editor
              defaultLanguage="python"
              theme="vs-dark"
              value={code}
              options={{
                readOnly: true,
                fontSize: 13,
                minimap: { enabled: false },
                scrollBeyondLastLine: false,
                padding: { top: 12 },
              }}
            />
          )}
        </div>

        {code !== null && !error && (
          <div className="flex shrink-0 justify-end gap-2 border-t border-zinc-700 px-4 py-3">
            <button
              onClick={onClose}
              className="rounded px-3 py-1.5 text-xs font-medium text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200"
            >
              닫기
            </button>
            <button
              onClick={onApply}
              className="rounded bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-500"
            >
              에디터에 붙여넣기
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
