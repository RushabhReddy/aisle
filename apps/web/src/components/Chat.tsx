"use client";

import { useEffect, useRef, useState } from "react";
import { askAgent, newId } from "@/chat/client";
import type { Turn } from "@/chat/types";
import { Composer } from "./Composer";
import { Icon } from "./Icon";
import { Mascot } from "./Mascot";
import { TurnView } from "./TurnView";

const starters = [
  "Wireless earbuds with long battery life",
  "A compact USB-C charger for travel",
  "Which tablets have the best reviews?",
];

export function Chat() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [chatKey, setChatKey] = useState(0);
  const threadId = useRef("");
  const request = useRef<AbortController | null>(null);
  const thread = useRef<HTMLDivElement>(null);

  const last = turns.at(-1);
  const busy = last?.status === "running";

  useEffect(() => {
    // Put the new question at the top so its answer reads downward from there.
    thread.current?.lastElementChild?.scrollIntoView({ block: "start" });
  }, [last?.id]);

  useEffect(() => () => request.current?.abort(), []);

  async function ask(question: string, replaceId?: string) {
    threadId.current ||= newId();
    const controller = new AbortController();
    request.current = controller;
    const id = newId();
    const turn: Turn = { id, question, steps: [], status: "running", answer: "", products: [], traceId: "" };
    setTurns((all) => [...all.filter((t) => t.id !== replaceId), turn]);

    const update = (change: (t: Turn) => Partial<Turn>) =>
      setTurns((all) => all.map((t) => (t.id === id ? { ...t, ...change(t) } : t)));

    try {
      const final = await askAgent(
        question,
        threadId.current,
        (step) => update((t) => ({ steps: [...t.steps, step] })),
        controller.signal,
      );
      update(() => ({
        status: "done",
        answer: final.answer,
        products: final.used_context ?? [],
        traceId: final.trace_id,
      }));
    } catch (error) {
      if (controller.signal.aborted) update(() => ({ status: "stopped" }));
      else
        update(() => ({
          status: "error",
          error: error instanceof Error && !(error instanceof TypeError)
            ? error.message
            : "The connection was lost. Check your network and try again.",
        }));
    }
  }

  function newChat() {
    request.current?.abort();
    threadId.current = "";
    setTurns([]);
    setChatKey((k) => k + 1); // Remount the composer so it clears and takes focus.
  }

  const composer = (
    <Composer key={chatKey} busy={busy} onSend={ask} onStop={() => request.current?.abort()} />
  );

  return (
    <div className="flex h-dvh flex-col">
      <header className="flex h-14 shrink-0 items-center justify-between px-4 sm:px-6">
        <h1 className="flex items-center gap-2 text-lg font-medium tracking-tight">
          <Mascot size={30} />
          Aisle
        </h1>
        {turns.length > 0 && (
          <button
            type="button"
            onClick={newChat}
            className="flex items-center gap-1.5 rounded-full px-3 py-2 text-sm text-muted transition-colors hover:bg-surface hover:text-ink"
          >
            <Icon name="plus" size={16} />
            New chat
          </button>
        )}
      </header>

      {turns.length === 0 ? (
        <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col justify-center px-4 pb-[16vh]">
          <div className="mb-5 flex justify-center">
            <Mascot size={96} />
          </div>
          <h2 className="mb-7 text-center text-3xl font-medium tracking-tight text-balance">
            What are you shopping for?
          </h2>
          {composer}
          <ul className="mt-5 flex flex-wrap justify-center gap-2">
            {starters.map((text) => (
              <li key={text}>
                <button
                  type="button"
                  onClick={() => ask(text)}
                  className="rounded-full border border-line px-4 py-2 text-sm text-muted transition-colors hover:bg-surface hover:text-ink"
                >
                  {text}
                </button>
              </li>
            ))}
          </ul>
        </main>
      ) : (
        <>
          <main className="min-h-0 flex-1 overflow-y-auto">
            <div ref={thread} className="mx-auto max-w-2xl space-y-12 px-4 pt-6 pb-10">
              {turns.map((turn, i) => (
                <TurnView
                  key={turn.id}
                  turn={turn}
                  isLast={i === turns.length - 1}
                  onRetry={() => ask(turn.question, turn.id)}
                  onNewChat={newChat}
                />
              ))}
            </div>
          </main>
          <div className="mx-auto w-full max-w-2xl shrink-0 px-4 pb-4">{composer}</div>
        </>
      )}
    </div>
  );
}
