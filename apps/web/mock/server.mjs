// Stand-in for the FastAPI backend: same endpoints and stream format, sample data.
// Include "fail" in a question for a 500, or "drop" to cut the stream mid-answer.
import { createServer } from "node:http";
import { setTimeout as sleep } from "node:timers/promises";

const port = Number(process.env.MOCK_PORT ?? 8000);

const picture = (emoji) =>
  "data:image/svg+xml," +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" fill="#fff"/><text x="100" y="128" font-size="84" text-anchor="middle">${emoji}</text></svg>`,
  );

const answer = `Here are two sample options that fit:

- **Sample Earbuds**: 30-hour battery with case, USB-C charging, light enough for travel
- **Sample Headphones**: over-ear, active noise cancelling, folds flat

The earbuds are the better pick for commuting. Choose the headphones if noise cancelling matters most.

*This is mock data, not real products.*`;

createServer(async (req, res) => {
  let raw = "";
  for await (const chunk of req) raw += chunk;
  const path = req.url.replace(/\/$/, "");

  if (req.method === "POST" && path === "/submit_feedback") {
    console.log("feedback", raw);
    res.writeHead(200, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ message: "Success" }));
  }
  if (req.method !== "POST" || path !== "/agent") {
    return res.writeHead(404).end();
  }

  const { query } = JSON.parse(raw);
  if (/\bfail\b/i.test(query)) return res.writeHead(500).end();

  res.writeHead(200, { "Content-Type": "text/event-stream" });
  const send = (data) => res.write(`data: ${data}\n\n`);

  for (const step of [
    "Analysing the question...",
    "Planning...",
    `Looking for items: ${query}.`,
    "Planning...",
    "Fetching user reviews...",
    "Planning...",
  ]) {
    send(step);
    await sleep(700);
    if (/\bdrop\b/i.test(query)) return res.end();
  }

  send(
    JSON.stringify({
      type: "final_answer",
      data: {
        answer,
        used_context: [
          { image_url: picture("🎧"), price: 89, description: "Sample Headphones", id: "B000000001", rating: 4.5, rating_count: 1234 },
          { image_url: picture("🔋"), price: null, description: "Sample Earbuds", id: "B000000002", rating: 4.2, rating_count: 5678 },
        ],
        trace_id: "00000000-0000-0000-0000-000000000000",
      },
    }),
  );
  res.end();
}).listen(port, "127.0.0.1", () => console.log(`Mock API on http://127.0.0.1:${port}`));
