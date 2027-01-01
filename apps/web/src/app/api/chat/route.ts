import { API_URL } from "@/chat/backend";

export const dynamic = "force-dynamic";

// Proxied so the browser never needs the backend's address and CORS isn't involved.
export async function POST(request: Request) {
  try {
    const upstream = await fetch(`${API_URL}/agent/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
      body: await request.text(),
      signal: request.signal,
    });
    return new Response(upstream.body, {
      status: upstream.status,
      headers: {
        "Content-Type": upstream.headers.get("Content-Type") ?? "text/plain",
        "Cache-Control": "no-cache, no-transform",
        "X-Accel-Buffering": "no",
      },
    });
  } catch {
    return new Response("Backend unreachable", { status: 502 });
  }
}
