"""
backend/llm_api/main.py
---------------------------------------------------------------------
Dedicated FastAPI Service #1: Local Qwen LLM Story Generator (Port 8001).
Stays ultra-lightweight (~35 MB RAM) when idle because PyTorch runs
only inside a short-lived worker subprocess during generation.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from backend.common.config import LLM_API_PORT, LLM_MODEL_DIR, is_model_downloaded
from backend.llm_api.service import generate_kids_story

app = FastAPI(
    title="Kids Storyteller - Local Qwen LLM API",
    description="Generates kids stories locally on CPU using Qwen LLM.",
    version="1.0.0",
)


class GenerateStoryRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=300, description="What the kids story is about")
    age_group: str = Field(default="4-7 years", max_length=50)
    language: str = Field(default="English", max_length=40)
    length: str = Field(default="short", pattern="^(short|medium)$")


@app.get("/health")
def health_check():
    """Report service status and whether the local Qwen LLM weights exist on disk."""
    return {
        "status": "ok",
        "service": "llm_api",
        "port": LLM_API_PORT,
        "model_downloaded": is_model_downloaded(LLM_MODEL_DIR),
        "local_model_dir": str(LLM_MODEL_DIR),
    }


@app.post("/generate-story")
def create_story_text(payload: GenerateStoryRequest):
    """Generate a kids story on CPU using the local Qwen LLM."""
    try:
        return generate_kids_story(
            topic=payload.topic,
            age_group=payload.age_group,
            language=payload.language,
            length=payload.length,
        )
    except FileNotFoundError as err:
        raise HTTPException(status_code=503, detail=str(err)) from err
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"LLM generation failed: {err}") from err


@app.post("/unload")
def free_llm_memory():
    """Compatibility endpoint (worker subprocess automatically frees RAM after each run)."""
    return {"unloaded": True}
