"use client";

import { useCallback, useEffect, useRef, useState } from "react";

const WS_URL =
  process.env.NEXT_PUBLIC_BACKEND_WS_URL ?? "ws://localhost:8000/ws/execute";
const RECONNECT_DELAY_MS = 3000;

export type RunnerStatus = "connecting" | "connected" | "running" | "disconnected";

export interface ExitInfo {
  exitCode: number;
  durationMs: number;
  timedOut: boolean;
  truncated: boolean;
}

export interface GradeResult {
  stage: number;
  passed: boolean;
  feedback: string[];
}

export interface RunnerEvents {
  onStart?: (mode: "run" | "grade" | "build") => void;
  onOutput?: (stream: "stdout" | "stderr", data: string) => void;
  onExit?: (info: ExitInfo) => void;
  onGradeResult?: (result: GradeResult) => void;
  onBuildResult?: (ok: boolean, message?: string) => void;
  onError?: (message: string) => void;
}

/** 백엔드 코드 실행 샌드박스(/ws/execute)와의 웹소켓 연결을 관리한다. */
export function useCodeRunner(events: RunnerEvents) {
  const [status, setStatus] = useState<RunnerStatus>("connecting");
  const wsRef = useRef<WebSocket | null>(null);
  const eventsRef = useRef(events);
  eventsRef.current = events;

  useEffect(() => {
    let disposed = false;
    let reconnectTimer: ReturnType<typeof setTimeout> | undefined;

    const connect = () => {
      if (disposed) return;
      setStatus("connecting");
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        const handlers = eventsRef.current;
        switch (msg.type) {
          case "ready":
            setStatus("connected");
            break;
          case "start":
            setStatus("running");
            handlers.onStart?.(msg.mode ?? "run");
            break;
          case "stdout":
          case "stderr":
            handlers.onOutput?.(msg.type, msg.data);
            break;
          case "exit":
            setStatus("connected");
            handlers.onExit?.({
              exitCode: msg.exitCode,
              durationMs: msg.durationMs,
              timedOut: msg.timedOut,
              truncated: msg.truncated,
            });
            break;
          case "build_result":
            setStatus("connected");
            handlers.onBuildResult?.(msg.ok, msg.message);
            break;
          case "grade_result":
            setStatus("connected");
            handlers.onGradeResult?.({
              stage: msg.stage,
              passed: msg.passed,
              feedback: msg.feedback,
            });
            break;
          case "error":
            setStatus((prev) => (prev === "running" ? "connected" : prev));
            handlers.onError?.(msg.message);
            break;
        }
      };

      ws.onclose = () => {
        if (disposed) return;
        wsRef.current = null;
        setStatus("disconnected");
        reconnectTimer = setTimeout(connect, RECONNECT_DELAY_MS);
      };
    };

    connect();

    return () => {
      disposed = true;
      clearTimeout(reconnectTimer);
      wsRef.current?.close();
      wsRef.current = null;
    };
  }, []);

  const sendMessage = useCallback((payload: object) => {
    const ws = wsRef.current;
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      eventsRef.current.onError?.(
        "백엔드에 연결되어 있지 않습니다. 백엔드 서버(포트 8000)를 확인하세요.",
      );
      return;
    }
    ws.send(JSON.stringify(payload));
  }, []);

  const run = useCallback(
    (code: string, course?: string, stage?: number) =>
      sendMessage({ type: "run", code, course, stage }),
    [sendMessage],
  );

  const grade = useCallback(
    (code: string, course: string, stage: number) =>
      sendMessage({ type: "grade", code, course, stage }),
    [sendMessage],
  );

  const build = useCallback(() => sendMessage({ type: "build" }), [sendMessage]);

  const stop = useCallback(() => {
    wsRef.current?.send(JSON.stringify({ type: "stop" }));
  }, []);

  return { status, run, grade, build, stop };
}
