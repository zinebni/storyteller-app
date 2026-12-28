"""
models/download_models.py
---------------------------------------------------------------------
Downloads the required AI models from Hugging Face directly into the
local `models/` folder so the whole app runs 100% offline on your PC.

Models downloaded (~5.7 GB total, safe for 38 GB free SSD space):
1. Qwen/Qwen3-0.6B                       -> models/qwen-story-llm
2. Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign  -> models/qwen3-tts-voicedesign

Usage (inside activated venv):
    python models/download_models.py
    python models/download_models.py --only llm
    python models/download_models.py --only tts
"""

import argparse
import shutil
from pathlib import Path
from huggingface_hub import snapshot_download

# Base folder where all local AI models live: storyteller-app/models/
MODELS_DIR = Path(__file__).resolve().parent

# Hugging Face model IDs mapped to their local folder names
MODELS_TO_DOWNLOAD = {
    "llm": {
        "repo_id": "Qwen/Qwen3-0.6B",
        "local_dir": MODELS_DIR / "qwen-story-llm",
        "description": "Qwen3 0.6B LLM (Kids Story Generator - CPU friendly)",
    },
    "tts": {
        "repo_id": "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
        "local_dir": MODELS_DIR / "qwen3-tts-voicedesign",
        "description": "Qwen3-TTS 1.7B VoiceDesign (Creates custom voices from text descriptions)",
    },
}


def check_disk_space(min_free_gb: float = 8.0) -> None:
    """Warn the user if free SSD space is getting low."""
    total, used, free = shutil.disk_usage(MODELS_DIR)
    free_gb = free / (1024 ** 3)
    print(f"[Disk Check] Free space on drive: {free_gb:.1f} GB")
    if free_gb < min_free_gb:
        print(f"[Warning] Less than {min_free_gb} GB free. Download needs ~5.7 GB.")


def download_one_model(key: str) -> None:
    """Download a single model from Hugging Face directly into its local folder."""
    info = MODELS_TO_DOWNLOAD[key]
    local_dir = info["local_dir"]
    local_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 68)
    print(f"Downloading: {info['description']}")
    print(f"From Hugging Face : {info['repo_id']}")
    print(f"Saving locally to : {local_dir}")
    print("=" * 68)

    # `local_dir` saves weights directly inside `models/...` without duplicating
    # another copy in the global Hugging Face cache (saves ~5.7 GB of SSD space!).
    snapshot_download(
        repo_id=info["repo_id"],
        local_dir=str(local_dir),
    )
    print(f"[Done] Saved {info['repo_id']} -> {local_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Download local Qwen models from Hugging Face.")
    parser.add_argument(
        "--only",
        choices=["all", "llm", "tts"],
        default="all",
        help="Download both models ('all') or just 'llm' or 'tts'.",
    )
    args = parser.parse_args()

    check_disk_space()

    keys = ["llm", "tts"] if args.only == "all" else [args.only]
    for key in keys:
        download_one_model(key)

    print("\nAll requested models are ready in the local `models/` folder!")


if __name__ == "__main__":
    main()
