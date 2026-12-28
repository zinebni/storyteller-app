/**
 * frontend/src/lib/backendClient.js
 * ---------------------------------------------------------------------
 * Server-side helper used ONLY inside Next.js BFF API routes (`src/app/api/...`).
 * Uses Node's built-in `http` module instead of browser `fetch` so long CPU
 * AI tasks (like 2-5 minute Qwen3-TTS synthesis on Intel i5) never hit
 * Node's default 5-minute `fetch` headers timeout.
 */

import http from "node:http"; //le fetch() par défaut de Node.js coupe les requêtes après ~5 minutes sans réponse ; sur CPU, la synthèse vocale peut prendre 1 à 3+ minutes, donc node:http évite les coupures prématurées.

// Base URLs for each separate Python FastAPI service running locally
export const BACKEND_URLS = {
  STORY_API: process.env.STORY_API_URL || "http://127.0.0.1:8000",
  LLM_API: process.env.LLM_API_URL || "http://127.0.0.1:8001",
  TTS_API: process.env.TTS_API_URL || "http://127.0.0.1:8002",
};

/**
 * Send a JSON request from the Next.js BFF to one of the local FastAPI services.
 * Default timeout is 15 minutes (900,000 ms) to comfortably support CPU inference.
 */
export function callFastApiJson(baseUrl, path, { method = "GET", body = null, timeoutMs = 900_000 } = {}) {
  return new Promise((resolve, reject) => {
    const url = new URL(path, baseUrl);
    const payload = body ? JSON.stringify(body) : null;

    const req = http.request(
      url,
      {
        method,
        headers: payload
          ? {
              "Content-Type": "application/json",
              "Content-Length": Buffer.byteLength(payload),
            }
          : {},
      },
      (res) => {
        const chunks = [];
        res.on("data", (chunk) => chunks.push(chunk));
        res.on("end", () => {
          const raw = Buffer.concat(chunks).toString("utf-8");
          let data = {};
          try {
            data = raw ? JSON.parse(raw) : {};
          } catch {
            data = { detail: raw };
          }

          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(data);
          } else {
            const message = data?.detail || `FastAPI error (${res.statusCode})`;
            const error = new Error(message);
            error.status = res.statusCode || 500;
            reject(error);
          }
        });
      }
    );

    req.setTimeout(timeoutMs, () => {
      req.destroy(new Error("Local CPU inference timed out."));
    });

    req.on("error", (err) => {
      reject(new Error(`Cannot reach FastAPI service at ${baseUrl}: ${err.message}`));
    });

    if (payload) {
      req.write(payload);
    }
    req.end();
  });
}
