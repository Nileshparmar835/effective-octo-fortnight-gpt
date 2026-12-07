---
name: animation-critic
description: Inspect actual encoded frames, localize defects and verify targeted repairs.
---

# Animation Critic

Run python critic.py episodes/SLUG after export. Open build/review.jpg and review.json. The contact sheet samples 5, 50 and 95 percent of every timed shot from the encoded video. Read audit.json for blank frames, long holds and audio measurement. Inspect three additional frames around each contact, reveal or fast camera move with FFmpeg. Watch the short at normal speed and listen to the narration where playback is available.

For each finding write frame number, expected result, observed problem, probable cause and repair in review.md. Prioritize wrong science, missing action, clipping, lost identity, confusing cuts, unreadable text and unsynced speech. Change the smallest responsible source. Rebuild voice after any spoken edit. Regenerate the entire candidate after geometry edits. Compare the same frames and rerun verify and audit.

Do not certify visual accuracy using pixel statistics alone. Flag outstanding listening or viewing checks. Retain a valid earlier master when a candidate fails and clearly label which version the review covers.
