/**
 * frontend/src/components/StoryGeneratorForm.js
 * ---------------------------------------------------------------------
 * Step 1: Parent or child picks a story idea (or writes their own tale).
 */

"use client";

import { useState } from "react";
import { AGE_GROUPS, STORY_LANGUAGES } from "@/lib/voicePresets";

const QUICK_TOPICS = [
  "A brave little squirrel learning to share",
  "A sleepy star looking for a cloud pillow",
  "A paper boat sailing across a garden puddle",
];

export default function StoryGeneratorForm({ onStoryCreated }) {
  const [mode, setMode] = useState("ai"); // "ai" or "manual"
  const [topic, setTopic] = useState(QUICK_TOPICS[0]);
  const [ageGroup, setAgeGroup] = useState("4-7 years");
  const [language, setLanguage] = useState("English");
  const [length, setLength] = useState("short");

  const [manualTitle, setManualTitle] = useState("");
  const [manualText, setManualText] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const endpoint = mode === "ai" ? "/api/stories/generate" : "/api/stories";
      const payload =
        mode === "ai"
          ? { topic, age_group: ageGroup, language, length }
          : {
              title: manualTitle || "My Bedtime Story",
              topic: "Family Story",
              age_group: ageGroup,
              language,
              story_text: manualText,
            };

      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || "Could not create your story right now.");
      }

      onStoryCreated(data.story);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <div className="card-header">
        <span className="step-badge">Step 1</span>
        <h2>Imagine Your Story</h2>
      </div>

      {/* Mode switcher: Magic Story Maker vs Write Your Own */}
      <div className="segmented-tabs">
        <button
          type="button"
          className={mode === "ai" ? "seg-btn active" : "seg-btn"}
          onClick={() => setMode("ai")}
        >
          ✨ Magic Story Maker
        </button>
        <button
          type="button"
          className={mode === "manual" ? "seg-btn active" : "seg-btn"}
          onClick={() => setMode("manual")}
        >
          ✍️ Write Your Own
        </button>
      </div>

      <form onSubmit={handleSubmit} className="form-stack">
        {mode === "ai" ? (
          <>
            <label className="field-label">
              What adventure should we tell today?
              <input
                type="text"
                className="input"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="e.g., A friendly dragon who paints rainbows in the sky"
                required
              />
            </label>

            <div className="chip-row">
              {QUICK_TOPICS.map((idea) => (
                <button
                  key={idea}
                  type="button"
                  className="chip"
                  onClick={() => setTopic(idea)}
                >
                  ✨ {idea}
                </button>
              ))}
            </div>
          </>
        ) : (
          <>
            <label className="field-label">
              Story Title
              <input
                type="text"
                className="input"
                value={manualTitle}
                onChange={(e) => setManualTitle(e.target.value)}
                placeholder="The Sleepy Little Bunny"
                required
              />
            </label>
            <label className="field-label">
              Your Story
              <textarea
                className="textarea"
                rows={4}
                value={manualText}
                onChange={(e) => setManualText(e.target.value)}
                placeholder="Once upon a time, in a quiet moonlit meadow..."
                required
              />
            </label>
          </>
        )}

        <div className="grid-3">
          <label className="field-label">
            Language
            <select
              className="input"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
            >
              {STORY_LANGUAGES.map((lang) => (
                <option key={lang} value={lang}>
                  {lang}
                </option>
              ))}
            </select>
          </label>

          <label className="field-label">
            Child&apos;s Age
            <select
              className="input"
              value={ageGroup}
              onChange={(e) => setAgeGroup(e.target.value)}
            >
              {AGE_GROUPS.map((age) => (
                <option key={age} value={age}>
                  {age}
                </option>
              ))}
            </select>
          </label>

          {mode === "ai" && (
            <label className="field-label">
              Reading Time
              <select
                className="input"
                value={length}
                onChange={(e) => setLength(e.target.value)}
              >
                <option value="short">Quick Tale (~1 min)</option>
                <option value="medium">Bedtime Story (~2 min)</option>
              </select>
            </label>
          )}
        </div>

        {error && <div className="error-box">{error}</div>}

        <button type="submit" className="primary-btn" disabled={loading}>
          {loading
            ? "✨ Weaving your magical story..."
            : mode === "ai"
            ? "✨ Create Magical Story"
            : "📖 Continue with My Story"}
        </button>
      </form>
    </section>
  );
}
