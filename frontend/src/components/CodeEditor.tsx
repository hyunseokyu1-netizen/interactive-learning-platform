"use client";

import Editor from "@monaco-editor/react";
import type { RunnerStatus } from "@/hooks/useCodeRunner";

const STATUS_LABEL: Record<RunnerStatus, { text: string; color: string }> = {
  connecting: { text: "연결 중...", color: "bg-yellow-500" },
  connected: { text: "샌드박스 연결됨", color: "bg-emerald-500" },
  running: { text: "실행 중", color: "bg-sky-400 animate-pulse" },
  disconnected: { text: "연결 끊김", color: "bg-red-500" },
};

interface CodeEditorProps {
  code: string;
  onChange: (code: string) => void;
  status: RunnerStatus;
  fileLabel: string;
  canGrade: boolean;
  showDeploy: boolean;
  hasSolution: boolean;
  onRun: () => void;
  onGrade: () => void;
  onBuild: () => void;
  onVerify: () => void;
  onStop: () => void;
  onShowSolution: () => void;
}

export default function CodeEditor({
  code,
  onChange,
  status,
  fileLabel,
  canGrade,
  showDeploy,
  hasSolution,
  onRun,
  onGrade,
  onBuild,
  onVerify,
  onStop,
  onShowSolution,
}: CodeEditorProps) {
  const running = status === "running";
  const idle = status === "connected";
  const statusInfo = STATUS_LABEL[status];

  return (
    <div className="flex h-full flex-col bg-[#1e1e1e]">
      <div className="flex h-10 shrink-0 items-center justify-between border-b border-zinc-700 px-4">
        <span className="text-sm font-medium text-zinc-300">
          {fileLabel}
          <span className="ml-2 text-xs text-zinc-500">Python · PyTorch</span>
        </span>
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5 text-xs text-zinc-400">
            <span className={`h-2 w-2 rounded-full ${statusInfo.color}`} />
            {statusInfo.text}
          </span>
          {running ? (
            <button
              onClick={onStop}
              className="rounded bg-red-600 px-3 py-1 text-xs font-semibold text-white transition-colors hover:bg-red-500"
            >
              ■ 중지
            </button>
          ) : (
            <>
              <button
                onClick={onRun}
                disabled={!idle}
                className="rounded bg-emerald-600 px-3 py-1 text-xs font-semibold text-white transition-colors hover:bg-emerald-500 disabled:cursor-not-allowed disabled:bg-zinc-700 disabled:text-zinc-500"
              >
                ▶ 실행
              </button>
              {canGrade && (
                <button
                  onClick={onGrade}
                  disabled={!idle}
                  className="rounded bg-sky-600 px-3 py-1 text-xs font-semibold text-white transition-colors hover:bg-sky-500 disabled:cursor-not-allowed disabled:bg-zinc-700 disabled:text-zinc-500"
                >
                  ✓ 채점
                </button>
              )}
              {showDeploy && (
                <>
                  <button
                    onClick={onBuild}
                    disabled={!idle}
                    className="rounded bg-indigo-600 px-3 py-1 text-xs font-semibold text-white transition-colors hover:bg-indigo-500 disabled:cursor-not-allowed disabled:bg-zinc-700 disabled:text-zinc-500"
                  >
                    🐳 빌드
                  </button>
                  <button
                    onClick={onVerify}
                    disabled={!idle}
                    className="rounded bg-amber-600 px-3 py-1 text-xs font-semibold text-white transition-colors hover:bg-amber-500 disabled:cursor-not-allowed disabled:bg-zinc-700 disabled:text-zinc-500"
                  >
                    🔍 배포 검증
                  </button>
                </>
              )}
              {hasSolution && (
                <button
                  onClick={onShowSolution}
                  className="rounded border border-zinc-600 px-3 py-1 text-xs font-semibold text-zinc-300 transition-colors hover:bg-zinc-700"
                >
                  🔑 정답보기
                </button>
              )}
            </>
          )}
        </div>
      </div>
      <div className="relative min-h-0 flex-1">
        <Editor
          defaultLanguage="python"
          theme="vs-dark"
          path={fileLabel}
          value={code}
          onChange={(value) => onChange(value ?? "")}
          options={{
            fontSize: 14,
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            automaticLayout: true,
            padding: { top: 12 },
            tabSize: 4,
          }}
          loading={
            <div className="flex h-full items-center justify-center text-sm text-zinc-500">
              에디터 로딩 중...
            </div>
          }
        />
      </div>
    </div>
  );
}
