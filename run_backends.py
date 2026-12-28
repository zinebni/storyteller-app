"""
run_backends.py
---------------------------------------------------------------------
Helper launcher that starts all three FastAPI services together in one
PowerShell terminal (and cleanly stops all three when you press Ctrl+C):

  1. Story & SQLite API         -> http://127.0.0.1:8000
  2. Local Qwen LLM API         -> http://127.0.0.1:8001
  3. Local Qwen3-TTS Voice API  -> http://127.0.0.1:8002

You can also run each FastAPI service individually in separate terminals
(see README.md for individual commands).
"""

import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

SERVICES = [
    ("Story SQLite API", "backend.story_api.main:app", 8000),
    ("Qwen LLM Story API", "backend.llm_api.main:app", 8001),
    ("Qwen3-TTS VoiceDesign API", "backend.tts_api.main:app", 8002),
]


def main() -> None:
    processes = []
    print("=" * 65)
    print("Starting Kids Storyteller Local FastAPI Services (CPU Mode)...")
    print("=" * 65)

    try:
        for name, app_module, port in SERVICES:
            cmd = [
                sys.executable,
                "-m",
                "uvicorn",
                app_module,
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ]
            print(f" -> Starting {name} on http://127.0.0.1:{port}")
            proc = subprocess.Popen(cmd, cwd=str(ROOT_DIR))
            processes.append((name, proc))

        print("\nAll 3 FastAPI backend services are running! Press Ctrl+C to stop.\n")

        # Keep launcher alive until Ctrl+C or a child process exits unexpectedly
        while True:
            for name, proc in processes:
                if proc.poll() is not None:
                    print(f"\n[Stopped] {name} exited with code {proc.returncode}.")
                    return
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutting down all FastAPI services...")
    finally:
        for _, proc in processes:
            if proc.poll() is None:
                proc.terminate()
        for _, proc in processes:
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        print("All backend services stopped cleanly.")


if __name__ == "__main__":
    main()
