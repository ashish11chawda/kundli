/** Server-only client for the engine service.
 *
 * The browser never reaches the engine directly -- every call goes through a
 * Next.js route handler that uses this. That keeps the engine private and gives
 * us one place to add caching and rate limiting later.
 */

import "server-only";

const ENGINE_URL = process.env.ENGINE_URL ?? "http://localhost:8000";

export class EngineError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${ENGINE_URL}${path}`, {
      ...init,
      headers: { "content-type": "application/json", ...init?.headers },
      cache: "no-store",
    });
  } catch {
    throw new EngineError(
      "Could not reach the chart engine. Is it running? `docker compose up -d engine`",
      503,
    );
  }

  if (!response.ok) {
    const detail = await response.text();
    let message = detail;
    try {
      const parsed = JSON.parse(detail);
      // FastAPI validation errors arrive as a list of field objects.
      message = Array.isArray(parsed.detail)
        ? parsed.detail.map((d: { msg: string }) => d.msg).join("; ")
        : (parsed.detail ?? detail);
    } catch {
      /* keep the raw body */
    }
    throw new EngineError(message || response.statusText, response.status);
  }

  return response.json() as Promise<T>;
}

export const engine = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "POST", body: JSON.stringify(body) }),
};
