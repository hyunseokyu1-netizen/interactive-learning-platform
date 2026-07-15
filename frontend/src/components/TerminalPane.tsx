"use client";

import {
  forwardRef,
  useEffect,
  useImperativeHandle,
  useRef,
  useState,
} from "react";
import type { Terminal } from "@xterm/xterm";
import "@xterm/xterm/css/xterm.css";
import K8sTerminal, { TerminalEnv } from "./K8sTerminal";

export interface TerminalHandle {
  /** 원시 텍스트 출력 (\n은 \r\n으로 변환) */
  write: (text: string) => void;
  /** 텍스트 출력 후 줄바꿈 */
  writeln: (text: string) => void;
  /** 프롬프트 표시 */
  prompt: () => void;
  /** 코드 실행 중 사용자 입력(로컬 에코) 잠금/해제 */
  setInputEnabled: (enabled: boolean) => void;
  clear: () => void;
}

const PROMPT = "\x1b[1;32mstudy@mlops\x1b[0m:\x1b[1;34m~\x1b[0m$ ";

const toCRLF = (text: string) => text.replace(/(?<!\r)\n/g, "\r\n");

interface TerminalPaneProps {
  /** 실습 터미널 탭이 연결할 환경 (k8s: K3s 클러스터, docker: dind) */
  labEnv?: TerminalEnv;
}

const TerminalPane = forwardRef<TerminalHandle, TerminalPaneProps>(
  function TerminalPane({ labEnv = "k8s" }, ref) {
  const containerRef = useRef<HTMLDivElement>(null);
  const termRef = useRef<Terminal | null>(null);
  const inputEnabledRef = useRef(true);

  useImperativeHandle(ref, () => ({
    write: (text) => termRef.current?.write(toCRLF(text)),
    writeln: (text) => termRef.current?.write(toCRLF(text) + "\r\n"),
    prompt: () => termRef.current?.write(PROMPT),
    setInputEnabled: (enabled) => {
      inputEnabledRef.current = enabled;
    },
    clear: () => termRef.current?.clear(),
  }));

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    let disposed = false;
    let term: Terminal | undefined;
    let resizeObserver: ResizeObserver | undefined;

    // xterm은 브라우저 전용이므로 클라이언트에서 동적 로드
    Promise.all([import("@xterm/xterm"), import("@xterm/addon-fit")]).then(
      ([{ Terminal }, { FitAddon }]) => {
        if (disposed) return;

        term = new Terminal({
          cursorBlink: true,
          fontSize: 13,
          fontFamily: "Menlo, Monaco, 'Courier New', monospace",
          theme: {
            background: "#18181b",
            foreground: "#d4d4d8",
            cursor: "#22c55e",
          },
        });
        const fitAddon = new FitAddon();
        term.loadAddon(fitAddon);
        term.open(container);
        fitAddon.fit();
        termRef.current = term;

        term.writeln("\x1b[1;36mMLOps 학습 플랫폼 터미널\x1b[0m");
        term.writeln(
          "\x1b[90m에디터의 ▶ 실행 버튼을 누르면 코드 실행 결과가 여기에 스트리밍됩니다.\x1b[0m",
        );
        term.write(PROMPT);

        // 코드 실행 출력과 별개인 로컬 셸 흉내 (kubectl 연동은 Phase 4)
        let lineBuffer = "";
        term.onData((data) => {
          if (disposed) return; // dispose된 터미널에 write 방지 (HMR 리마운트 등)
          if (!inputEnabledRef.current) return; // 실행 중에는 입력 잠금
          const t = term!;
          switch (data) {
            case "\r": {
              t.write("\r\n");
              const cmd = lineBuffer.trim();
              lineBuffer = "";
              if (cmd === "clear") {
                t.clear();
              } else if (cmd === "help") {
                t.writeln("사용 가능한 명령어: help, clear");
                t.writeln(
                  "파이썬 코드 실행은 에디터의 ▶ 실행 버튼을 사용하세요.",
                );
                t.writeln(
                  "kubectl 등 실제 셸 명령어는 Phase 4에서 K3s 클러스터와 연동됩니다.",
                );
              } else if (cmd.length > 0) {
                t.writeln(
                  `\x1b[33m'${cmd}' — 지원하지 않는 명령입니다. (help 입력 시 안내)\x1b[0m`,
                );
              }
              t.write(PROMPT);
              break;
            }
            case "\u007F": // Backspace (DEL)
              if (lineBuffer.length > 0) {
                lineBuffer = lineBuffer.slice(0, -1);
                t.write("\b \b");
              }
              break;
            default:
              // 제어 문자는 무시하고 출력 가능한 입력만 에코
              if ((data >= " " && data !== "\u007F") || data === "\t") {
                lineBuffer += data;
                t.write(data);
              }
          }
        });

        resizeObserver = new ResizeObserver(() => {
          try {
            fitAddon.fit();
          } catch {
            // 패널이 접혀 크기가 0이 되는 순간은 무시
          }
        });
        resizeObserver.observe(container);
      },
    );

    return () => {
      disposed = true;
      resizeObserver?.disconnect();
      term?.dispose();
      termRef.current = null;
    };
  }, []);

  const [activeTab, setActiveTab] = useState<"log" | "lab">("log");
  // 실습 터미널은 처음 열 때 연결하고, 이후에는 숨겨도 세션을 유지한다
  const [labOpened, setLabOpened] = useState(false);

  return (
    <div className="flex h-full flex-col bg-zinc-900">
      <div className="flex h-9 shrink-0 items-center gap-1 border-b border-zinc-700 px-2">
        <TerminalTab
          label="실행 로그"
          active={activeTab === "log"}
          onClick={() => setActiveTab("log")}
        />
        <TerminalTab
          label={labEnv === "docker" ? "Docker 터미널" : "K8s 터미널"}
          active={activeTab === "lab"}
          onClick={() => {
            setActiveTab("lab");
            setLabOpened(true);
          }}
        />
      </div>
      <div className="relative min-h-0 flex-1">
        <div
          ref={containerRef}
          className={`absolute inset-0 pl-2 pt-1 ${activeTab === "log" ? "" : "invisible"}`}
        />
        {labOpened && (
          <div
            className={`absolute inset-0 ${activeTab === "lab" ? "" : "invisible"}`}
          >
            <K8sTerminal env={labEnv} />
          </div>
        )}
      </div>
    </div>
  );
});

function TerminalTab({
  label,
  active,
  onClick,
}: {
  label: string;
  active: boolean;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className={`rounded-md px-3 py-1 text-xs font-medium transition-colors ${
        active
          ? "bg-zinc-700 text-zinc-100"
          : "text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200"
      }`}
    >
      {label}
    </button>
  );
}

export default TerminalPane;
