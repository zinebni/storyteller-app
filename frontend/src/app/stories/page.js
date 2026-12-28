/**
 * frontend/src/app/stories/page.js
 * ---------------------------------------------------------------------
 * Family Story Bookshelf (`/stories`):
 * Browse and replay all saved bedtime stories anytime.
 */

"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

export default function StoriesLibraryPage() {
  const [stories, setStories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/stories")
      .then(async (res) => {
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Could not open your bookshelf.");
        setStories(data.stories || []);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  async function handleDelete(id) {
    if (!window.confirm("Remove this story from your bookshelf?")) return;
    await fetch(`/api/stories/${id}`, { method: "DELETE" });
    setStories((prev) => prev.filter((item) => item.id !== id));
  }

  return (
    <div>
      <div className="hero">
        <span className="hero-badge">📚 Family Collection</span>
        <h1>Your Story Bookshelf</h1>
        <p>Tap any tale to read along or listen to your favorite adventures again.</p>
      </div>

      {error && <div className="error-box" style={{ marginBottom: "1rem" }}>{error}</div>}

      {loading ? (
        <div className="notice-box">Opening your bookshelf...</div>
      ) : stories.length === 0 ? (
        <div className="card" style={{ textAlign: "center", padding: "2.4rem 1.5rem" }}>
          <p style={{ fontSize: "1.08rem", marginBottom: "1.25rem", color: "var(--text-muted)" }}>
            Your bookshelf is waiting for its very first bedtime adventure!
          </p>
          <Link href="/" className="primary-btn" style={{ display: "inline-flex", alignItems: "center" }}>
            ✨ Create Your First Story
          </Link>
        </div>
      ) : (
        <div className="library-grid">
          {stories.map((story) => (
            <div key={story.id} className="card story-tile">
              <div>
                <h3 className="tile-title">{story.title}</h3>
                <div className="meta-row">
                  <span className="meta-tag">🌍 {story.language}</span>
                  <span className="meta-tag">🧒 {story.age_group}</span>
                </div>
                <p className="story-snippet">
                  {story.story_text.length > 135
                    ? `${story.story_text.slice(0, 135)}...`
                    : story.story_text}
                </p>
              </div>

              <div>
                {story.audio_filename ? (
                  <audio
                    controls
                    className="mini-audio"
                    src={`/api/audio/${encodeURIComponent(story.audio_filename)}`}
                  />
                ) : (
                  <div className="notice-box" style={{ padding: "0.45rem 0.7rem", marginBottom: 0 }}>
                    🎙️ Ready for a voice
                  </div>
                )}

                <div className="tile-actions">
                  <Link href={`/stories/${story.id}`} className="secondary-btn">
                    📖 Read &amp; Listen
                  </Link>
                  <button
                    type="button"
                    className="danger-btn"
                    onClick={() => handleDelete(story.id)}
                  >
                    Remove
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
