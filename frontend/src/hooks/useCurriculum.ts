"use client";

import { useEffect, useState } from "react";

const API_URL =
  process.env.NEXT_PUBLIC_BACKEND_HTTP_URL ?? "http://localhost:8000";

export interface CourseSummary {
  id: string;
  title: string;
  emoji: string;
  level: string;
  description: string;
  tags: string[];
  stageCount: number;
  gradableCount: number;
}

export interface CurriculumStage {
  id: number;
  title: string;
  lesson: string;
  starterCode: string;
  gradable: boolean;
  hasSolution: boolean;
  submissionFilename: string;
}

export interface CourseDetail {
  id: string;
  title: string;
  emoji: string;
  intro: string;
  stages: CurriculumStage[];
}

/** 코스 카탈로그(요약 목록)를 로드한다. */
export function useCourses() {
  const [courses, setCourses] = useState<CourseSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetch(`${API_URL}/api/courses`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data: { courses: CourseSummary[] }) => {
        if (!cancelled) setCourses(data.courses);
      })
      .catch((e) => {
        if (!cancelled)
          setError(
            `코스 목록을 불러오지 못했습니다 (${e.message}). 백엔드 서버(포트 8000)를 확인하세요.`,
          );
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return { courses, error };
}

/** 특정 코스의 커리큘럼(지문 + 시작 코드)을 로드한다. */
export function useCourse(courseId: string) {
  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setCourse(null);
    setError(null);
    fetch(`${API_URL}/api/courses/${courseId}`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data: CourseDetail) => {
        if (!cancelled) setCourse(data);
      })
      .catch((e) => {
        if (!cancelled)
          setError(
            `커리큘럼을 불러오지 못했습니다 (${e.message}). 백엔드 서버(포트 8000)를 확인하세요.`,
          );
      });
    return () => {
      cancelled = true;
    };
  }, [courseId]);

  return { course, error };
}

/** 특정 단계의 정답 코드를 서버에서 가져온다. */
export async function fetchSolution(
  courseId: string,
  stageId: number,
): Promise<string> {
  const res = await fetch(
    `${API_URL}/api/courses/${courseId}/stages/${stageId}/solution`,
  );
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data: { code: string } = await res.json();
  return data.code;
}

// ── 진행률 (localStorage) ──────────────────────────────

const PROGRESS_KEY = "study-site-progress";

export function loadProgress(): Record<string, number[]> {
  if (typeof window === "undefined") return {};
  try {
    return JSON.parse(localStorage.getItem(PROGRESS_KEY) ?? "{}");
  } catch {
    return {};
  }
}

export function saveStagePassed(courseId: string, stageId: number): void {
  const progress = loadProgress();
  const passed = new Set(progress[courseId] ?? []);
  passed.add(stageId);
  progress[courseId] = [...passed].sort((a, b) => a - b);
  localStorage.setItem(PROGRESS_KEY, JSON.stringify(progress));
}
