/**
 * frontend/src/app/api/health/route.js
 * ---------------------------------------------------------------------
 * Next.js BFF Route: GET /api/health
 * Aggregates health & local model readiness across all 3 FastAPI services.
 */

import { NextResponse } from "next/server";
import { BACKEND_URLS, callFastApiJson } from "@/lib/backendClient";

async function checkService(url) {
  try {
    const data = await callFastApiJson(url, "/health", { timeoutMs: 4000 });
    return { online: true, ...data };
  } catch {
    return { online: false };
  }
}

export async function GET() {
  const [storyApi, llmApi, ttsApi] = await Promise.all([
    checkService(BACKEND_URLS.STORY_API),
    checkService(BACKEND_URLS.LLM_API),
    checkService(BACKEND_URLS.TTS_API),
  ]);

  return NextResponse.json({
    storyApi,
    llmApi,
    ttsApi,
  });
}
