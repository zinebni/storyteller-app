"""
backend/tts_api/worker.py
---------------------------------------------------------------------
Short-lived CPU inference worker for Qwen3-TTS VoiceDesign.
- Prepares clean narration text so the narrator naturally reads the
  story's title first (WITHOUT saying "Title:"), then tells the story,
  and NEVER reads any trailing word-count notes.
- Loads `models/qwen3-tts-voicedesign` in `bfloat16` (`low_cpu_mem_usage=True`)
  and exits immediately after saving `.wav` so Windows reclaims 100% of RAM.
"""

import json
import re
import sys
import time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel
from backend.common.config import AUDIO_DIR, CPU_THREADS, TTS_MODEL_DIR

RESULT_PREFIX = "RESULT_JSON:"

# les patterns regex  pour retirer le titre et les mots en exces 
TITLE_PREFIX_RE = re.compile(
    r"^[\s#*_-]*(?:title|titre|título)[\s*#_-]*[:\-–]\s*(.+)$",
    re.IGNORECASE,
)
STORY_PREFIX_RE = re.compile(
    r"^[\s#*_-]*(?:story|histoire|cuento)[\s*#_-]*[:\-–]?\s*(.*)$",
    re.IGNORECASE,
)
WORD_COUNT_RE = re.compile(
    r"(?:[\(\[\*\s_—–-]*(?:word\s*(?:count|number)|total\s*words|words|nombre\s*de\s*mots)\s*[:\-–]\s*\d+(?:\s*(?:words|mots|palabras))?\.?[\)\]\*\s_-]*$"
    r"|[\(\[\*\s_—–-]*\(\s*\d+\s*(?:words|mots|palabras)\s*\)\.?[\*\s_-]*$"
    r"|^\s*[\(\[\*-]*\d+\s*(?:words|mots|palabras)\.?[\)\]\*-]*\s*$)",
    re.IGNORECASE,
)
EMOJI_RE = re.compile(r"[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]+")

# les fonctions qui permettent de nettoyer le texte
def _strip_md(s: str) -> str:
    """Strip markdown asterisks, headings, and emojis for clean speech."""
    s = re.sub(r"^#{1,6}\s*", "", s)
    s = re.sub(r"\*+([^*]+)\*+", r"\1", s)
    s = s.replace("**", "").replace("__", "")
    s = EMOJI_RE.sub("", s)
    return s.strip()


def _prepare_narration_text(title: str, raw_text: str) -> str:
    """
    Build clean spoken text for Qwen3-TTS:
    1. Strips `**Title:**` / `**Story:**` labels, markdown asterisks, and emojis.
    2. Strips trailing word-count annotations (e.g. `(Word count: 74 words)`).
    3. Starts naturally with the story title followed by a pause, then the story.
    """
    inline_title = ""
    body_lines = []

    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped in ("---", "***"):
            continue

        # If an older saved story still has `**Title:** ...` inside its text,
        # extract that title cleanly without the word "Title:"
        t_match = TITLE_PREFIX_RE.match(stripped)
        if t_match and not body_lines:
            inline_title = _strip_md(t_match.group(1)).strip('"\'*')
            continue

        s_match = STORY_PREFIX_RE.match(stripped)
        if s_match and not body_lines:
            remainder = _strip_md(s_match.group(1))
            if remainder:
                body_lines.append(remainder)
            continue

        if WORD_COUNT_RE.fullmatch(stripped):
            continue

        clean_line = _strip_md(stripped)
        clean_line = WORD_COUNT_RE.sub("", clean_line).strip()
        if clean_line:
            body_lines.append(clean_line)

    clean_body = "\n\n".join(body_lines).strip()
    clean_body = WORD_COUNT_RE.sub("", clean_body).strip()

    # Prefer inline title if one was embedded in an older story, else use `title`
    spoken_title = _strip_md(inline_title or title or "").strip('"\'*')
    spoken_title = TITLE_PREFIX_RE.sub(r"\1", spoken_title).strip()

    if spoken_title and not clean_body.lower().startswith(spoken_title.lower()):
        if spoken_title[-1] not in ".!?":
            spoken_title += "."
        return f"{spoken_title}\n\n{clean_body}"

    return clean_body

#############################################################
 # fonction main qui  va executer le programme
#############################################################
def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    #prend tout le JSON envoyé par service.py et retransforme le JSON en dictionnaire payload
    payload = json.loads(sys.stdin.read())

    #les différentes clés du payload recuperer depuis le service
    story_id = int(payload["story_id"])
    title = payload.get("title", "")
    text = payload["text"]
    voice_prompt = payload["voice_prompt"].strip()
    language = payload.get("language", "English")

    narration_text = _prepare_narration_text(title, text)

    torch.set_num_threads(CPU_THREADS)

    start_time = time.time()
    # charger le modele qwen3 
    model = Qwen3TTSModel.from_pretrained(
        str(TTS_MODEL_DIR),
        dtype=torch.bfloat16,
        low_cpu_mem_usage=True,
        local_files_only=True,
    )
    # generation du voice design 
    with torch.no_grad():
        wavs, sample_rate = model.generate_voice_design(
            text=narration_text,
            language=language,
            instruct=voice_prompt,
        )
    # on enregistre le fichier audio dans le dossier AUDIO_DIR
    audio_array = wavs[0]
    timestamp = int(time.time())
    filename = f"story_{story_id}_{timestamp}.wav"
    output_path = AUDIO_DIR / filename

    sf.write(str(output_path), audio_array, sample_rate)

    duration_sec = round(len(audio_array) / float(sample_rate), 2)
    elapsed_sec = round(time.time() - start_time, 1)

    result = {
        "audio_filename": filename,
        "sample_rate": sample_rate,
        "duration_seconds": duration_sec,
        "generation_time_seconds": elapsed_sec,
    }
    print(RESULT_PREFIX + json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
