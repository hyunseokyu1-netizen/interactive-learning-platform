"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { Group, Panel, Separator } from "react-resizable-panels";
import LessonViewer from "./LessonViewer";
import CodeEditor from "./CodeEditor";
import SolutionModal from "./SolutionModal";
import TerminalPane, { TerminalHandle } from "./TerminalPane";
import { useCodeRunner } from "@/hooks/useCodeRunner";
import {
  useCourse,
  fetchSolution,
  loadProgress,
  saveStagePassed,
} from "@/hooks/useCurriculum";

const INTRO_CODE = `import torch

# 자유 실습장입니다. 무엇이든 실행해 보세요!
x = torch.rand(3, 3)
print(x)
print(f"Shape: {x.shape}")
`;

const HEADER_BY_MODE = {
  run: "\r\n\x1b[36m── 코드 실행 시작 ──\x1b[0m\r\n",
  grade: "\r\n\x1b[35m── 채점 시작 ──\x1b[0m\r\n",
  build: "\r\n\x1b[34m── 이미지 빌드 시작 ──\x1b[0m\r\n",
} as const;

export default function Workspace({ courseId }: { courseId: string }) {
  const terminalRef = useRef<TerminalHandle>(null);
  const { course, error: courseError } = useCourse(courseId);

  const [activeStage, setActiveStage] = useState(0); // 0 = 소개
  const [codeByStage, setCodeByStage] = useState<Record<number, string>>({});
  const [passedStages, setPassedStages] = useState<Set<number>>(new Set());
  const [solution, setSolution] = useState<{
    stage: number;
    code: string | null;
    error: string | null;
  } | null>(null);

  useEffect(() => {
    setPassedStages(new Set(loadProgress()[courseId] ?? []));
  }, [courseId]);

  const stage = course?.stages.find((s) => s.id === activeStage);
  const starterCode = activeStage === 0 ? INTRO_CODE : (stage?.starterCode ?? "");
  const code = codeByStage[activeStage] ?? starterCode;
  const canGrade = activeStage > 0 && (stage?.gradable ?? false);
  const showDeploy = courseId === "mlops" && activeStage === 5;

  const handleShowSolution = () => {
    setSolution({ stage: activeStage, code: null, error: null });
    fetchSolution(courseId, activeStage)
      .then((code) => setSolution({ stage: activeStage, code, error: null }))
      .catch((e) =>
        setSolution({
          stage: activeStage,
          code: null,
          error: `정답을 불러오지 못했습니다 (${e.message}).`,
        }),
      );
  };

  const applySolution = () => {
    if (solution?.code == null) return;
    setCodeByStage((prev) => ({ ...prev, [solution.stage]: solution.code! }));
    setSolution(null);
  };

  const { status, run, grade, build, stop } = useCodeRunner({
    onStart: (mode) => {
      const t = terminalRef.current;
      t?.setInputEnabled(false);
      t?.write(HEADER_BY_MODE[mode]);
    },
    onOutput: (stream, data) => {
      const t = terminalRef.current;
      if (stream === "stderr") {
        t?.write(`\x1b[31m${data}\x1b[0m`);
      } else {
        t?.write(data);
      }
    },
    onExit: ({ exitCode, durationMs, timedOut }) => {
      const t = terminalRef.current;
      const summary = timedOut
        ? `\x1b[31m⏱ 시간 초과로 강제 종료됨 (제한 60초)\x1b[0m`
        : exitCode === 0
          ? `\x1b[32m✔ 정상 종료 (${(durationMs / 1000).toFixed(2)}초)\x1b[0m`
          : `\x1b[31m✘ 종료 코드 ${exitCode} (${(durationMs / 1000).toFixed(2)}초)\x1b[0m`;
      t?.write(`\x1b[36m── 실행 종료 ──\x1b[0m ${summary}\r\n`);
      t?.prompt();
      t?.setInputEnabled(true);
    },
    onGradeResult: ({ stage, passed, feedback }) => {
      const t = terminalRef.current;
      if (passed) {
        setPassedStages((prev) => new Set(prev).add(stage));
        saveStagePassed(courseId, stage);
        t?.write(`\r\n\x1b[1;32m🎉 ${stage}단계 통과!\x1b[0m\r\n`);
      } else {
        t?.write(`\r\n\x1b[1;31m✘ ${stage}단계 불합격\x1b[0m\r\n`);
      }
      for (const line of feedback) {
        t?.write(`  \x1b[${passed ? "32" : "33"}m${line}\x1b[0m\r\n`);
      }
      t?.prompt();
      t?.setInputEnabled(true);
    },
    onBuildResult: (ok, message) => {
      const t = terminalRef.current;
      t?.write(
        ok
          ? "\r\n\x1b[1;32m🐳 이미지 빌드·주입 완료! K8s 터미널에서 배포를 진행하세요.\x1b[0m\r\n"
          : `\r\n\x1b[1;31m✘ 빌드 실패: ${message}\x1b[0m\r\n`,
      );
      t?.prompt();
      t?.setInputEnabled(true);
    },
    onError: (message) => {
      const t = terminalRef.current;
      t?.write(`\r\n\x1b[31m[오류] ${message}\x1b[0m\r\n`);
      t?.prompt();
      t?.setInputEnabled(true);
    },
  });

  const verifyDeployment = async () => {
    const t = terminalRef.current;
    t?.write("\r\n\x1b[34m── 배포 검증 ──\x1b[0m\r\n");
    try {
      const res = await fetch(
        `${process.env.NEXT_PUBLIC_BACKEND_HTTP_URL ?? "http://localhost:8000"}/api/devops/verify`,
        { method: "POST" },
      );
      const result: {
        ok: boolean;
        checks: { label: string; ok: boolean; detail?: string }[];
      } = await res.json();
      for (const check of result.checks) {
        t?.write(
          check.ok
            ? `  \x1b[32m✔ ${check.label}\x1b[0m${check.detail ? ` \x1b[90m${check.detail}\x1b[0m` : ""}\r\n`
            : `  \x1b[31m✘ ${check.label}\x1b[0m${check.detail ? `\r\n    \x1b[33m${check.detail}\x1b[0m` : ""}\r\n`,
        );
      }
      t?.write(
        result.ok
          ? "\r\n\x1b[1;32m🎉 MLOps 파이프라인 완주를 축하합니다!\x1b[0m\r\n"
          : "\r\n\x1b[33m아직 통과하지 못한 항목이 있습니다. 지문을 참고해 다시 시도하세요.\x1b[0m\r\n",
      );
    } catch {
      t?.write("\x1b[31m[오류] 검증 API 호출에 실패했습니다. 백엔드를 확인하세요.\x1b[0m\r\n");
    }
    t?.prompt();
  };

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-zinc-950 text-zinc-100">
      <header className="flex h-12 shrink-0 items-center justify-between border-b border-zinc-800 px-5">
        <div className="flex items-center gap-3">
          <Link
            href="/"
            className="rounded px-2 py-1 text-sm text-zinc-400 transition-colors hover:bg-zinc-800 hover:text-zinc-200"
          >
            ← 코스 목록
          </Link>
          <h1 className="text-sm font-semibold tracking-tight">
            {course ? `${course.emoji} ${course.title}` : "불러오는 중..."}
          </h1>
        </div>
        {course && (
          <span className="rounded-full border border-zinc-700 px-3 py-0.5 text-xs text-zinc-400">
            {passedStages.size}/{course.stages.filter((s) => s.gradable).length}{" "}
            단계 통과
          </span>
        )}
      </header>
      <main className="min-h-0 flex-1">
        <Group orientation="horizontal" className="h-full w-full">
          {/* 왼쪽: 학습 지문 */}
          <Panel id="lesson" defaultSize="35%" minSize="15%">
            <LessonViewer
              course={course}
              loadError={courseError}
              activeStage={activeStage}
              passedStages={passedStages}
              onSelectStage={setActiveStage}
            />
          </Panel>

          <Separator className="w-1 shrink-0 cursor-col-resize bg-zinc-950 transition-colors hover:bg-emerald-600 data-[resizing]:bg-emerald-500" />

          {/* 오른쪽: 에디터 + 터미널 */}
          <Panel id="editor-terminal" minSize="30%">
            <Group orientation="vertical" className="h-full w-full">
              <Panel id="editor" defaultSize="60%" minSize="20%" className="relative">
                <CodeEditor
                  code={code}
                  onChange={(value) =>
                    setCodeByStage((prev) => ({ ...prev, [activeStage]: value }))
                  }
                  status={status}
                  fileLabel={
                    activeStage === 0
                      ? "playground.py"
                      : stage?.submissionFilename === "main.py"
                        ? `stage${activeStage}.py`
                        : (stage?.submissionFilename ?? `stage${activeStage}.py`)
                  }
                  canGrade={canGrade}
                  showDeploy={showDeploy}
                  hasSolution={activeStage > 0 && (stage?.hasSolution ?? false)}
                  onRun={() =>
                    run(code, courseId, activeStage > 0 ? activeStage : undefined)
                  }
                  onGrade={() => grade(code, courseId, activeStage)}
                  onBuild={build}
                  onVerify={verifyDeployment}
                  onStop={stop}
                  onShowSolution={handleShowSolution}
                />
                {solution && solution.stage === activeStage && (
                  <SolutionModal
                    stageTitle={stage?.title ?? ""}
                    code={solution.code}
                    error={solution.error}
                    onClose={() => setSolution(null)}
                    onApply={applySolution}
                  />
                )}
              </Panel>

              <Separator className="h-1 shrink-0 cursor-row-resize bg-zinc-950 transition-colors hover:bg-emerald-600 data-[resizing]:bg-emerald-500" />

              <Panel id="terminal" minSize="15%">
                <TerminalPane
                  ref={terminalRef}
                  labEnv={courseId === "docker-basics" ? "docker" : "k8s"}
                />
              </Panel>
            </Group>
          </Panel>
        </Group>
      </main>
    </div>
  );
}
