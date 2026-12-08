---
name: complete-script
description: Write a full original English or Hinglish Shorts script with dialogue, evidence, shots, sound, timing and a payoff.
---

# Complete Script

For Supertonic, Maya or offline Hindi/Hinglish, follow .claude/skills/offline-speech/SKILL.md. Use its provider-specific scaffold once, finish the script, run narrate.py before animation, then reuse the measured takes in make.py. Skip Kokoro and connector instructions on this route.

For Bunty or ElevenLabs requests, apply .claude/skills/bunty-hinglish/SKILL.md first. Use python new_film.py --bunty "Topic" when creating the episode. Write natural, warm Hinglish unless the user requests another language. For scripts only, stop before any speech request. Otherwise generate and import connector takes before implementing animation timing. Skip Kokoro-specific voice settings on this path. Keep the same speaker identity and clean Roman captions.

Treat $ARGUMENTS as the topic. Use research-lesson first. Identify one viewer, one misconception and the exact sentence the viewer should be able to explain. Decide what the first frame proves. Run shorts-hook and choose one opening before writing the rest.

Write the entire spoken script, including the last line. Open on a visible puzzle. Give the learner a short personal reaction. Show a comparison or prediction that separates plausible explanations. Enter a close-up or thought model. Show cause, change and observable effect in that order. Introduce technical vocabulary once its meaning is visible. Return to the first clue and let the learner answer in their own words. Avoid a generic introduction, fake urgency, unsupported superlatives and a forced subscription request.

For every scene write the exact words, speaker, acting intention, source key, visible action, trigger word, camera, sound cue and resulting state. Keep one main idea per breath. Give pauses room. Use plain contractions and varied sentence lengths. Read aloud and cut any line the image already explains fully. Choose duration from the mechanism. To shorten, remove repetition before increasing speech speed.

Write lesson.json and direction.json together. Use unique shot IDs, stable actor overrides and cue words that occur in the corresponding spoken line. Provide audience, question, answer, payoff, cover and three hooks with the chosen line first. Include every scene in the same order. Run python make.py episodes/SLUG/lesson.json and inspect build/script.md for measured seconds, cue timing and rushed delivery. Fix the source and rerun. For a script-only request, present every spoken line plus a numbered visual plan and clearly label timing as estimated if speech was not generated.
