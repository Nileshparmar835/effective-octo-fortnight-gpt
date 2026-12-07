---
name: narrate-lesson
description: Direct two local Kokoro performances and time mouth movement.
---

# Narrate Lesson

Set voice for the narrator and actors keyed by unique shot IDs for on-camera speech. The fridge uses am_michael:0.76,am_eric:0.24 for explanation and am_puck:0.72,am_michael:0.28 for Max. Keep the character consistent. Use a slower thinking question around 0.94, an easy explanation near 1.0 and a quick recognition near 1.06. Tune by listening. Use short sentences, pauses and natural emphasis. Avoid ominous delivery or whispering. Mark single-token pronunciations in pronounce.

Run python narrate.py episodes/SLUG/lesson.json after model setup. Inspect VoiceReport.txt and words.json. Check the actual WAV where audio playback is available. Align actions with (cue start minus beat start) divided by beat duration. Never estimate the final duration from word count. Repair mispronounced words before the full render.
