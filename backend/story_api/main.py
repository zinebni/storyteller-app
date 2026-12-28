"""
backend/story_api/main.py
---------------------------------------------------------------------
Main Story Backend FastAPI Service (Port 8000).
Responsibilities:
- Create, list, read, update, and delete kids stories in SQLite.
- Attach generated VoiceDesign .wav audio filenames to stories.
- Stream saved .wav audio files from `backend/database/audio/`.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from backend.common.config import AUDIO_DIR, STORY_API_PORT
from backend.database import db

app = FastAPI(
    title="Kids Storyteller - SQLite Story API",
    description="Stores kids stories and serves generated voice audio files.",
    version="1.0.0",
)


@app.on_event("startup")
def startup_event() -> None:
    """Initialize the SQLite database table when the server starts."""
    db.init_db()


# ------------------------- Request Schemas -------------------------

class StoryCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    topic: str = Field(default="Custom Story", max_length=300)
    age_group: str = Field(default="4-7 years", max_length=50)
    language: str = Field(default="English", max_length=40)
    story_text: str = Field(..., min_length=5, max_length=4000)
    voice_prompt: str = Field(default="", max_length=500)


class StoryTextUpdateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    story_text: str = Field(..., min_length=5, max_length=4000)


class StoryAudioUpdateRequest(BaseModel):
    voice_prompt: str = Field(..., min_length=3, max_length=500)
    audio_filename: str = Field(..., min_length=5, max_length=255)


# ---------------------------- Endpoints ----------------------------

@app.get("/health")
def health_check():
    """Confirm SQLite Story API is running."""
    return {"status": "ok", "service": "story_api", "port": STORY_API_PORT}


@app.get("/stories")
def get_all_stories():
    """Return every saved story from SQLite (newest first)."""
    return {"stories": db.list_stories()}


@app.post("/stories")
def save_new_story(payload: StoryCreateRequest):
    """Save a newly generated or manually written kids story in SQLite."""
    story = db.create_story(
        title=payload.title.strip(),
        topic=payload.topic.strip(),
        age_group=payload.age_group,
        language=payload.language,
        story_text=payload.story_text.strip(),
        voice_prompt=payload.voice_prompt.strip(),
    )
    return {"story": story}


@app.get("/stories/{story_id}")
def get_single_story(story_id: int):
    """Fetch one story by ID."""
    story = db.get_story(story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found.")
    return {"story": story}


@app.put("/stories/{story_id}")
def edit_story(story_id: int, payload: StoryTextUpdateRequest):
    """Update a story's title or text."""
    if not db.get_story(story_id):
        raise HTTPException(status_code=404, detail="Story not found.")
    updated = db.update_story_text(story_id, payload.title.strip(), payload.story_text.strip())
    return {"story": updated}


@app.put("/stories/{story_id}/audio")
def attach_story_audio(story_id: int, payload: StoryAudioUpdateRequest):
    """Attach a generated Qwen3-TTS .wav filename and voice prompt to a story."""
    if not db.get_story(story_id):
        raise HTTPException(status_code=404, detail="Story not found.")
    updated = db.update_story_audio(
        story_id=story_id,
        voice_prompt=payload.voice_prompt.strip(),
        audio_filename=payload.audio_filename.strip(),
    )
    return {"story": updated}


@app.delete("/stories/{story_id}")
def remove_story(story_id: int):
    """Delete a story and its audio file."""
    deleted = db.delete_story(story_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Story not found.")
    return {"deleted": True, "id": story_id}


@app.get("/audio/{filename}")
def stream_audio_file(filename: str):
    """Serve a generated .wav audio file safely from the local audio directory."""
    safe_name = filename.replace("/", "").replace("\\", "").replace("..", "")
    file_path = AUDIO_DIR / safe_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found.")
    return FileResponse(path=file_path, media_type="audio/wav", filename=safe_name)
