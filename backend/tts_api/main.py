"""
backend/tts_api/main.py
---------------------------------------------------------------------
Dedicated FastAPI Service #2: Local Qwen3-TTS VoiceDesign API (Port 8002).
Stays ultra-lightweight (~35 MB RAM) when idle because Qwen3-TTS runs
inside a short-lived `bfloat16` worker subprocess during synthesis.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field  #pydantic is used for data validation, BaseModel is used to create data models
from backend.common.config import TTS_API_PORT, TTS_MODEL_DIR, is_model_downloaded
from backend.tts_api.service import synthesize_story_voice

app = FastAPI(
    title="Kids Storyteller - Local Qwen3-TTS VoiceDesign API",
    description="Creates custom story narrator voices from text prompts on CPU.",
    version="1.0.0",
)

#data model for the request payload: ensures data is valid and in the correct format
class GenerateVoiceRequest(BaseModel):
    story_id: int = Field(..., ge=1) 
    title: str = Field(default="", max_length=200, description="Story title spoken first")
    text: str = Field(..., min_length=3, max_length=3000, description="Story text to narrate")
    voice_prompt: str = Field(
        ...,
        min_length=5,
        max_length=500,
        description="Natural language description of the desired narrator voice",
    )
    language: str = Field(default="English", max_length=40)


@app.get("/health")
def health_check():
    """Report service status and whether Qwen3-TTS VoiceDesign weights exist locally."""
    return {
        "status": "ok",
        "service": "tts_api",
        "port": TTS_API_PORT,
        "model_downloaded": is_model_downloaded(TTS_MODEL_DIR),
        "local_model_dir": str(TTS_MODEL_DIR),
    }


@app.post("/generate-voice")
def create_voice_audio(payload: GenerateVoiceRequest):
    """Synthesize speech locally on CPU with Qwen3-TTS VoiceDesign."""
    try:
        return synthesize_story_voice(
            story_id=payload.story_id,
            title=payload.title,
            text=payload.text,
            voice_prompt=payload.voice_prompt,
            language=payload.language,
        )
    except FileNotFoundError as err:
        raise HTTPException(status_code=503, detail=str(err)) from err
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"TTS voice generation failed: {err}") from err


@app.post("/unload")
def free_tts_memory():
    """Compatibility endpoint (worker subprocess automatically frees RAM after each run)."""
    return {"unloaded": True}
