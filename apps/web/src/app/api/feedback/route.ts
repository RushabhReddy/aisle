import { API_URL } from "@/chat/backend";

export async function POST(request: Request) {
  try {
    const upstream = await fetch(`${API_URL}/submit_feedback/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: await request.text(),
    });
    return new Response(null, { status: upstream.ok ? 204 : upstream.status });
  } catch {
    return new Response("Backend unreachable", { status: 502 });
  }
}
