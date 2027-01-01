"use client";

import type { ComponentProps } from "react";
import Markdown, { type ExtraProps } from "react-markdown";
import remarkGfm from "remark-gfm";
import { revealTime, revealWords } from "@/chat/reveal";
import { describeSteps } from "@/chat/steps";
import type { Product, Turn } from "@/chat/types";
import { Feedback } from "./Feedback";
import { Mascot } from "./Mascot";

const count = new Intl.NumberFormat("en-US");
const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

function Steps({ turn }: { turn: Turn }) {
  const steps = describeSteps(turn.steps);

  if (turn.status === "running") {
    const current = steps.at(-1) ?? "Connecting";
    return (
      <div className="flex gap-3">
        <div className="thinking-mascot h-fit">
          <Mascot size={36} searching />
        </div>
        <div className="min-w-0 pt-1.5">
          <ol className="text-sm text-muted">
            {steps.slice(0, -1).map((step, i) => (
              <li key={i} className="flex gap-2 pb-1.5">
                <span aria-hidden="true" className="text-accent">✓</span>
                <span className="min-w-0 break-words">{step}</span>
              </li>
            ))}
          </ol>
          <p role="status">
            <span key={steps.length} className="thinking-text break-words">{current}…</span>
          </p>
        </div>
      </div>
    );
  }
  if (!steps.length) return null;
  return (
    <details className="mb-2 text-sm text-muted">
      <summary className="w-fit cursor-pointer rounded py-3 hover:text-ink">{turn.status === "done" ? "How I found this" : "Steps so far"}</summary>
      <ol className="mb-2 space-y-1 border-l border-line pl-4">
        {steps.map((step, i) => (
          <li key={i} className="break-words">{step}</li>
        ))}
      </ol>
    </details>
  );
}

function Products({ items }: { items: Product[] }) {
  if (!items.length) return null;
  return (
    <ul aria-label="Products mentioned" className="mb-6 grid grid-cols-2 gap-x-4 gap-y-6 sm:grid-cols-3">
      {items.map((item, i) => (
        <li key={`${item.image_url}-${i}`} className="min-w-0">
          {/* Light in both themes: product photos come with white backgrounds. */}
          <div className="aspect-square overflow-hidden rounded-2xl border border-line bg-white p-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={item.image_url} alt="" loading="lazy" className="size-full object-contain" />
          </div>
          <p className="mt-2.5 line-clamp-2 text-sm leading-5">{item.description}</p>
          <p className="mt-1 text-sm font-medium tabular-nums">
            {item.price == null ? "Price unavailable" : usd.format(item.price)}
          </p>
          {item.rating != null && (
            <p className="text-sm text-muted tabular-nums">
              <span aria-hidden="true">★ </span>
              <span className="sr-only">Rated </span>
              {item.rating}
              <span className="sr-only"> out of 5</span>
              {item.rating_count != null && ` (${count.format(item.rating_count)})`}
            </p>
          )}
          {item.id && (
            <a
              href={`https://www.amazon.com/dp/${encodeURIComponent(item.id)}`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex min-h-11 items-center text-sm text-accent underline-offset-4 hover:underline"
            >
              View on Amazon
              <span className="sr-only">: {item.description} (opens in a new tab)</span>
            </a>
          )}
        </li>
      ))}
    </ul>
  );
}

// Focusable so the keyboard can scroll it sideways on a small screen
function ScrollableTable({ node: _node, ...props }: ComponentProps<"table"> & ExtraProps) {
  return (
    <div role="region" aria-label="Table" tabIndex={0} className="overflow-x-auto">
      <table {...props} />
    </div>
  );
}

type Props = { turn: Turn; isLast: boolean; onRetry: () => void; onNewChat: () => void };

export function TurnView({ turn, isLast, onRetry, onNewChat }: Props) {
  return (
    <article className="scroll-mt-6 space-y-6 last:min-h-[calc(100dvh-12.5rem)]">
      <h2 className="ml-auto w-fit max-w-[85%] whitespace-pre-wrap rounded-3xl bg-surface px-5 py-2.5 leading-6 [overflow-wrap:anywhere]">
        {turn.question}
      </h2>
      <div>
        <Steps turn={turn} />
        {turn.status === "done" && (
          <>
            <Products items={turn.products} />
            <div className="answer">
              {/* No images: a malicious review could make the model write one that sends chat text to another site. */}
              <Markdown remarkPlugins={[remarkGfm]} rehypePlugins={turn.restored ? [] : [revealWords]} disallowedElements={["img"]} components={{ table: ScrollableTable }}>{turn.answer}</Markdown>
            </div>
            {turn.traceId && (
              <div
                className={turn.restored ? "" : "reveal"}
                style={{ animationDelay: `${revealTime(turn.answer)}ms` }}
              >
                <Feedback traceId={turn.traceId} />
              </div>
            )}
          </>
        )}
        {turn.status === "stopped" && (
          <div className="flex items-center gap-4 text-muted">
            <p>Stopped.</p>
            {isLast && (
              <button type="button" onClick={onRetry} className="min-h-11 rounded-full border border-line px-4 text-sm transition-colors hover:bg-surface">
                Try again
              </button>
            )}
          </div>
        )}
        {turn.status === "error" && (
          <div role="alert">
            <p className="text-danger">{turn.error}</p>
            {isLast && (
              <div className="mt-3 flex gap-2 text-sm">
                <button type="button" onClick={onRetry} className="min-h-11 rounded-full border border-line px-4 transition-colors hover:bg-surface">
                  Try again
                </button>
                <button type="button" onClick={onNewChat} className="min-h-11 rounded-full px-4 text-muted transition-colors hover:bg-surface">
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
