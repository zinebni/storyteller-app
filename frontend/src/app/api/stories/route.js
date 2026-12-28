/**
 * frontend/src/app/api/stories/route.js
 * ---------------------------------------------------------------------
 * Next.js BFF Route:
 *   GET  /api/stories -> Fetch all saved kids stories from SQLite (Port 8000)
 *   POST /api/stories -> Save a custom story written by parent/kid into SQLite
 */

import { NextResponse } from "next/server";
import { BACKEND_URLS, callFastApiJson } from "@/lib/backendClient";

export async function GET() {
  try {
    const data = await callFastApiJson(BACKEND_URLS.STORY_API, "/stories");
    return NextResponse.json(data);
  } catch (err) {
    return NextResponse.json(
      { error: err.message || "Failed to load stories." },
      { status: err.status || 502 }
    );
  }
}

export async function POST(request) {
  try {
    const body = await request.json();
    const data = await callFastApiJson(BACKEND_URLS.STORY_API, "/stories", {
      method: "POST",
      body,
    });
    return NextResponse.json(data, { status: 201 });
  } catch (err) {
    return NextResponse.json(
      { error: err.message || "Failed to save story." },
      { status: err.status || 500 }
    );
  }
}
