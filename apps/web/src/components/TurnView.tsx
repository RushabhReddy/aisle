"use client";

import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { revealTime, revealWords } from "@/chat/reveal";
import type { Product, Turn } from "@/chat/types";
import { Feedback } from "./Feedback";
import { Mascot } from "./Mascot";

const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

function Steps({ turn }: { turn: Turn }) {
  const clean = (step: string) => step.replace(/\.+$/, "");

  if (turn.status === "running") {
    const current = clean(turn.steps.at(-1) ?? "Connecting");
    return (
      <p role="status" className="flex items-center gap-3 text-muted">
        <Mascot size={32} searching />
        <span className="min-w-0 break-words">{current}</span>
      </p>
    );
  }
  if (!turn.steps.length) return null;
  return (
    <details className="mb-4 text-sm text-muted">
      <summary className="w-fit cursor-pointer rounded hover:text-ink">{turn.status === "done" ? "How I found this" : "Steps so far"}</summary>
      <ol className="mt-2 space-y-1 border-l border-line pl-4">
        {turn.steps.map((step, i) => (
          <li key={i} className="break-words">{clean(step)}</li>
        ))}
      </ol>
    </details>
  );
}

function Products({ items }: { items: Product[] }) {
  if (!items.length) return null;
  return (
    <ul aria-label="Products mentioned" className="mt-6 grid grid-cols-2 gap-x-4 gap-y-6 sm:grid-cols-3">
      {items.map((item, i) => (
        <li key={`${item.image_url}-${i}`} className="min-w-0">
          {/* Light in both themes: product photos come with white backgrounds. */}
          <div className="aspect-square overflow-hidden rounded-2xl border border-line bg-white p-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={item.image_url} alt="" loading="lazy" className="size-full object-contain" />
          </div>
          <p className="mt-2.5 line-clamp-2 text-sm leading-5">{item.description}</p>
          <p className="mt-1 text-sm text-muted tabular-nums">
            {item.price == null ? "Price unavailable" : usd.format(item.price)}
          </p>
        </li>
      ))}
    </ul>
  );
}

type Props = { turn: Turn; isLast: boolean; onRetry: () => void; onNewChat: () => void };

export function TurnView({ turn, isLast, onRetry, onNewChat }: Props) {
  return (
    <article className="scroll-mt-6 space-y-6 last:min-h-[calc(100dvh-12.5rem)]">
      <p className="ml-auto w-fit max-w-[85%] whitespace-pre-wrap rounded-3xl bg-surface px-5 py-2.5 leading-6 [overflow-wrap:anywhere]">
        {turn.question}
      </p>
      <div>
        <Steps turn={turn} />
        {turn.status === "done" && (
          <>
            <div className="answer">
              {/* No images: a malicious review could make the model write one that sends chat text to another site. */}
              <Markdown remarkPlugins={[remarkGfm]} rehypePlugins={[revealWords]} disallowedElements={["img"]}>{turn.answer}</Markdown>
            </div>
            <div className="reveal" style={{ animationDelay: `${revealTime(turn.answer)}ms` }}>
              <Products items={turn.products} />
              {turn.traceId && <Feedback traceId={turn.traceId} />}
            </div>
          </>
        )}
        {turn.status === "stopped" && <p className="text-muted">Stopped.</p>}
        {turn.status === "error" && (
          <div role="alert">
            <p className="text-danger">{turn.error}</p>
            {isLast && (
              <div className="mt-3 flex gap-2 text-sm">
                <button type="button" onClick={onRetry} className="rounded-full border border-line px-4 py-2 transition-colors hover:bg-surface">
                  Try again
                </button>
                <button type="button" onClick={onNewChat} className="rounded-full px-4 py-2 text-muted transition-colors hover:bg-surface">
                  Start a new chat
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </article>
  );
}
