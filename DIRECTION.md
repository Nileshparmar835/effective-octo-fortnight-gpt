# From a question to a finished Short

The entry point for a complete episode is /direct-education. The project skills are instructions for Claude Code. The local Python commands validate, synthesize, render and measure an authored episode. They do not choose new subjects, judge truth or write new geometry unaided.

## Create and direct

Run python new_film.py "Your question". The new folder includes lesson.json, direction.json and a test stage. Fill in the script and sources. Replace the placeholder geometry and remove the unfinished marker. Keep identifiers and order aligned across both JSON files. The older fridge and AWS lessons keep their original entry points.

| Project skill | What it produces |
| --- | --- |
| /shorts-hook | Ten possibilities, three finalists and one selected opening |
| /complete-script | Full character dialogue, voiceover, cue words, evidence and closing answer |
| /environment-director | Room layout, scale, landmarks and cutaway location |
| /asset-generator | Reusable episode geometry and stable prop IDs |
| /cinematography | Eye and target paths, lens and caption position |
| /lighting-director | Key direction and material treatment |
| /physics-director | Physical constraints, motion phases and scale limits |
| /character-consistency | One rig, costume and voice per character |
| /visual-continuity | Visible asset ledger and state transitions |
| /animation-critic | Decoded review frames, findings and repair loop |

## Program contract

Use the sealed-can episode as the working reference. The top-level hooks list contains the three finalists and the first must match the first spoken line. Sets supply description and light. Assets have description, hexadecimal color and an optional tracked flag. Refer to the asset colors in the episode constructors. Each shot defines speaker, set, visible assets, tracked states, cue, action, sound, caption_y, vertical fov and two camera poses named from and to. The two poses each contain [eye, target] in world coordinates. The stage exposes interpolated camera values through stage.camera, asset records through stage.assets and the current shot through stage.direction. The shader reads stage.light. A shot may override the set light.

Sound and action descriptions are direction for the author. Implement new cues in cinema.soundtrack and motion in scenes.py. The current cue word reports timing for editorial inspection. It does not automatically reposition a keyframe. The physics helper is bounded acceleration, not a rigid body solver. Use a suitable physical model for the subject.

## Test and finish

- python preflight.py episodes/drops/lesson.json checks declarations including speaker changes, missing states, invalid views and mismatched openings.
- python make.py episodes/drops/lesson.json builds speech, script.md, captions.srt, preview.jpg and motion.jpg under build. Read the timing warnings and compare against the visuals.
- python make.py episodes/drops/lesson.json --full renders a candidate, verifies the audio and video, and samples the encoded file before replacing the final video. Use python critic.py episodes/drops to regenerate the contact sheet from the latest video.
- Open build/review.jpg and review.json. These are three samples per shot. Inspect fast actions separately. Pixel checks cannot prove identity, factual correctness, good acting or intelligible speech. Fix the source, render again and compare the relevant frames.
- Record real audience data separately after publishing. Do not present hook preferences as forecasts.

The example master is 31.47 seconds, with 944 frames and 28 captions. GitHub carries a smaller viewing copy. The tagged script times derive from the 31.44-second narration clock, with the picture rounded up to the next whole frame.
