"""
backend/llm_api/service.py
---------------------------------------------------------------------
Runs the Qwen LLM story generator inside a clean worker subprocess so
that 100% of CPU RAM and Windows virtual commit memory are freed as
soon as story generation completes.
"""

import json
import subprocess
import sys
import threading
from typing import Dict
from backend.common.config import LLM_MODEL_DIR, ROOT_DIR, is_model_downloaded

RESULT_PREFIX = "RESULT_JSON:"
_llm_lock = threading.Lock()


def generate_kids_story(
    topic: str,
    age_group: str = "4-7 years",
    language: str = "English",
    length: str = "short",
) -> Dict[str, str]:
    """Spawn the bfloat16 CPU worker to generate a story, then free all RAM."""
    if not is_model_downloaded(LLM_MODEL_DIR):
        raise FileNotFoundError(
            f"Local Qwen LLM not found in '{LLM_MODEL_DIR}'. "
            "Please download it first with: python models/download_models.py"
        )

    payload = {
        "topic": topic,
        "age_group": age_group,
        "language": language,
        "length": length,
    }

    with _llm_lock:
        print(f"[LLM API] Generating '{topic}' on CPU (bfloat16 low-RAM worker)...")
        proc = subprocess.run(
            [sys.executable, "-m", "backend.llm_api.worker"],
            input=json.dumps(payload),
            text=True,
            encoding="utf-8",
            capture_output=True,
            cwd=str(ROOT_DIR),
            check=False,
        )

    if proc.returncode != 0:
        err_tail = (proc.stderr or proc.stdout or "Unknown LLM worker error").strip()[-600:]
        raise RuntimeError(err_tail)

        
    #######################################################
    # parcourt les lignes capturées dans proc.stdout 
    # en partant de la fin (reversed(...)) 
    # et cherche la ligne qui commence par "RESULT_JSON:"
    #######################################################
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith(RESULT_PREFIX):
            print("[LLM API] Story generated and worker RAM released!")
            return json.loads(line[len(RESULT_PREFIX):])

    raise RuntimeError("LLM worker finished without returning story JSON.")
