---
name: bunty-hinglish
description: Write friendly, expressive Hinglish for Bunty and use Claude's ElevenLabs connector to generate narration before a 3D Short. Also handles script-only and voice-only requests.
---

# Bunty Hinglish

Use $ARGUMENTS as the brief. Treat “script only” as writing and a performance plan. “Voice only” ends at the assembled WAV. For a film, follow direct-education and the sequence below. For an existing episode use a new localized folder. See episodes/bunty-can for an authored example.

## Talk to one friend

Imagine explaining a small surprise to a friend beside you. Start on the clue. Use short Hindi sentences with the English words a person would actually use. Prefer “Arre, ye can toh band hai. Phir paani kahaan se aaya?” over an introduction about learning the scientific process. Use tum consistently if addressing the viewer. Avoid fake excitement, teaching jargon, horror, shouting, forced slang, a laugh after every sentence and repetitive “yaar” or “dosto”. Use one character voice across the question and explanation unless explicitly asked to change it.

1. Write three different openings using shorts-hook. Read them aloud. Pick a question the picture immediately supports. Give one person a reason to care.
2. Let the friend notice something. Follow with a comparison the viewer could try. Leave room after a genuine question. Hold back only what the demonstration will answer.
3. Explain the change with an everyday verb. Name the science after the viewer has seen it. Keep the important noun near the action. Split a breathless clause before changing speed.
4. Finish with the learner connecting the original clue to the answer. Let the last word land. Avoid asking for likes over the explanation.
5. Show the clean Hinglish script and a direction sheet with shot ID, speaker, feeling, emphasized word, pause, action and source. Preserve scientific limits and check the Hindi and caption versions mean the same thing.

## Prepare the performance

Run python new_film.py --bunty "Topic in Roman letters". Fill lesson.json and direction.json as in episodes/bunty-can. Use Roman Hinglish in scenes, cue words and captions. For performance.SHOT.spoken, try Hindi in Devanagari with English terms in Latin letters. This is a pronunciation option. Test troublesome words by ear. Spell numbers, units and abbreviations as Bunty should say them. Never send stage descriptions or speaker labels to TTS.

Build a small emotional arc. A curious question can start with [curious]. Use an untagged conversational comparison, a softer thinking beat, calm explanation, then [excited] for the visible change or [surprised] for the realization. Choose only cues the scene earns. Put one short instruction in performance.SHOT.tag without brackets. Use commas for phrasing, a single ellipsis for hesitation and a question mark for a genuine question. Never send SSML breaks to v3 or v4. Avoid overacting and long silent tails. Start near speed 1.0 and stability 0.5 when supported. These are audition choices, not guarantees. A smile in the wording often works better than adding another tag.

## Generate the voice first

1. Run python bunty.py episodes/SLUG/lesson.json. This builds takes/requests.json without network access, graphics, model downloads or API keys. Inspect the requests. Keep spoken prompts separate from clean captions.
2. Use Claude's available ElevenLabs tools. Inspect the live tool schema. Look up the exact voice ID 7b9mYhmnp0y2qSH1FnBL when lookup is supported. Never choose a name-based substitute or send voice_name alongside voice_id. If the account lacks access, keep the request pack and explain the blocker. Do not ask for a secret in chat.
3. Use an expressive model supported by the connector and voice. This project starts with eleven_v3 for compatibility. If eleven_v4 is available, it is also supported. Change model_id in the lesson and regenerate the pack before switching. For eleven_multilingual_v2, the pack omits audio tags. If the connector cannot select or confirm the model, use untagged copy and verify the active model first. Never silently send tags to an unknown model.
4. Use the connector only when the user requested ElevenLabs generation. It can spend credits. Do not purchase credits, run repeated paid auditions or send source code, personal details or project files. Submit just the request fields supported by the tool. Use hi when the tool expects a Hindi language code. Map language to language_code only if its schema says so. If supported use a local output directory and an audio file response. Never save a JSON response or an HTML link as audio.
5. For each missing stem call text_to_speech or its equivalent once with the exact ID and request text. Keep the first good opening as the final take. Copy the returned audio to episodes/SLUG/takes/STEM.mp3 or the real supported extension. Use a legitimate download if the connector returns an audio link. Confirm the file is readable locally. A link the renderer cannot access is a blocker. Reuse existing takes. Changing the prompt, voice, model, rate or caption changes that shot's stem. Do not rename stale audio to bypass this check.
6. Run python bunty.py episodes/SLUG/lesson.json --import-audio. Check build/VoiceReport.txt and listen to narration.wav where possible. Check the Hindi transitions, emphasis, voice identity, clipped syllables, spoken directions and the ending. Fix only the affected take. If a tag is spoken, remove it. If the voice rushes, shorten the line. If a term sounds wrong, change its spelling in spoken only. Report unperformed listening checks.

## Animate against the approved recording

Use the measured beats and word marks for acting. The optional STEM.words.json format is documented in BUNTY.md. Estimated timing needs a visual sync check. Never place expression tags in captions. Complete the scene geometry and triggers after audio timing is known. Run python make.py episodes/SLUG/lesson.json for review and repeat with --full after repair. These commands reuse audio locally. For a missing connector, stop at the script and request pack unless the user supplies takes or requests an alternate voice. Do not claim Kokoro is Bunty.

Read BUNTY.md for the current source references, connector contract, sample script and test procedure.
