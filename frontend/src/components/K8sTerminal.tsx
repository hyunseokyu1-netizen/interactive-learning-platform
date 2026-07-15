"use client";

import { useEffect, useRef } from "react";
import type { Terminal } from "@xterm/xterm";
import type { FitAddon } from "@xterm/addon-fit";
import "@xterm/xterm/css/xterm.css";

const WS_URL =
  process.env.NEXT_PUBLIC_BACKEND_TERMINAL_WS_URL ??
  "ws://localhost:8000/ws/terminal";
const RECONNECT_DELAY_MS = 5000;

export type TerminalEnv = "k8s" | "docker";

const ENV_LABEL: Record<TerminalEnv, { connecting: string; ready: string }> = {
  k8s: {
    connecting: "K8s 클러스터에 연결하는 중...",
    ready: "클러스터 준비 완료. kubectl을 사용해 보세요!",
  },
  docker: {
    connecting: "Docker 실습 환경에 연결하는 중...",
    ready: "Docker 환경 준비 완료. docker 명령을 사용해 보세요!",
  },
};

/** 실습 컨테이너(K3s 또는 dind) 셸에 1:1로 연결되는 실제 터미널. 입력을 가공 없이 그대로 전달한다. */
export default function K8sTerminal({ env = "k8s" }: { env?: TerminalEnv }) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let disposed = false;
    let term: Terminal | undefined;
    let fitAddon: FitAddon | undefined;
    let ws: WebSocket | null = null;
    let reconnectTimer: ReturnType<typeof setTimeout> | undefined;
    let resizeObserver: ResizeObserver | undefined;

    const sendResize = () => {
      if (term && ws?.readyState === WebSocket.OPEN) {
        ws.send(
          JSON.stringify({ type: "resize", cols: term.cols, rows: term.rows }),
        );
      }
    };

    const connect = () => {
      if (disposed || !term) return;
      term.writeln(`\x1b[90m${ENV_LABEL[env].connecting}\x1b[0m`);
      ws = new WebSocket(`${WS_URL}?env=${env}`);

      ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        switch (msg.type) {
          case "status":
            term?.writeln(`\x1b[90m${msg.message}\x1b[0m`);
            break;
          case "ready":
            term?.writeln(`\x1b[1;32m${ENV_LABEL[env].ready}\x1b[0m`);
            sendResize();
            break;
          case "stdout":
            term?.write(msg.data);
            break;
          case "exit":
            term?.writeln("\r\n\x1b[33m셸이 종료되었습니다. 재연결합니다...\x1b[0m");
            ws?.close();
            break;
          case "error":
            term?.writeln(`\r\n\x1b[31m[오류] ${msg.message}\x1b[0m`);
            break;
        }
      };

      ws.onclose = () => {
        if (disposed) return;
        ws = null;
        term?.writeln(
          `\r\n\x1b[90m연결이 끊겼습니다. ${RECONNECT_DELAY_MS / 1000}초 후 재연결합니다...\x1b[0m`,
        );
        reconnectTimer = setTimeout(connect, RECONNECT_DELAY_MS);
      };
    };

    Promise.all([import("@xterm/xterm"), import("@xterm/addon-fit")]).then(
      ([{ Terminal }, { FitAddon }]) => {
        if (disposed) return;

        term = new Terminal({
          cursorBlink: true,
          fontSize: 13,
          fontFamily: "Menlo, Monaco, 'Courier New', monospace",
          theme: {
            background: "#0c1420",
            foreground: "#d4d4d8",
            cursor: "#38bdf8",
          },
        });
        fitAddon = new FitAddon();
        term.loadAddon(fitAddon);
        term.open(container);
        fitAddon.fit();

        // 입력은 로컬 처리 없이 전부 셸로 전달 (Ctrl+C, 방향키 포함)
        term.onData((data) => {
          if (ws?.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: "stdin", data }));
          }
        });

        resizeObserver = new ResizeObserver(() => {
          try {
            fitAddon?.fit();
            sendResize();
          } catch {
            // 패널이 접혀 크기가 0이 되는 순간은 무시
          }
        });
        resizeObserver.observe(container);

        connect();
      },
    );

    return () => {
      disposed = true;
      clearTimeout(reconnectTimer);
      resizeObserver?.disconnect();
      ws?.close();
      term?.dispose();
    };
  }, [env]);

  return <div ref={containerRef} className="h-full w-full pl-2 pt-1" />;
}
