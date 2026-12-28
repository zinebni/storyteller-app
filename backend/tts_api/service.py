"""
backend/tts_api/service.py
---------------------------------------------------------------------
Runs Qwen3-TTS VoiceDesign synthesis in a dedicated worker subprocess
so that 100% of CPU RAM and Windows virtual commit memory are released
back to Windows as soon as the .wav file is written.
"""

import json
import subprocess
import sys
import threading
from typing import Any, Dict
from backend.common.config import ROOT_DIR, TTS_MODEL_DIR, is_model_downloaded

RESULT_PREFIX = "RESULT_JSON:" #prefix to identify the result
_tts_lock = threading.Lock() #pour éviter que deux requêtes ne lancent l'IA en même temps sur ton CPU.


def synthesize_story_voice(
    story_id: int,
    text: str,
    voice_prompt: str,
    language: str = "English",
    title: str = "",
) -> Dict[str, Any]:
    """Spawn the low-RAM bfloat16 TTS worker to synthesize `.wav` audio."""
    if not is_model_downloaded(TTS_MODEL_DIR):
        raise FileNotFoundError(
            f"Local Qwen3-TTS VoiceDesign model not found in '{TTS_MODEL_DIR}'. "
            "Please download it first with: python models/download_models.py"
        )
    #toutes les données reçues de FastAPI dans payload
    payload = {
        "story_id": story_id,
        "title": title,
        "text": text,
        "voice_prompt": voice_prompt,
        "language": language,
    }
    #Envoie le JSON dans stdin du worker (entréeStandard: stdin (entrée) et stdout (sortie))
    with _tts_lock:
        print(f"[TTS API] Synthesizing voice for story #{story_id} on CPU (bfloat16 low-RAM worker)...")
        proc = subprocess.run(
            [sys.executable, "-m", "backend.tts_api.worker"],
            input=json.dumps(payload),#convert the payload to a JSON string
            text=True,
            encoding="utf-8",
            capture_output=True,
            cwd=str(ROOT_DIR),
            check=False,
        )
    # si le worker retourne une erreur
    if proc.returncode != 0:
        err_tail = (proc.stderr or proc.stdout or "Unknown TTS worker error").strip()[-600:]
        raise RuntimeError(err_tail)
    #######################################################
    # parcourt les lignes capturées dans proc.stdout 
    # en partant de la fin (reversed(...)) 
    # et cherche la ligne qui commence par "RESULT_JSON:"
    #######################################################
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith(RESULT_PREFIX):
            result = json.loads(line[len(RESULT_PREFIX):])
            print(
                f"[TTS API] Saved {result['audio_filename']} "
                f"({result['duration_seconds']}s audio in {result['generation_time_seconds']}s) & freed RAM!"
            )
            return result

    raise RuntimeError("TTS worker finished without returning audio metadata.")
