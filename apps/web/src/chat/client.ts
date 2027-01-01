import type { FinalAnswer } from "./types";

export function newId() {
  // crypto.randomUUID is unavailable over plain http on a LAN address.
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

function parseFinal(data: string): FinalAnswer | null {
  try {
    const parsed = JSON.parse(data);
    return parsed?.type === "final_answer" ? parsed.data : null;
  } catch {
    return null; // Progress steps are plain text, not JSON.
  }
}

export async function askAgent(
  query: string,
  threadId: string,
  onStep: (step: string) => void,
  signal: AbortSignal,
): Promise<FinalAnswer> {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, thread_id: threadId }),
    signal,
  });
  if (response.status === 502) throw new Error("Can’t reach the assistant. Check that the API is running.");
  if (response.status === 429) throw new Error("That’s a lot of questions. Please try again later.");
  if (!response.ok || !response.body) throw new Error("The assistant had a problem answering.");

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    buffer += done ? "\n" : value;
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";
    for (const line of lines) {
      if (!line.startsWith("data: ")) continue;
      const data = line.slice(6).trim();
      const final = parseFinal(data);
      if (final) {
        if (!final.answer) throw new Error("The assistant finished without an answer.");
        return final;
      }
      if (data) onStep(data);
    }
    if (done) throw new Error("The answer was cut off before it finished.");
  }
}

export async function sendFeedback(traceId: string, score: 0 | 1 | null, text = "") {
  const response = await fetch("/api/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      trace_id: traceId,
      feedback_score: score,
      feedback_text: text,
      feedback_source_type: "api",
    }),
  });
  if (!response.ok) throw new Error("Feedback failed");
}
