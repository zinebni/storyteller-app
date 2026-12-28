/**
 * frontend/src/app/stories/[id]/page.js
 * ---------------------------------------------------------------------
 * Single Story Reader Page (`/stories/[id]`):
 * Read & listen to a story, or open the voice studio to try a new voice.
 */

"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";
import StoryAudioPlayer from "@/components/StoryAudioPlayer";
import VoiceDesignerPanel from "@/components/VoiceDesignerPanel";

export default function SingleStoryPage({ params }) {
  const { id } = use(params);
  const [story, setStory] = useState(null);
  const [showVoiceStudio, setShowVoiceStudio] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`/api/stories/${id}`)
      .then(async (res) => {
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Story not found.");
        setStory(data.story);
        if (!data.story.audio_filename) {
          setShowVoiceStudio(true);
        }
      })
      .catch((err) => setError(err.message));
  }, [id]);

  if (error) {
    return (
      <div className="card">
        <div className="error-box" style={{ marginBottom: "1rem" }}>
          {error}
        </div>
        <Link href="/stories" className="secondary-btn">
          ← Back to Bookshelf
        </Link>
      </div>
    );
  }

  if (!story) {
    return <div className="notice-box">Opening storybook...</div>;
  }

  return (
    <div>
      <div className="top-bar-actions">
        <Link href="/stories" className="secondary-btn">
          ← Back to Bookshelf
        </Link>
        <button
          type="button"
          className="secondary-btn"
          onClick={() => setShowVoiceStudio((v) => !v)}
        >
          {showVoiceStudio ? "✕ Close Voice Options" : "🎭 Change Voice or Edit Story"}
        </button>
      </div>

      <StoryAudioPlayer story={story} />

      {showVoiceStudio && (
        <VoiceDesignerPanel
          story={story}
          onStoryUpdated={(updated) => setStory(updated)}
        />
      )}
    </div>
  );
}
