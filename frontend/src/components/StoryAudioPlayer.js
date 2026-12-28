/**
 * frontend/src/components/StoryAudioPlayer.js
 * ---------------------------------------------------------------------
 * Digital storybook reader with a custom kid-friendly audio player bar.
 */

"use client";

import { useEffect, useRef, useState } from "react";

function formatSeconds(sec) {
  if (!sec || Number.isNaN(sec)) return "0:00";
  const mins = Math.floor(sec / 60);
  const secs = Math.floor(sec % 60);
  return `${mins}:${secs < 10 ? "0" : ""}${secs}`;
}

export default function StoryAudioPlayer({ story }) {
  const audioRef = useRef(null);
  const [playing, setPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);

  const audioUrl = story?.audio_filename
    ? `/api/audio/${encodeURIComponent(story.audio_filename)}`
    : null;

  // Reset playback state whenever a new audio file arrives
  useEffect(() => {
    setPlaying(false);
    setCurrentTime(0);
    setDuration(0);
  }, [audioUrl]);

  if (!story) return null;

  function togglePlay() {
    const el = audioRef.current;
    if (!el) return;
    if (el.paused) {
      el.play();
    } else {
      el.pause();
    }
  }

  function handleSeek(e) {
    const el = audioRef.current;
    if (!el) return;
    const nextTime = Number(e.target.value);
    el.currentTime = nextTime;
    setCurrentTime(nextTime);
  }

  return (
    <section className="card storybook-card">
      <div className="card-header">
        <span className="step-badge success">Storytime</span>
        <h2>{story.title}</h2>
      </div>

      <div className="meta-row">
        <span className="meta-tag">🌍 {story.language}</span>
        <span className="meta-tag">🧒 {story.age_group}</span>
      </div>

      {audioUrl ? (
        <div className="custom-player">
          <audio
            key={audioUrl}
            ref={audioRef}
            src={audioUrl}
            onPlay={() => setPlaying(true)}
            onPause={() => setPlaying(false)}
            onEnded={() => setPlaying(false)}
            onLoadedMetadata={(e) => setDuration(e.currentTarget.duration || 0)}
            onTimeUpdate={(e) => setCurrentTime(e.currentTarget.currentTime || 0)}
          />

          <button
            type="button"
            className="play-circle-btn"
            onClick={togglePlay}
            aria-label={playing ? "Pause story" : "Play story"}
          >
            {playing ? (
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                <rect x="6" y="5" width="4" height="14" rx="1.5" />
                <rect x="14" y="5" width="4" height="14" rx="1.5" />
              </svg>
            ) : (
              <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
                <path d="M8 5.5v13l11-6.5-11-6.5z" />
              </svg>
            )}
          </button>

          <div className="player-track-area">
            <div className="player-top-row">
              <span className="player-label">
                {playing ? (
                  <>
                    <span className="eq-bars" aria-hidden="true">
                      <span />
                      <span />
                      <span />
                    </span>
                    Now Reading Aloud
                  </>
                ) : (
                  "Tap Play to Listen"
                )}
              </span>
              <span className="player-time">
                {formatSeconds(currentTime)} / {formatSeconds(duration)}
              </span>
            </div>

            <input
              type="range"
              className="seek-slider"
              min={0}
              max={duration || 1}
              step={0.1}
              value={currentTime}
              onChange={handleSeek}
              aria-label="Story audio progress"
            />
          </div>
        </div>
      ) : (
        <div className="notice-box">
          ✨ Choose a storyteller above to record a magical voice for this tale!
        </div>
      )}

      <div className="story-divider" aria-hidden="true">
        ✦ ✦ ✦
      </div>

      <article className="story-book-text">
        {story.story_text.split("\n").map((para, idx) =>
          para.trim() ? <p key={idx}>{para}</p> : null
        )}
      </article>
    </section>
  );
}
