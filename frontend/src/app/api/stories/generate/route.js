/**
 * frontend/src/app/api/stories/generate/route.js
 * ---------------------------------------------------------------------
 * Next.js BFF Orchestration Route: POST /api/stories/generate
 * 1. Calls Local Qwen LLM FastAPI (Port 8001) to generate a kids story on CPU.
 * 2. Saves the generated story directly in SQLite via Story API (Port 8000).
 * 3. Returns the saved story object to the React UI.
 */

import { NextResponse } from "next/server";
import { BACKEND_URLS, callFastApiJson } from "@/lib/backendClient";

export async function POST(request) {
  try {
    const { topic, age_group, language, length } = await request.json();

    // Step 1: Ask the local Qwen LLM service (Port 8001) to write the story
    const generated = await callFastApiJson(BACKEND_URLS.LLM_API, "/generate-story", {
      method: "POST",
      body: { topic, age_group, language, length },
    });

    // Step 2: Store the story immediately in SQLite (Port 8000)
    const saved = await callFastApiJson(BACKEND_URLS.STORY_API, "/stories", {
      method: "POST",
      body: {
        title: generated.title,
        topic,
        age_group: generated.age_group,
        language: generated.language,
        story_text: generated.story_text,
      },
    });

    return NextResponse.json(saved, { status: 201 });
  } catch (err) {
    return NextResponse.json(
      { error: err.message || "Story generation failed." },
      { status: err.status || 500 }
    );
  }
}
