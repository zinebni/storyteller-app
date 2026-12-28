/**
 * frontend/src/app/api/stories/[id]/route.js
 * ---------------------------------------------------------------------
 * Next.js BFF Route for a single story in SQLite:
 *   GET    /api/stories/[id] -> Read story details
 *   PUT    /api/stories/[id] -> Edit story title or text
 *   DELETE /api/stories/[id] -> Delete story and its .wav audio file
 */

import { NextResponse } from "next/server";
import { BACKEND_URLS, callFastApiJson } from "@/lib/backendClient";

export async function GET(_request, { params }) {
  try {
    const { id } = await params;
    const data = await callFastApiJson(BACKEND_URLS.STORY_API, `/stories/${id}`);
    return NextResponse.json(data);
  } catch (err) {
    return NextResponse.json(
      { error: err.message || "Story not found." },
      { status: err.status || 404 }
    );
  }
}

export async function PUT(request, { params }) {
  try {
    const { id } = await params;
    const body = await request.json();
    const data = await callFastApiJson(BACKEND_URLS.STORY_API, `/stories/${id}`, {
      method: "PUT",
      body,
    });
    return NextResponse.json(data);
  } catch (err) {
    return NextResponse.json(
      { error: err.message || "Failed to update story." },
      { status: err.status || 500 }
    );
  }
}

export async function DELETE(_request, { params }) {
  try {
    const { id } = await params;
    const data = await callFastApiJson(BACKEND_URLS.STORY_API, `/stories/${id}`, {
      method: "DELETE",
    });
    return NextResponse.json(data);
  } catch (err) {
    return NextResponse.json(
      { error: err.message || "Failed to delete story." },
      { status: err.status || 500 }
    );
  }
}
