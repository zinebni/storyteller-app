"""
backend/llm_api/worker.py
---------------------------------------------------------------------
Short-lived CPU inference worker for the local Qwen LLM.
- Loads `models/qwen-story-llm` in `bfloat16` with `low_cpu_mem_usage=True`.
- Extracts a clean title and story text (stripping markdown `**Title:**`
  labels and any trailing word-count lines so TTS never reads them aloud).
- Exits immediately when done so Windows reclaims 100% of the RAM.
"""

import json
import re
import sys
from typing import Tuple
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from backend.common.config import CPU_THREADS, LLM_MODEL_DIR

RESULT_PREFIX = "RESULT_JSON:"

# Matches `Title: ...`, `**Title:** ...`, `**Title**: ...`, `Titre : ...`
TITLE_LINE_RE = re.compile(
    r"^[\s#*_-]*(?:title|titre|título)[\s*#_-]*[:\-–]\s*(.+)$",
    re.IGNORECASE,
)

# Matches `Story:`, `**Story:**`, `**Story**:`, `Histoire :`
STORY_LABEL_RE = re.compile(
    r"^[\s#*_-]*(?:story|histoire|cuento)[\s*#_-]*[:\-–]?\s*(.*)$",
    re.IGNORECASE,
)

# Matches trailing word counts like `(Word count: 72)`, `(72 words)`, `Word number: 72 words`
WORD_COUNT_RE = re.compile(
    r"(?:[\(\[\*\s_—–-]*(?:word\s*(?:count|number)|total\s*words|words|nombre\s*de\s*mots)\s*[:\-–]\s*\d+(?:\s*(?:words|mots|palabras))?\.?[\)\]\*\s_-]*$"
    r"|[\(\[\*\s_—–-]*\(\s*\d+\s*(?:words|mots|palabras)\s*\)\.?[\*\s_-]*$"
    r"|^\s*[\(\[\*-]*\d+\s*(?:words|mots|palabras)\.?[\)\]\*-]*\s*$)",
    re.IGNORECASE,
)


def _clean_line_markdown(line: str) -> str:
    """Remove markdown bold/italics/heading symbols so story text reads cleanly."""
    line = re.sub(r"^#{1,6}\s*", "", line)
    line = re.sub(r"\*+([^*]+)\*+", r"\1", line)
    line = line.replace("**", "").replace("__", "")
    return line.strip()


def _parse_title_and_story(raw_text: str, fallback_topic: str) -> Tuple[str, str]:
    """Extract clean `title` and `story_text` without labels or word counts."""
    # 1. Remove any <think>...</think> block
    cleaned = re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL).strip()

    title = ""
    story_lines = []

    for line in cleaned.splitlines():
        stripped = line.strip()
        if not stripped or stripped in ("---", "***"):
            continue

        # Check for Title line (even if bolded like `**Title:** The Sleepy Star`)
        title_match = TITLE_LINE_RE.match(stripped)
        if title_match and not title:
            candidate = _clean_line_markdown(title_match.group(1)).strip('"\'*')
            if candidate:
                title = candidate
            continue

        # Check for Story label line (e.g. `**Story:** Once upon a time...`)
        story_match = STORY_LABEL_RE.match(stripped)
        if story_match and not story_lines:
            remainder = _clean_line_markdown(story_match.group(1))
            if remainder:
                story_lines.append(remainder)
            continue

        # Skip standalone trailing word-count lines
        if WORD_COUNT_RE.fullmatch(stripped):
            continue

        clean_para = _clean_line_markdown(stripped)
        # Remove inline trailing `(Word count: 75 words)` at the end of a paragraph
        clean_para = WORD_COUNT_RE.sub("", clean_para).strip()
        if clean_para:
            story_lines.append(clean_para)

    if not title:
        title = f"The Little Adventure of {fallback_topic.strip().title()[:40]}"

    story_text = "\n\n".join(story_lines).strip()
    story_text = WORD_COUNT_RE.sub("", story_text).strip()
    return title, story_text

##################################################################
# Fonction main qui va executer le programme
# recupere les donnees envoyer par le service 
# charge le modele
# genere l histoire 
# envoie le resultat au service
# termine le programme
##################################################################
def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    payload = json.loads(sys.stdin.read())
    # recupere les donnees envoyer par le service 
    topic = payload["topic"]
    age_group = payload.get("age_group", "4-7 years")
    language = payload.get("language", "English")
    length = payload.get("length", "short")
    
    
    torch.set_num_threads(CPU_THREADS)
    # charge le tokenizer pour transformer le texte en token 
    tokenizer = AutoTokenizer.from_pretrained(str(LLM_MODEL_DIR), local_files_only=True)
    # charge le modele pour generer l histoire 
    model = AutoModelForCausalLM.from_pretrained(
        str(LLM_MODEL_DIR),
        dtype=torch.bfloat16,
        low_cpu_mem_usage=True,
        local_files_only=True,
    )
    model.eval()

    sentence_target = "4 to 6 short sentences" if length == "short" else "8 to 10 short sentences"
    max_tokens = 180 if length == "short" else 280

    messages = [
        {
            "role": "system",
            "content": (
                "You are a warm children's storyteller. Write safe, cheerful bedtime stories. "
                "Never use markdown bold (**), and never include a word count at the end."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Write a children's story in {language} for kids aged {age_group}.\n"
                f"Story topic: {topic}\n"
                f"Length: {sentence_target}.\n"
                "Do NOT write any word count at the end.\n"
                "Format your reply strictly like this:\n"
                "TITLE: <short magical title>\n"
                "STORY:\n<only the story paragraphs>"
            ),
        },
    ]

    try:
        prompt_text = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
    except TypeError:
        prompt_text = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )

    inputs = tokenizer([prompt_text], return_tensors="pt")

    with torch.no_grad():
        generated_ids = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            temperature=0.75,
            top_p=0.9,
            do_sample=True,
            repetition_penalty=1.1,
        )

    new_tokens = generated_ids[0][len(inputs.input_ids[0]):]
    raw_output = tokenizer.decode(new_tokens, skip_special_tokens=True)
    title, story_text = _parse_title_and_story(raw_output, topic)

    result = {
        "title": title,
        "story_text": story_text,
        "language": language,
        "age_group": age_group,
    }
    print(RESULT_PREFIX + json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
