# 📖 Little Qwen Storyteller — Local CPU Kids Stories & Qwen3-TTS Voice Design

A clean, modular, **100% local** web application built specifically for a **CPU-only Windows laptop** where parents and kids can:
1. **Generate a magical kids story** (or write their own) using a local **Qwen LLM** downloaded from Hugging Face.
2. **Design a custom narrator voice** from plain text (e.g., *"A warm, gentle grandmother voice speaking slowly and lovingly"*) using **Qwen3-TTS VoiceDesign** locally on CPU.
3. **Save and replay stories & audio** anytime from a local **SQLite** database through a **Next.js Frontend with BFF (Backend-For-Frontend)**.

---

## 💻 Hardware Optimization (Target Laptop)

This project is specifically engineered for:
- **OS:** Windows 10 / Windows 11 (PowerShell)
- **CPU:** Intel Core i5-1145G7 (4 physical cores / 8 logical threads — **No NVIDIA GPU**)
- **RAM:** 16 GB total (~15.3 GB usable)
- **Free SSD Storage:** ~38 GB free

### How the code respects your laptop's limits:
- **CPU-Only PyTorch Wheels (`requirements.txt`):** Uses `--extra-index-url https://download.pytorch.org/whl/cpu` so `pip` installs lightweight CPU wheels (~180 MB) instead of 2.5 GB of unused NVIDIA CUDA libraries.
- **No Duplicate Hugging Face Cache (`models/download_models.py`):** Downloads weights directly into `models/` (`~5.7 GB` total for both models) without duplicating another 5.7 GB in `C:\Users\<you>\.cache\huggingface`.
- **Native CPU `bfloat16` + `safetensors` Memory Mapping + 4 Physical Threads:** Uses `torch.bfloat16` with `low_cpu_mem_usage=True` and `torch.set_num_threads(4)` to match the 4 physical cores of the Intel Core i5-1145G7 and cut RAM usage in half (~4.2 GB instead of ~8.6 GB).
- **Zero-Leak Worker Subprocesses (16 GB RAM Protection):** Both `llm_api` and `tts_api` run PyTorch inside short-lived worker subprocesses (`worker.py`) that exit immediately after generating text or audio—returning 100% of Windows virtual commit memory back to the OS right away.

---

## 🏗️ System Architecture (Next.js BFF + Modular FastAPI Services)

The browser only talks to **Next.js (`http://localhost:3000`)**. Next.js handles both **page routing** and the **BFF (`/api/...`)** layer, which orchestrates three small, single-purpose **FastAPI** services:

```text
Browser (Parent / Kid)
   │
   ▼
Next.js Frontend + Routing (Port 3000)
   ├── Pages:  /  (Create Story & Voice)  |  /stories  (Library)  |  /stories/[id]
   └── BFF API Routes (/api/stories, /api/stories/generate, /api/stories/[id]/voice, /api/audio/...)
          │
          ├──► Port 8000: backend/story_api/  (FastAPI + SQLite DB + .wav Audio Storage)
          ├──► Port 8001: backend/llm_api/    (FastAPI for Local Qwen3-0.6B Story Generator)
          └──► Port 8002: backend/tts_api/    (FastAPI for Local Qwen3-TTS-12Hz-1.7B-VoiceDesign)
```

---

## 📂 Clean Project Structure

```text
storyteller-app/
├── README.md                        # Project guide, AI model explanation & setup instructions
├── requirements.txt                 # CPU-optimized Python dependencies
├── run_backends.py                  # Starts all 3 FastAPI services together with 1 command
├── venv/                            # Python 3.11 virtual environment
│
├── models/                          # Local AI models downloaded from Hugging Face (offline use)
│   ├── download_models.py           # Script that downloads both Qwen models into this folder
│   ├── qwen-story-llm/              # Local weights for Qwen/Qwen3-0.6B (~1.2 GB)
│   └── qwen3-tts-voicedesign/       # Local weights for Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign (~4.5 GB)
│
├── backend/                         # Python FastAPI Backend + SQLite
│   ├── common/
│   │   └── config.py                # Shared paths, ports (8000/8001/8002), and 4-thread CPU config
│   ├── database/
│   │   ├── db.py                    # Simple SQLite CRUD queries (built-in sqlite3, no complex ORM)
│   │   ├── stories.db               # Auto-created SQLite database file
│   │   └── audio/                   # Generated .wav story audio files
│   ├── story_api/
│   │   └── main.py                  # FastAPI Service (Port 8000): SQLite stories & audio streaming
│   ├── llm_api/                     # Separate AI Model FastAPI #1 (Port 8001): Qwen Story LLM
│   │   ├── service.py               # Loads models/qwen-story-llm on CPU & generates kids stories
│   │   └── main.py                  # FastAPI endpoints (/health, /generate-story, /unload)
│   └── tts_api/                     # Separate AI Model FastAPI #2 (Port 8002): Qwen3-TTS VoiceDesign
│       ├── service.py               # Loads models/qwen3-tts-voicedesign on CPU & writes .wav files
│       └── main.py                  # FastAPI endpoints (/health, /generate-voice, /unload)
│
└── frontend/                        # Well-organized Next.js App Router Frontend + BFF
    ├── package.json
    └── src/
        ├── lib/
        │   ├── backendClient.js     # Server-only HTTP helper with 15-min timeout for CPU inference
        │   └── voicePresets.js      # Kid-friendly VoiceDesign narrator presets & languages
        ├── components/
        │   ├── Navbar.js            # Top storybook navigation bar
        │   ├── StatusBar.js         # Live readiness badges for SQLite, Qwen LLM & Qwen3-TTS
        │   ├── StoryGeneratorForm.js# Step 1 UI: Generate with Qwen LLM or write custom story
        │   ├── VoiceDesignerPanel.js# Step 2 UI: Design voice prompt & run Qwen3-TTS
        │   └── StoryAudioPlayer.js  # Step 3 UI: Read story & play audio
        └── app/
            ├── page.js              # Home route ("/")
            ├── stories/page.js      # Saved Story Library route ("/stories")
            ├── stories/[id]/page.js # Single Story Reader & Voice Studio ("/stories/[id]")
            └── api/                 # Next.js BFF Route Handlers
                ├── health/route.js
                ├── stories/route.js
                ├── stories/generate/route.js
                ├── stories/[id]/route.js
                ├── stories/[id]/voice/route.js
                └── audio/[filename]/route.js
```

---

## 🤖 How We Bring & Use the AI Models Locally from Hugging Face

1. **Downloading from Hugging Face to `models/`:**
   - Run `python models/download_models.py` once while connected to the internet.
   - It uses `huggingface_hub.snapshot_download(..., local_dir=...)` to fetch:
     - **`Qwen/Qwen3-0.6B`** → saved in `models/qwen-story-llm/` (`~1.2 GB`). A compact, fast Qwen3 instruction model ideal for writing 60–130 word bedtime stories on CPU in ~15–30 seconds (with `enable_thinking=False` so it writes the story directly).
     - **`Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`** → saved in `models/qwen3-tts-voicedesign/` (`~4.5 GB`, including its 12Hz speech tokenizer). Uses natural-language `instruct` prompts (`model.generate_voice_design(text=..., language=..., instruct=...)`) to invent brand-new voices without needing any reference audio recording.
2. **Running 100% Locally Offline:**
   - Both `backend/llm_api/service.py` and `backend/tts_api/service.py` load strictly from `models/qwen-story-llm` and `models/qwen3-tts-voicedesign` with `local_files_only=True`, `device_map="cpu"`, and `dtype=torch.float32`. Once downloaded, **no internet connection is required**.

---

## 🚀 Step-by-Step Guide to Run on Your Windows Laptop (PowerShell)

Open **PowerShell** inside the project folder (`c:\Users\pc\Desktop\storyteller-app`):

### Step 1 — Set Up the Python 3.11 Virtual Environment (`venv`)

*(Python 3.11 is recommended on Windows so all audio & AI packages use pre-built binary wheels.)*

```powershell
# 1. Create the virtual environment with Python 3.11
py -3.11 -m venv venv

# 2. Allow activation in this PowerShell window (if Windows blocks .ps1 scripts)
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 3. Activate the virtual environment
.\venv\Scripts\Activate.ps1

# 4. Install CPU-optimized dependencies
pip install -r requirements.txt
```

### Step 2 — Download the Local Qwen Models from Hugging Face (~5.7 GB)

With `venv` activated, download both models into the local `models/` folder:

```powershell
python models/download_models.py
```

*(Tip: You can also download one at a time with `python models/download_models.py --only llm` or `python models/download_models.py --only tts`.)*

### Step 3 — Start the FastAPI Backend Services

**Option A (Easiest — start all 3 FastAPI services in one terminal):**
```powershell
.\venv\Scripts\python.exe run_backends.py
```

**Option B (Run each FastAPI folder separately in its own terminal if you prefer):**
```powershell
# Terminal 1 - SQLite Story & Audio API (Port 8000)
.\venv\Scripts\python.exe -m uvicorn backend.story_api.main:app --host 127.0.0.1 --port 8000

# Terminal 2 - Local Qwen LLM Story API (Port 8001)
.\venv\Scripts\python.exe -m uvicorn backend.llm_api.main:app --host 127.0.0.1 --port 8001

# Terminal 3 - Local Qwen3-TTS VoiceDesign API (Port 8002)
.\venv\Scripts\python.exe -m uvicorn backend.tts_api.main:app --host 127.0.0.1 --port 8002
```

*(You can inspect each service's interactive Swagger docs at `http://127.0.0.1:8000/docs`, `http://127.0.0.1:8001/docs`, and `http://127.0.0.1:8002/docs`.)*

### Step 4 — Start the Next.js Frontend + BFF

Open a **second PowerShell window** in `c:\Users\pc\Desktop\storyteller-app\frontend`:

```powershell
cd frontend
npm install
npm run dev
```

Now open your browser at: **http://localhost:3000** 🎉

---

## 💡 Tips for Smooth CPU Performance on Intel Core i5-1145G7

- **Keep Story Length set to "Short (~70 words)"**: On a 4-core CPU without an NVIDIA GPU, Qwen LLM writes a short story in **~15–30 seconds**, and `Qwen3-TTS-12Hz-1.7B-VoiceDesign` synthesizes the narration in **~1 to 3 minutes** (the very first run takes ~20–30 extra seconds while loading the 4.5 GB model weights from SSD into RAM).
- **Replay Instantly Anytime**: Every generated story and `.wav` file is stored locally in `backend/database/stories.db` and `backend/database/audio/`, so replaying stories from the **Story Library (`/stories`)** is instant!
- **Optional Windows SoX Warning**: The `qwen-tts` Python package imports `sox` and may print `WARNING:sox:SoX could not be found!` in the terminal on Windows. VoiceDesign synthesis uses `soundfile` to write `.wav` files directly; if you ever want to silence that warning, you can optionally install SoX via `conda install -c conda-forge sox` or from SourceForge and add it to `PATH`.
