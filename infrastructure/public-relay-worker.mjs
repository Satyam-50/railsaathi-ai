const RELAY = "https://ztjelolccupjksz3m5qctie6vu0erxhl.lambda-url.ap-south-1.on.aws";
const ALLOWED_EXACT = new Set([
  "/api/health", "/api/planner", "/api/stations", "/api/trains",
  "/api/simulate", "/api/risk/calculate", "/api/connections", "/api/assistant/explain",
]);
const ALLOWED_PREFIX = ["/api/weather/", "/api/trains/status", "/api/trains/search", "/api/stations/search"];
const BLOCKED_PREFIX = ["/api/journeys", "/api/alerts"];
const MAX_BODY = 16384;

function json(status, text) {
  return new Response(text, {
    status,
    headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/api/")) {
      if (request.method !== "GET" && request.method !== "POST") {
        return json(405, '{"error":"Method not allowed."}');
      }
      if (BLOCKED_PREFIX.some((p) => url.pathname.startsWith(p))) {
        return json(404, '{"error":"Not found."}');
      }
      if (!(ALLOWED_EXACT.has(url.pathname) || ALLOWED_PREFIX.some((p) => url.pathname.startsWith(p)))) {
        return json(404, '{"error":"Not found."}');
      }
      const init = { method: request.method, headers: {} };
      if (request.method === "POST") {
        const type = (request.headers.get("content-type") || "").split(";")[0].trim().toLowerCase();
        if (type !== "application/json") return json(415, '{"error":"JSON required."}');
        const body = await request.text();
        if (new TextEncoder().encode(body).length > MAX_BODY) {
          return json(413, '{"error":"Body too large."}');
        }
        init.body = body;
        init.headers["Content-Type"] = "application/json";
      }
      try {
        const response = await fetch(RELAY + url.pathname + url.search, init);
        return json(response.status, await response.text());
      } catch {
        return json(502, '{"error":"Service unavailable."}');
      }
    }
    return env.ASSETS.fetch(request);
  },
};
