"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useCourses, loadProgress } from "@/hooks/useCurriculum";

const LEVEL_STYLE: Record<string, string> = {
  입문: "bg-emerald-900/60 text-emerald-300 border-emerald-700",
  중급: "bg-sky-900/60 text-sky-300 border-sky-700",
};

export default function CatalogPage() {
  const { courses, error } = useCourses();
  const [progress, setProgress] = useState<Record<string, number[]>>({});

  useEffect(() => {
    setProgress(loadProgress());
  }, []);

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <header className="border-b border-zinc-800">
        <div className="mx-auto max-w-5xl px-6 py-10">
          <h1 className="text-2xl font-bold tracking-tight">
            🧪 대화형 학습 플랫폼
          </h1>
          <p className="mt-2 text-sm text-zinc-400">
            브라우저 안에서 코드를 실행하고, 채점받고, 나만의 쿠버네티스
            클러스터에 배포까지 — 공부할 코스를 선택하세요.
          </p>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-8">
        {error ? (
          <p className="rounded border border-red-800 bg-red-950/50 p-4 text-sm text-red-300">
            {error}
          </p>
        ) : courses === null ? (
          <p className="text-sm text-zinc-500">코스 목록을 불러오는 중...</p>
        ) : (
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {courses.map((course) => {
              const passed = progress[course.id]?.length ?? 0;
              const total = course.gradableCount;
              const done = total > 0 && passed >= total;
              return (
                <Link
                  key={course.id}
                  href={`/course/${course.id}`}
                  className="group flex flex-col rounded-xl border border-zinc-800 bg-zinc-900 p-5 transition-all hover:-translate-y-0.5 hover:border-emerald-600/60 hover:bg-zinc-800/80"
                >
                  <div className="flex items-start justify-between">
                    <span className="text-3xl">{course.emoji}</span>
                    <span
                      className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${LEVEL_STYLE[course.level] ?? "bg-zinc-800 text-zinc-400 border-zinc-700"}`}
                    >
                      {course.level}
                    </span>
                  </div>
                  <h2 className="mt-3 text-base font-semibold text-zinc-100 group-hover:text-emerald-300">
                    {course.title}
                  </h2>
                  <p className="mt-1.5 flex-1 text-[13px] leading-relaxed text-zinc-400">
                    {course.description}
                  </p>
                  <div className="mt-4 flex flex-wrap gap-1.5">
                    {course.tags.map((tag) => (
                      <span
                        key={tag}
                        className="rounded bg-zinc-800 px-1.5 py-0.5 text-[11px] text-zinc-400"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                  <div className="mt-4 border-t border-zinc-800 pt-3">
                    {total > 0 ? (
                      <div className="flex items-center gap-2">
                        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-zinc-800">
                          <div
                            className={`h-full rounded-full ${done ? "bg-emerald-500" : "bg-emerald-700"}`}
                            style={{
                              width: `${Math.min(100, (passed / total) * 100)}%`,
                            }}
                          />
                        </div>
                        <span className="text-[11px] text-zinc-500">
                          {done ? "완주 🎉" : `${passed}/${total} 단계`}
                        </span>
                      </div>
                    ) : (
                      <span className="text-[11px] text-zinc-500">
                        터미널 실습 · {course.stageCount}단계
                      </span>
                    )}
                  </div>
                </Link>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}
