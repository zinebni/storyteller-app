/**
 * frontend/src/app/page.js
 * ---------------------------------------------------------------------
 * Home Page (`/`):
 * 1. Create or write a magical kids story.
 * 2. Pick a storyteller character & bring the tale to life with voice.
 * 3. Read & listen together!
 */

"use client";

import { useState } from "react";
import Link from "next/link";
import StoryGeneratorForm from "@/components/StoryGeneratorForm";
import VoiceDesignerPanel from "@/components/VoiceDesignerPanel";
import StoryAudioPlayer from "@/components/StoryAudioPlayer";

export default function HomePage() {
  const [currentStory, setCurrentStory] = useState(null);

  return (
    <div>
      <div className="hero">
        <span className="hero-badge">🌙 Bedtime &amp; Anytime Audio Tales</span>
        <h1>
          Every Night Deserves a{" "}
          <span className="hero-highlight">Magical New Story</span>
        </h1>
        <p>
          Dream up an adventure for your little one, pick a warm storyteller voice,
          and press play to listen together.
        </p>
      </div>

      {/* Step 1: Imagine or write a kids story */}
      <StoryGeneratorForm onStoryCreated={(story) => setCurrentStory(story)} />

      {/* Step 2 & Storytime Player appear once a story is ready */}
      {currentStory && (
        <>
          <VoiceDesignerPanel
            story={currentStory}
            onStoryUpdated={(updated) => setCurrentStory(updated)}
          />

          <StoryAudioPlayer story={currentStory} />

          <div style={{ textAlign: "center", marginTop: "0.75rem" }}>
            <Link href="/stories" className="secondary-btn">
              📚 Browse All Saved Tales on Your Bookshelf →
            </Link>
          </div>
        </>
      )}
    </div>
  );
}
