"""
backend/common/config.py
---------------------------------------------------------------------
Shared paths, ports, and CPU settings tuned for an Intel Core i5-1145G7
laptop (4 physical cores / 8 threads, 16 GB RAM, CPU-only, Windows).
"""

from pathlib import Path

# Project root folder: storyteller-app/
ROOT_DIR = Path(__file__).resolve().parents[2]

# Local Hugging Face model folders inside storyteller-app/models/
MODELS_DIR = ROOT_DIR / "models"
LLM_MODEL_DIR = MODELS_DIR / "qwen-story-llm"
TTS_MODEL_DIR = MODELS_DIR / "qwen3-tts-voicedesign"

# SQLite database file and generated .wav audio folder
DATABASE_DIR = ROOT_DIR / "backend" / "database"
DB_PATH = DATABASE_DIR / "stories.db"
AUDIO_DIR = DATABASE_DIR / "audio"

# Ensure database and audio folders exist
DATABASE_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# Ports for each separate FastAPI service
STORY_API_PORT = 8000  # Main SQLite Story & Audio FastAPI service
LLM_API_PORT = 8001    # Qwen LLM Story Generator FastAPI service
TTS_API_PORT = 8002    # Qwen3-TTS VoiceDesign FastAPI service

# Intel Core i5-1145G7 has 4 physical cores. Using 4 threads gives
# strong CPU inference throughput while keeping Windows responsive.
CPU_THREADS = 4


def is_model_downloaded(model_folder: Path) -> bool:
    """Return True if a local Hugging Face model folder has config + weights."""
    if not model_folder.exists():
        return False
    has_config = (model_folder / "config.json").exists()
    has_weights = any(model_folder.glob("*.safetensors")) or any(model_folder.glob("*.bin"))
    return has_config and has_weights
