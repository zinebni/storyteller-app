/**
 * frontend/src/components/VoiceDesignerPanel.js
 * ---------------------------------------------------------------------
 * Step 2: Parent or child picks a storyteller character (or describes any
 * custom voice) and generates the narrated audio.
 */

"use client";

import { useEffect, useState } from "react";
import { VOICE_PRESETS } from "@/lib/voicePresets";

export default function VoiceDesignerPanel({ story, onStoryUpdated }) {
  const [title, setTitle] = useState(story.title);
  const [storyText, setStoryText] = useState(story.story_text);
  const [voicePrompt, setVoicePrompt] = useState(
    story.voice_prompt || VOICE_PRESETS[0].prompt
  );

  const [savingText, setSavingText] = useState(false);
  const [generatingVoice, setGeneratingVoice] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    setTitle(story.title);
    setStoryText(story.story_text);
    setVoicePrompt(story.voice_prompt || VOICE_PRESETS[0].prompt);
    setError("");
  }, [story]);

  useEffect(() => {
    if (!generatingVoice) {
      setElapsedSec(0);
      return;
    }
    const timer = setInterval(() => setElapsedSec((s) => s + 1), 1000);
    return () => clearInterval(timer);
  }, [generatingVoice]);

  async function saveTextEditsIfChanged() {
    if (title === story.title && storyText === story.story_text) return;
    setSavingText(true);
    const res = await fetch(`/api/stories/${story.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, story_text: storyText }),
    });
    setSavingText(false);
    if (!res.ok) {
      const data = await res.json();
      throw new Error(data.error || "Could not save story changes.");
    }
  }

  async function handleGenerateVoice(e) {
    e.preventDefault();
    setError("");
    setGeneratingVoice(true);

    try {
      await saveTextEditsIfChanged();

      const res = await fetch(`/api/stories/${story.id}/voice`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ voice_prompt: voicePrompt }),
      });
      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || "Could not create the voice right now.");
      }

      onStoryUpdated(data.story);
    } catch (err) {
      setError(err.message);
    } finally {
      setGeneratingVoice(false);
    }
  }

  return (
    <section className="card">
      <div className="card-header">
        <span className="step-badge warm">Step 2</span>
        <h2>Choose Your Storyteller</h2>
      </div>

      <form onSubmit={handleGenerateVoice} className="form-stack">
        <label className="field-label">
          Story Title
          <input
            type="text"
            className="input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />
        </label>

        <label className="field-label">
          <span>
            Story Pages{" "}
            <span className="field-hint">(you can touch up any words before recording)</span>
          </span>
          <textarea
            className="textarea"
            rows={5}
            value={storyText}
            onChange={(e) => setStoryText(e.target.value)}
            required
          />
        </label>

        <div>
          <span className="field-title">Pick a Storyteller Character:</span>
          <div className="preset-grid">
            {VOICE_PRESETS.map((preset) => (
              <button
                key={preset.id}
                type="button"
                className={
                  voicePrompt === preset.prompt ? "preset-card selected" : "preset-card"
                }
                onClick={() => setVoicePrompt(preset.prompt)}
              >
                <span className="preset-avatar">{preset.emoji}</span>
                <span className="preset-name">{preset.label}</span>
                <span className="preset-vibe">{preset.vibe}</span>
              </button>
            ))}
          </div>
        </div>

        <label className="field-label">
          <span>
            Or describe your own custom voice{" "}
            <span className="field-hint">(tone, mood, pace)</span>
          </span>
          <textarea
            className="textarea"
            rows={2}
            value={voicePrompt}
            onChange={(e) => setVoicePrompt(e.target.value)}
            placeholder="e.g., A gentle, cheerful storyteller speaking softly for bedtime..."
            required
          />
        </label>

        {error && <div className="error-box">{error}</div>}

        <button
          type="submit"
          className="primary-btn accent"
          disabled={generatingVoice || savingText}
        >
          {generatingVoice
            ? `🎙️ Recording storyteller voice... (${elapsedSec}s)`
            : story.audio_filename
            ? "🎭 Try a New Voice"
            : "🎙️ Bring Story to Life"}
        </button>

        {generatingVoice && (
          <p className="crafting-hint">
            🌙 Crafting an expressive voice takes a short moment — get cozy while we prepare your audio!
          </p>
        )}
      </form>
    </section>
  );
}
