---
name: direct-education
description: Create a full character-led educational Short from a topic through verified local export.
---

# Direct education

For Supertonic, Maya or offline Hindi/Hinglish, follow .claude/skills/offline-speech/SKILL.md. Use its provider-specific scaffold once, finish the script, run narrate.py before animation, then reuse the measured takes in make.py. Skip Kokoro and connector instructions on this route.

For Bunty or ElevenLabs requests, apply .claude/skills/bunty-hinglish/SKILL.md first. Use python new_film.py --bunty "Topic" when creating the episode. Write natural, warm Hinglish unless the user requests another language. For scripts only, stop before any speech request. Otherwise generate and import connector takes before implementing animation timing. Skip Kokoro-specific voice settings on this path. Keep the same speaker identity and clean Roman captions.

Use $ARGUMENTS as the question. Read the named project skills at .claude/skills/NAME/SKILL.md at each step. Keep the earlier episodes intact. For the Kokoro route run python new_film.py "Topic" once. Inspect episodes/drops as the production example. Use the actual subject to choose new locations, characters and mechanisms.

1. Apply research-lesson, shorts-hook, write-explainer and complete-script. Save research.md, hooks.md, lesson.json and direction.json. Show the entire spoken script and intended ending.
2. In Bunty, Supertonic or Maya mode, generate and verify the voice now. Then apply environment-director, design-elements, asset-generator and character-consistency. Choose the physical room, props, scale, shared actor and voice. Record stable names in the production plan.
3. Apply storyboard-lesson, cinematography and lighting-director. Show numbered shots. Assign one camera move, cue, light source and visible result per shot.
4. Apply direct-character, physics-director, stage-contact, mind-cutaway and animate-lesson. Replace the scaffold with original working geometry. Use stage.assets, stage.camera and stage.direction. Apply visual-continuity across every edit and imagined view.
5. Apply narrate-lesson and mix-lesson. Run python make.py episodes/SLUG/lesson.json. Inspect build/script.md, preview.jpg and motion.jpg. Present the preview and repair problems. Continue unless the user explicitly requested a review stop.
6. Run the same build with --full. Apply animation-critic, review-lesson and repair-film. Inspect the encoded review sheet and write review.md. Return the MP4, complete script, evidence and review limitations.

Treat every hook score as editorial. A compelling opening must deliver a truthful answer. Avoid a fixed runtime, horror beats, manipulative claims and guaranteed view counts.
