/**
 * frontend/src/app/api/stories/[id]/voice/route.js
 * ---------------------------------------------------------------------
 * Next.js BFF Orchestration Route: POST /api/stories/[id]/voice
 * 1. Fetches story text & language from SQLite Story API (Port 8000).
 * 2. Frees Qwen LLM from RAM (Port 8001) so 16 GB laptops have plenty of RAM.
 * 3. Calls Local Qwen3-TTS VoiceDesign API (Port 8002) to create custom voice.
 * 4. Saves the generated .wav filename into SQLite (Port 8000).
 */

import { NextResponse } from "next/server";
import { BACKEND_URLS, callFastApiJson } from "@/lib/backendClient";

export async function POST(request, { params }) {
  try {
    const { id } = await params;
    const { voice_prompt } = await request.json();

    // Step 1: Load the story from SQLite
    const { story } = await callFastApiJson(BACKEND_URLS.STORY_API, `/stories/${id}`);

    // Step 2: Best-effort unload of Qwen LLM to save ~2.3 GB RAM before TTS runs
    await callFastApiJson(BACKEND_URLS.LLM_API, "/unload", {
      method: "POST",
      timeoutMs: 5000,
    }).catch(() => null);

    // Step 3: Generate custom narrator audio with Qwen3-TTS VoiceDesign on CPU
    // Include title so the narrator naturally reads the story title first
    const fullText = story.title
      ? `Title: ${story.title}\n\n${story.story_text}`
      : story.story_text;

    const ttsResult = await callFastApiJson(BACKEND_URLS.TTS_API, "/generate-voice", {
      method: "POST",
      body: {
        story_id: Number(id),
        title: story.title || "",
        text: fullText,
        voice_prompt,
        language: story.language || "English",
      },
    });

    // Step 4: Save the .wav filename & voice description in SQLite
    const updated = await callFastApiJson(
      BACKEND_URLS.STORY_API,
      `/stories/${id}/audio`,
      {
        method: "PUT",
        body: {
          voice_prompt,
          audio_filename: ttsResult.audio_filename,
        },
      }
    );

    return NextResponse.json({
      story: updated.story,
      audio_meta: ttsResult,
    });
  } catch (err) {
    return NextResponse.json(
      { error: err.message || "Voice generation failed." },
      { status: err.status || 500 }
    );
  }
}
