---
name: narrate-lesson
description: Direct friendly speech with Kokoro, Supertonic, Maya or the Bunty connector and time mouth movement.
---

# Narrate Lesson

For Supertonic, Maya or offline Hindi/Hinglish, follow .claude/skills/offline-speech/SKILL.md. Use its provider-specific scaffold once, finish the script, run narrate.py before animation, then reuse the measured takes in make.py. Skip Kokoro and connector instructions on this route.

For Bunty or ElevenLabs requests, apply .claude/skills/bunty-hinglish/SKILL.md first. Use python new_film.py --bunty "Topic" when creating the episode. Write natural, warm Hinglish unless the user requests another language. For scripts only, stop before any speech request. Otherwise generate and import connector takes before implementing animation timing. Skip Kokoro-specific voice settings on this path. Keep the same speaker identity and clean Roman captions.

Set voice for the narrator and actors keyed by unique shot IDs for on-camera speech. The fridge uses am_michael:0.76,am_eric:0.24 for explanation and am_puck:0.72,am_michael:0.28 for Max. Keep the character consistent. Use a slower thinking question around 0.94, an easy explanation near 1.0 and a quick recognition near 1.06. Tune by listening. Use short sentences, pauses and natural emphasis. Avoid ominous delivery or whispering. Mark single-token pronunciations in pronounce.

Run python narrate.py episodes/SLUG/lesson.json after model setup. Inspect VoiceReport.txt and words.json. Check the actual WAV where audio playback is available. Align actions with (cue start minus beat start) divided by beat duration. Never estimate the final duration from word count. Repair mispronounced words before the full render.
