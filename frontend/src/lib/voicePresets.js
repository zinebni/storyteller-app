/**
 * frontend/src/lib/voicePresets.js
 * ---------------------------------------------------------------------
 * Friendly storyteller voice characters and options for parents & kids.
 */

export const VOICE_PRESETS = [
  {
    id: "grandma",
    label: "Cozy Grandma",
    vibe: "Gentle & soothing",
    emoji: "👵",
    prompt:
      "An 80-year-old grandmother with a distinctly female, soft, and hoarse voice. Her voice has a gentle, tired rasp and a slight elderly quaver, speaking slowly and warmly as she tells a quiet bedtime story.",
  },
  {
    id: "wizard",
    label: "Kind Wizard",
    vibe: "Magical & calm",
    emoji: "🧙‍♂️",
    prompt:
      "An 80-year-old grandfather with a deep, low-pitched, and raspy voice. He has a heavy, hoarse breathiness and tired vocal cords, speaking slowly with a warm, weary, and gravelly timbre like an elderly man telling a quiet bedtime story.",
  },
  {
    id: "fairy",
    label: "Sunny Fairy",
    vibe: "Bright & cheerful",
    emoji: "🧚‍♀️",
    prompt:
      "A bright, cheerful young female voice full of wonder and friendliness, speaking clearly for young children.",
  },
  {
    id: "explorer",
    label: "Brave Explorer",
    vibe: "Playful & lively",
    emoji: "🧭",
    prompt:
      "An enthusiastic, warm young adult narrator voice with clear pronunciation and playful excitement.",
  },
];

export const STORY_LANGUAGES = [
  "English",
  "French",
  "Spanish",
  "German",
  "Italian",
  "Portuguese",
];

export const AGE_GROUPS = [
  "3-5 years",
  "4-7 years",
  "7-10 years",
];
